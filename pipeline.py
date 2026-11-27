"""Reply routing shared by server.py and eval/generate.py: guardrail -> calculator -> model.

route(user_message) returns (source, fixed_reply) for messages that must not reach the model,
or (None, None) to let the model answer. source is "guardrail:<category>" or "calculator".
"""
import calc
import guardrail


def route(message: str):
    g = guardrail.check(message)
    if g:
        return f"guardrail:{g.category}", g.reply
    c = calc.solve(message)
    if c:
        return "calculator", c
    return None, None
