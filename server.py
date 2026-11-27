"""Multi-user Romanized Nepali chatbot server.

Each (user_id, session_id) pair has its own isolated conversation history, so
many accounts can chat at the same time without seeing each other's messages.
All generation goes through one shared BatchedEngine (see engine.py).

Run:
  MODEL_PATH=checkpoints/smollm2-nepali-colab API_KEY=change-me \
    uvicorn server:app --host 0.0.0.0 --port 8000 --workers 1

Use ONE uvicorn worker per model copy: sessions live in this process's memory
(see SessionStore — swap it for Redis if you need several replicas).

Env vars:
  MODEL_PATH         fine-tuned model directory (default checkpoints/smollm2-nepali-colab)
  API_KEY            if set, every request must send header  X-API-Key: <value>
  MAX_BATCH          max requests generated together (default 8)
  BATCH_WINDOW_MS    how long to wait to fill a batch (default 30)
  SESSION_TTL_SEC    idle sessions are deleted after this (default 3600)
  MAX_SESSIONS       cap on sessions kept in memory (default 10000)
  HISTORY_TOKENS     token budget for history sent to the model (default 1024)
  MAX_QUEUE          reject with 503 when this many requests are waiting (default 64)
  MAX_NEW_TOKENS     server-side cap on max_new_tokens per reply (default 400)
  MAX_CONTEXT_TOKENS hard cap on prompt tokens fed to the model (default 1536)
  THREADS            torch CPU threads (default: torch's choice; set to the number of physical cores)

CPU int8 (see README "CPU serving" and configs/cpu-int8-lowmem.env):
  QUANTIZE           "int8" = SmoothQuant + dynamic int8 Linear layers (CPU only); default "none"
  INT8_FP32_DOWN     "all" (default, most accurate) | N = keep only the N worst down_proj layers fp32 (faster, smaller)
  INT8_ALPHA         SmoothQuant strength, 0 disables (default 0.8)
  INT8_CALIB         calibration conversations, jsonl (default data/val.jsonl; built-in fallback if missing)
  INT8_CACHE_DIR     save/load the built int8 model here (default .cache/int8). Later starts skip the fp32 peak.
"""
import asyncio
import hmac
import os
import secrets
import time
from collections import OrderedDict
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

import pipeline  # guardrail -> calculator -> model (see pipeline.py)
from engine import BatchedEngine

SYSTEM_PROMPT = (
    "Timi ek sahayogi chatbot hau. Sadhai Romanized Nepali (English akshar ma lekhiyeko Nepali) "
    "ma chhoto, mitho ra saral jawaf deu."
)
MODEL_PATH = os.getenv("MODEL_PATH", "checkpoints/smollm2-nepali-colab")
API_KEY = os.getenv("API_KEY", "")
SESSION_TTL = int(os.getenv("SESSION_TTL_SEC", "3600"))
MAX_SESSIONS = int(os.getenv("MAX_SESSIONS", "10000"))
HISTORY_TOKENS = int(os.getenv("HISTORY_TOKENS", "1024"))
MAX_QUEUE = int(os.getenv("MAX_QUEUE", "64"))
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", "400"))
ID_PATTERN = r"^[A-Za-z0-9_\-:.@]{1,128}$"


# ---------------------------------------------------------------- sessions --
class Session:
    def __init__(self):
        self.turns: list[dict] = []         # user/assistant messages, oldest first
        self.lock = asyncio.Lock()          # one in-flight message per session
        self.last_used = time.time()


class SessionStore:
    """In-memory, LRU + TTL. Key = (user_id, session_id) so users can't read each other's chats."""

    def __init__(self, ttl, max_sessions):
        self.ttl, self.max = ttl, max_sessions
        self._d: "OrderedDict[tuple[str, str], Session]" = OrderedDict()

    def get(self, key, create=False):
        s = self._d.get(key)
        if s and time.time() - s.last_used > self.ttl:
            del self._d[key]
            s = None
        if s is None and create:
            s = self._d[key] = Session()
            while len(self._d) > self.max:
                self._d.popitem(last=False)
        if s:
            s.last_used = time.time()
            self._d.move_to_end(key)
        return s

    def delete(self, key):
        return self._d.pop(key, None) is not None

    def sweep(self):
        now = time.time()
        for k in [k for k, s in self._d.items() if now - s.last_used > self.ttl and not s.lock.locked()]:
            del self._d[k]

    def __len__(self):
        return len(self._d)


def build_prompt(engine: BatchedEngine, turns: list[dict]) -> list[dict]:
    """System prompt + as many recent turns as fit in HISTORY_TOKENS (always keeps the latest message)."""
    sys = [{"role": "system", "content": SYSTEM_PROMPT}]
    kept = [turns[-1]]
    for i in range(len(turns) - 2, -1, -1):
        cand = [turns[i]] + kept
        if engine.count_tokens(sys + cand) > HISTORY_TOKENS:
            break
        kept = cand
    if kept[0]["role"] == "assistant":   # don't start history mid-exchange
        kept = kept[1:]
    return sys + kept


