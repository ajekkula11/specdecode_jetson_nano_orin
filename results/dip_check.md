# Dip check: where does the 4-user slowdown come from?

Time per generation step in milliseconds, plain decoding (no speculation), Qwen3-4B.
Raw model: `llama-batched-bench` with the sweep's settings (`-c 8192 -fa on -ctk/-ctv q8_0`), 128-token prompt, 128 generated tokens, B requests decoded together.
Server: median over requests of `predicted_ms / predicted_n` reported by llama-server in the sweep.

| Requests | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Raw model | 54 | 60 | 63 | 51 | 54 | 56 | 57 | 59 |
| Server, chat | 54 | 70 | 119 | 112 | 110 | 96 |  | 69 |
| Server, summarize | 55 | 118 | 160 | 156 | 171 | 166 |  | 112 |

The raw model has no dip at 4 (51 ms, one of the fastest), so the GPU kernels are not the cause. Through llama-server the step time rises sharply from 3 to 6 requests and falls again at 8, when all 8 server slots are busy (chat: 54 ms at 1 and 69 ms at 8, but 96 to 119 ms at 3 to 6). So the slowdown comes from how the server runs a partly filled set of slots. Summaries are slower at every load above 1 because their longer prompts (about 420 tokens) are processed in between decode steps. The exact mechanism was not investigated. Draft and plain both go through the same server, so the speedup comparison is unaffected.
