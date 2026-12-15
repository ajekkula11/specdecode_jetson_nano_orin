# When Does Speculative Decoding Stop Helping on an 8 GB Edge Board?

End-of-semester research project (Research Methods). The project measures speculative decoding with several concurrent users on one NVIDIA Jetson Orin Nano Super (8 GB unified memory), finds the user count where it stops helping, and tests a simple load-based on/off switch.

Status: **Steps 4, 5 and 6 done**: full sweep (120 runs), analysis, and the load-aware switch test, all in [results/](results/README.md). Draft-model speculation helps up to about 4 to 5 users and slows things down from 6 (chat) and at 8 (both tasks); an extra sweep at 3, 5 and 6 users pinned this down. A switch that restarts the server to turn speculation on and off works, but each switch costs about a minute, so on 3-minute quiet and busy periods it is slower than leaving speculation off (0.79x). Step 7 in progress: first paper draft in [paper/main.pdf](paper/main.pdf) (Word version: [paper/paper_draft.docx](paper/paper_draft.docx)); final 17-slide presentation in [paper/presentation.pptx](paper/presentation.pptx). See [PLAN.md](PLAN.md) for the full step list. This README is updated at the end of each step.

## Research question

At how many concurrent users does speculative decoding stop beating plain decoding on an 8 GB Jetson Orin Nano, for draft-model and n-gram speculation?

## Hypothesis

1. Draft-model speculation stops beating plain decoding at 2 to 4 concurrent users. On datacenter GPUs, AgentSpec [2] reports that speculative decoding becomes slower than plain decoding once the maximum batch size exceeds 32 (Qwen-3-8B, vLLM).
2. N-gram speculation keeps helping up to a higher user count on tasks that copy from the input, because it needs almost no extra memory.
3. A simple threshold switch built from the measured crossover points matches or beats every fixed setting on traffic that goes from quiet to busy and back.

## Gap this fills

| Paper | What it tested | What it did not test |
|---|---|---|
| Nightjar [1] | Adaptive switching on RTX 4090, A100, L20 | Unified-memory edge boards; n-gram only at light load |
| AgentSpec [2] | Batch sizes up to 256 on datacenter GPUs | Small batches on a memory-limited device |
| SLED [3] | Orin Nano as drafter, target on 4x A100 | Whole job on one edge board |
| EdgeLoRA [4] | 1 to 20 slots on Orin Nano | Speculative decoding |
| MemSpec [5] | Speculation on the same 8 GB Orin Nano | More than one user at a time |

## Scope

**In scope (minimum to finish):**
- One model pair: Qwen3-4B (target) and Qwen3-0.6B (draft), 4-bit GGUF. (Qwen3-1.7B was tried first; the draft made it slower, see `bench/server_cmds.md`.)
- Three modes: no speculation, draft model, n-gram (`ngram-simple`)
- Four load levels: 1, 2, 4, 8 concurrent users
- Two task types: summarization (copies from the input) and open-ended chat
- Metrics: generated tokens/sec (total), per-request latency, time to first token, board power from `tegrastats`
- 5 repeats per setting, 95% confidence intervals
- One threshold switch, tested on one quiet, busy, quiet traffic trace

**Optional (only if time allows):** a third task type (code editing).

**Out of scope:** multi-GPU serving, edge-to-cloud setups, training new draft models, EAGLE-style drafters.

## Hardware

Captured with [`scripts/collectspecs.sh`](scripts/collectspecs.sh). Full output: [`hardware/jetson_specs.md`](hardware/jetson_specs.md).

| Item | Value |
|---|---|
| Board | NVIDIA Jetson Orin Nano Engineering Reference Developer Kit Super (p3768-0000 + p3767-0005) |
| CPU | 6x Arm Cortex-A78AE, up to 1.73 GHz (1.34 GHz cap in 25W mode) |
| GPU | Ampere iGPU, 4 TPCs active, up to 918 MHz in 25W mode |
| Memory | 7.4 GiB usable LPDDR5, shared by CPU and GPU; 3.7 GiB zram swap |
| Free memory at capture | about 3.6 GiB available (desktop session running) |
| Storage | 119 GB microSD/eMMC (`mmcblk0`), 82 GB free |
| OS | Ubuntu 22.04.5, kernel 5.15.148-tegra |
| Jetson Linux | L4T R36.4.7 (JetPack 6.2.x series) |
| CUDA / TensorRT | CUDA 12.6 (nvcc 12.6.68), TensorRT 10.3 |
| Power mode | 25W (`nvpmodel` mode 1) |
| Toolchain | gcc 11.4, CMake 3.22.1, Python 3.10.12, git 2.34.1 |
| Second machine | Mac with M4 Max (analysis and writing only) |