# --------------------------------------------------------------------- app --
state: dict = {}


@asynccontextmanager
async def lifespan(_app):
    fp32_down = os.getenv("INT8_FP32_DOWN", "all")
    state["engine"] = BatchedEngine(
        MODEL_PATH,
        max_batch=int(os.getenv("MAX_BATCH", "8")),
        batch_window_ms=int(os.getenv("BATCH_WINDOW_MS", "30")),
        max_context_tokens=int(os.getenv("MAX_CONTEXT_TOKENS", "1536")),
        threads=int(os.getenv("THREADS", "0")) or None,
        quantize=os.getenv("QUANTIZE", "none"),
        int8_options=dict(
            fp32_down=fp32_down if fp32_down == "all" else int(fp32_down),
            smooth_alpha=float(os.getenv("INT8_ALPHA", "0.8")),
            calib_path=os.getenv("INT8_CALIB", "data/val.jsonl"),
            cache_dir=os.getenv("INT8_CACHE_DIR", ".cache/int8") or None,
        ),
    )
    state["sessions"] = SessionStore(SESSION_TTL, MAX_SESSIONS)
    state["routed"] = {}   # replies served by guardrail/calculator, by source (counts only)

    async def sweeper():
        while True:
            await asyncio.sleep(60)
            state["sessions"].sweep()

    task = asyncio.create_task(sweeper())
    yield
    task.cancel()
    state["engine"].close()


app = FastAPI(title="Romanized Nepali Chatbot", lifespan=lifespan)


def check_key(x_api_key: str | None = Header(default=None)):
    if API_KEY and not (x_api_key and hmac.compare_digest(x_api_key, API_KEY)):
        raise HTTPException(401, "invalid or missing X-API-Key")


class ChatIn(BaseModel):
    user_id: str = Field(pattern=ID_PATTERN, description="your app's account id for this user")
    session_id: str | None = Field(default=None, pattern=ID_PATTERN,
                                   description="omit to start a new conversation")
    message: str = Field(min_length=1, max_length=2000)
    max_new_tokens: int = Field(default=160, ge=1, le=400)


class ChatOut(BaseModel):
    user_id: str
    session_id: str
    reply: str
    latency_ms: int


@app.post("/chat", response_model=ChatOut, dependencies=[Depends(check_key)])
async def chat(body: ChatIn):
    engine: BatchedEngine = state["engine"]
    if engine.queue_depth() >= MAX_QUEUE:
        raise HTTPException(503, "server busy, try again shortly")
    sid = body.session_id or secrets.token_urlsafe(12)
    sess = state["sessions"].get((body.user_id, sid), create=True)
    t0 = time.time()
    async with sess.lock:   # same session: messages are answered in order
        user_msg = {"role": "user", "content": body.message.strip()}
        source, reply = pipeline.route(user_msg["content"])   # crisis / arithmetic never reach the model
        if source:
            state["routed"][source] = state["routed"].get(source, 0) + 1   # counts only, no content
        else:
            prompt = build_prompt(engine, sess.turns + [user_msg])
            try:
                reply = await asyncio.wait_for(engine.generate(prompt, min(body.max_new_tokens, MAX_NEW_TOKENS)),
                                               timeout=120)
            except asyncio.TimeoutError:
                raise HTTPException(504, "generation timed out")
        reply = reply or "Maaf garnus, malai bujhna sakiyena. Pheri bhannus na?"
        sess.turns += [user_msg, {"role": "assistant", "content": reply}]
        sess.turns = sess.turns[-100:]   # hard cap on stored history
    return ChatOut(user_id=body.user_id, session_id=sid, reply=reply, latency_ms=int((time.time() - t0) * 1000))


@app.get("/sessions/{user_id}/{session_id}", dependencies=[Depends(check_key)])
async def history(user_id: str, session_id: str):
    sess = state["sessions"].get((user_id, session_id))
    if not sess:
        raise HTTPException(404, "session not found")
    return {"user_id": user_id, "session_id": session_id, "messages": sess.turns}


@app.delete("/sessions/{user_id}/{session_id}", dependencies=[Depends(check_key)])
async def reset(user_id: str, session_id: str):
    return {"deleted": state["sessions"].delete((user_id, session_id))}


@app.get("/health")
async def health():
    e = state["engine"]
    return {"ok": True, "sessions": len(state["sessions"]), "queue": e.queue_depth(), "quantize": e.quantize,
            "routed": state.get("routed", {})}
