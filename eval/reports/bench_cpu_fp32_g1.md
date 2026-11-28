# CPU serving benchmark: `checkpoints/gemma3-270m-trim-nepali`

2026-11-28 08:22 · threads=4 · decode = 48 forced greedy tokens · reply time assumes 80 tokens

## Memory and load

| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |
|---|---|---|---|---|---|
| fp32 | 1.8 s | 951 MB | 728 MB | 951 MB | – |

Python + torch + transformers baseline: ~241 MB. Serving peak = max over load, the 512-token prefill and batch 8 decode (KV cache included).

## Speed

| variant | prefill | batch 1 | batch 4 | batch 8 |
|---|---|---|---|---|
| fp32 | 927 ms / 605 tok | 30.1 tok/s (2.7 s/reply) | 73.2 tok/s (4.4 s/reply) | 114.5 tok/s (5.6 s/reply) |