### Known issues found in the spec capture

- **PyTorch cannot see the GPU.** The pip-installed `torch 2.11.0+cu130` was built for CUDA 13.0, but the Jetson driver is CUDA 12.6, so `torch.cuda.is_available()` returns `False`. This project does not need PyTorch; inference runs in llama.cpp.
- **NumPy and SciPy conflict.** NumPy 2.2.6 (user site-packages) is too new for system SciPy 1.8.0. The benchmark client uses its own virtual environment to avoid this.
- **Half the RAM is used at idle.** Running the board without the desktop (headless) frees memory for the models and KV cache.

## Software stack

- **Inference server:** [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server`, built from source with CUDA. It supports parallel slots (`-np`), draft-model speculation (`-md`), and n-gram speculation (`--spec-type ngram-simple`) in one binary, so one tool covers all three modes. The commit used is pinned in [`bench/LLAMA_CPP_COMMIT`](bench/LLAMA_CPP_COMMIT) because flag names change between versions.
- **Load generator:** a small Python script that sends N concurrent requests to the server's OpenAI-compatible endpoint.
- **Power:** `tegrastats` logged at 100 ms during each run.
- **Analysis:** Python (pandas, matplotlib) on the Mac.

## Setup

On the Jetson:

```bash
# 1. Free memory: boot without the desktop (undo with graphical.target)
sudo systemctl set-default multi-user.target && sudo reboot

# 2. Lock power mode and clocks for repeatable runs
sudo nvpmodel -m 1          # 25W
sudo jetson_clocks

# 3. Build llama.cpp with CUDA (Orin GPU is compute capability 8.7)
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
git checkout "$(cat ../bench/LLAMA_CPP_COMMIT)"
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=87 -DCMAKE_BUILD_TYPE=Release
cmake --build build -j6 --target llama-server

# 4. Benchmark client
# none needed on the Jetson: the bench scripts use the Python standard library only
```

Models (4-bit `Q4_K_M` GGUF) go in `~/models/` and are not committed.

Running the sweep:

```bash
# One time: let the sweep clear the file cache without a password prompt
echo "$USER ALL=(root) NOPASSWD: /usr/bin/tee /proc/sys/vm/drop_caches" | sudo tee /etc/sudoers.d/dropcaches
sudo chmod 440 /etc/sudoers.d/dropcaches && sudo visudo -c

python3 bench/fetch_prompts.py     # once: 40 summarization + 40 chat prompts
sudo jetson_clocks
bash bench/run_sweep.sh            # inside tmux; about 3 hours
```

## Repository layout

```
README.md            this file
PLAN.md              step-by-step plan and timeline
hardware/            spec capture from the board
scripts/             spec collection script
bench/               load generator, run scripts, pinned llama.cpp commit
results/             raw CSV logs and tegrastats logs
paper/               IEEE conference-style paper (LaTeX, PDF, Word) and presentation slides
```

## Paper format

IEEE conference template (two columns, 6 to 8 pages), the common format for CS work in the US.

## References

[1] R. Li, Z. Zhang, L. Zhang, H. Wang, X. Fu, and Z. Lai, "Nightjar: Dynamic adaptive speculative decoding for large language models serving," arXiv:2512.22420, 2025.

[2] X. Wang, Z. Miao, Y. Zhu, H. Shen, Z. Wan, F. Yang, and M. Zhang, "AgentSpec: Speculative decoding for batch inference of LLM agents," arXiv:2608.24004, Aug. 2026.

[3] X. Li et al., "SLED: A speculative LLM decoding framework for efficient edge serving," in Proc. ACM/IEEE SEC '25, 2025, doi: 10.1145/3769102.3770608.

[4] Z. Shen et al., "EdgeLoRA: An efficient multi-tenant LLM serving system on edge devices," in Proc. MobiSys '25, 2025, doi: 10.1145/3711875.3729141.

[5] "MemSpec: Memory-aware runtime for adaptive draft scheduling in speculative decoding on edge devices," in Proc. LCTES 2026; arXiv:2608.10362.
