---
name: colab-offload
description: SOTA two-track zero-leak Google Colab compute offload with AST auto-routing, ordered GPU failover, secret-safe Merkle sync, watchdog traps, and structured JSON receipts.
---

# Unified Zero-Leak Colab Compute Offload (v2.0)

Adapts **SkyPilot**, **Modal**, **OpenHands**, and **Ray** offload primitives into a zero-dependency runner (`scripts/colab_offload.py`) wired directly into Layers 2, 3, and 4.

## 1. Unified Route Classifier (`--route auto|local|colab`)

AST/regex preflight (`_detect_workload_route`) inspects imports (`torch`, `transformers`, `diffusers`, `vllm`, `faster_whisper`, `jax`, `unsloth`, `bpy`):

| Workload | Route | Provisioning & Latency |
| :--- | :--- | :--- |
| Plain Python, Git, docs, MCP/UI, `<10s` checks | **`local`** (`--route auto`) | Local Python (`0s` cold boot) |
| Light ML, Whisper, small PyTorch | **`colab` Track 1** (`--gpu T4` / `L4,T4,CPU`) | CLI + `COLAB_CLI_ASSIGN_RETRIES=0` failover (~17s) |
| Heavy `L4`, `G4 96GB`, `A100`, `H100`, ComfyUI, Cycles | **`colab` Track 2** (`--attach -s gpu`) | Web Connect (~5s) + `colab_attach.py` (Zero `#292` 503) |

## 2. Two-Track Provisioning & Ordered Failover

- **Track 1 (CLI + Failover Chain)**: `--gpu L4,T4,CPU` probes tiers in order with `COLAB_CLI_ASSIGN_RETRIES=0` on high tiers so HTTP 503s fail fast instead of stalling.
- **Track 2 (`L4`/`G4`/`A100`/`H100` Web-to-CLI Bridge)**: Open `https://colab.research.google.com`, select GPU, click **Connect** once, then run:
```bash
python scripts/colab_offload.py --attach -s gpu --gpu A100 --upload ./src --download /content/work/out.pt train.py
```

## 3. Secret-Safe Merkle Sync & Watchdog Guardrails

- **Privacy Redline + Hash Cache (`ws_<sha256[:12]>`)**: `--upload` prunes `.git`, `node_modules`, `__pycache__`, `.venv`, `dist`, `build`, blocks `.env`, `*.pem`, `*.key`, `id_rsa*`, `*secret*`, `*credential*`, `token.json` (`skipped_sensitive`), and skips duplicate uploads on `--use-existing` cache hits.
- **Timeout & Signal Trap**: `--timeout <sec>` defaults to `1800`s (30m); `SIGINT`/`SIGTERM` triggers immediate zero-leak teardown. `--dry-run` validates locally with zero billing.

## 4. Layer 4 Execution Receipt (`COLAB_RECEIPT_JSON`)

Always prints single-line `COLAB_RECEIPT_JSON={...}` (or writes `--receipt <path>`) with `job_id`, `route`, `hardware` (`nvidia-smi` VRAM probe), `sync`, `execution`, `artifacts`, and `teardown.zero_leak`.
1. Attach receipt metrics (`hardware.gpu`, `duration_sec`, `zero_leak: true`, `orphan_sessions: 0`) to Layer 4's 5-Line Delivery Receipt Card.
2. Never pass `--keep` unless actively debugging a live session.
