# Server launch commands and Step 1 smoke test

llama.cpp commit: see `LLAMA_CPP_COMMIT`. Board: headless, 25W, `jetson_clocks` on, 6.9 GiB available RAM after boot.

Build:
```
export PATH=/usr/local/cuda/bin:$PATH
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=87 -DCMAKE_BUILD_TYPE=Release
cmake --build build -j6 --target llama-server
```
`./build/bin/llama-server --list-devices` shows `CUDA0: Orin (7619 MiB, 6822 MiB free)`.

## Launch commands (1 slot, smoke test)

| Mode | Command |
|---|---|
| none | `llama-server -m Qwen_Qwen3-1.7B-Q4_K_M.gguf -ngl 99 -np 1 -c 2048 --port 8080` |
| draft | `llama-server -m Qwen_Qwen3-1.7B-Q4_K_M.gguf -md Qwen_Qwen3-0.6B-Q4_K_M.gguf --spec-type draft-simple -ngl 99 -ngld 99 -np 1 -c 2048 --port 8080` |
| n-gram | `llama-server -m Qwen_Qwen3-1.7B-Q4_K_M.gguf --spec-type ngram-simple -ngl 99 -np 1 -c 2048 --port 8080` |

Note: speculation is off by default in this version. `-md` alone does not enable it; `--spec-type` is required.

## Smoke test results (single request, temperature 0, `/no_think`)

| Mode | Prompt | Tokens/sec | Drafted | Accepted |
|---|---|---|---|---|
| none | "Explain what a GPU is in 3 sentences." | 43.5 | n/a | n/a |
| draft (0.6B) | same | 29.2 | 93 | 43 (46%) |
| n-gram | same | 43.4 | 0 | 0 |
| n-gram | "Repeat this paragraph exactly" | 120.4 | 48 | 40 (83%) |

| none (4B target) | GPU question | 19.0 | n/a | n/a |
| none (4B target) | copy paragraph | 18.9 | n/a | n/a |

The 4B first failed with `cudaMalloc failed: out of memory` because 4 GiB sat in the file cache after the download. `sync; echo 3 > /proc/sys/vm/drop_caches` fixed it (free went from 2.1 to 6.9 GiB).
| draft (0.6B) on 4B | GPU question | 23.5 (1.24x) | 84 | 40 (48%) |
| draft (0.6B) on 4B | copy paragraph | 36.0 (1.90x) | 45 | 42 (93%) |

The 4B + draft server first failed with `cudaMalloc failed: out of memory` on the draft KV cache (224 MiB), even after dropping caches and with `-lm none`: loading reads the files through the page cache, and on the Jetson that cache is not given back to the GPU. **`-lm dio` (direct I/O) fixed it.** With both models loaded at 1 slot: used 4.4 GiB, buff/cache 442 MiB, available 2.7 GiB.

**Use `-lm dio` and drop caches before every server start.**

Single requests only; not results. Step 2 decision: the 0.6B draft slows the 1.7B target (0.67x) but speeds up the 4B target (1.24x to 1.90x), so the study uses **Qwen3-4B target + Qwen3-0.6B draft**.
