# CPU serving benchmark: `checkpoints/smollm2-360m-nepali-v6`

2026-11-28 08:22 · threads=4 · decode = 48 forced greedy tokens · reply time assumes 80 tokens

## Memory and load

| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |
|---|---|---|---|---|---|
| fp32 | 3.7 s | 2337 MB | 1650 MB | 2337 MB | – |

Python + torch + transformers baseline: ~226 MB. Serving peak = max over load, the 512-token prefill and batch 8 decode (KV cache included).

## Speed

| variant | prefill | batch 1 | batch 4 | batch 8 |
|---|---|---|---|---|
| fp32 | 2323 ms / 575 tok | 13.8 tok/s (5.8 s/reply) | 24.2 tok/s (13.2 s/reply) | 30.0 tok/s (21.3 s/reply) |
