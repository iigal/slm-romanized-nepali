"""Simulate several accounts chatting at the same time and check their histories stay separate.

Usage: python test_multiuser.py [--url http://localhost:8000] [--users 6] [--api-key KEY]
"""
import argparse
import asyncio
import json
import time
import urllib.request

SCRIPTS = [
    ["Namaste", "Mero naam Ram ho.", "Momo kasari banaune?"],
    ["Hello sathi", "Malai tauko dukhyo.", "Dhanyabad"],
    ["K chha?", "Pokhara jaana kati samaya lagchha?", "Trekking jaana ke ke chahinchha?"],
    ["Hi", "Ma naya job khojdai chhu.", "IT field ma."],
    ["Kasto chha?", "Paisa kasari bachaune?", "Bye"],
    ["Subha prabhat!", "Chiya kasari banaune?", "Euta joke sunau na."],
]


def post(url, key, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **({"X-API-Key": key} if key else {})})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())


def get(url, key):
    req = urllib.request.Request(url, headers={"X-API-Key": key} if key else {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


async def user(i, args):
    uid, sid = f"user{i}", None
    for msg in SCRIPTS[i % len(SCRIPTS)]:
        payload = {"user_id": uid, "message": msg, **({"session_id": sid} if sid else {})}
        out = await asyncio.to_thread(post, f"{args.url}/chat", args.api_key, payload)
        sid = out["session_id"]
        print(f"[{uid}] {msg!r}\n        -> {out['reply']!r} ({out['latency_ms']} ms)")
    hist = await asyncio.to_thread(get, f"{args.url}/sessions/{uid}/{sid}", args.api_key)
    mine = [m["content"] for m in hist["messages"] if m["role"] == "user"]
    assert mine == SCRIPTS[i % len(SCRIPTS)], f"{uid} history mixed up: {mine}"
    return uid


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--users", type=int, default=6)
    ap.add_argument("--api-key", default="")
    args = ap.parse_args()
    t0 = time.time()
    done = await asyncio.gather(*(user(i, args) for i in range(args.users)))
    print(f"\nOK: {len(done)} users chatted concurrently, histories isolated. {time.time() - t0:.1f}s total")


if __name__ == "__main__":
    asyncio.run(main())
