---
name: colab-offload
description: SOTA strongest-first zero-leak Google Colab compute offload with AST auto-routing, ordered GPU failover, secret-safe Merkle sync, watchdog traps, and structured JSON receipts.
---

# Unified Zero-Leak Colab Compute Offload (v2.1)

Adapts **SkyPilot**, **Modal**, **OpenHands**, and **Ray** offload primitives into a zero-dependency runner (`scripts/colab_offload.py`) wired directly into Layers 2, 3, and 4. **Always provision the strongest GPU available (`H100 > G4 > A100 > L4`), reserving 2-core `T4` strictly as last-resort fallback.**

## 1. Unified Route Classifier (`--route auto|local|colab`)

AST/regex preflight (`_detect_workload_route`) inspects imports (`torch`, `transformers`, `diffusers`, `vllm`, `faster_whisper`, `jax`, `unsloth`, `bpy`):

| Workload | Route | Provisioning Priority |
| :--- | :--- | :--- |
| Plain Python, Git, docs, MCP/UI, `<10s` checks | **`local`** (`--route auto`) | Local Python (`0s` cold boot) |
| Heavy ML, Remotion video, ComfyUI, Cycles, Whisper | **`colab` Primary (`--attach`)** | Strongest-First `H100 → G4 → A100 → L4` Web Connect + `colab_attach.py` (Zero `#292` 503) |
| Headless fallback only (when Web UI unavailable) | **`colab` CLI Fallback** | `--gpu H100,G4,A100,L4,T4` (`COLAB_CLI_ASSIGN_RETRIES=0` fast-fail) |

## 2. Strongest-First Provisioning & WebSocket Hygiene

- **Primary Track (`H100` → `G4 96GB` → `A100` → `L4` Web-to-CLI Bridge)**: Open `https://colab.research.google.com`, select the strongest GPU, click **Connect**, run `colab-attach -s gpu`, and **immediately navigate the browser tab to `about:blank`** before running `colab exec` (prevents kernel WebSocket contention):
```bash
python scripts/colab_offload.py --attach -s gpu --upload ./src --download /content/work/out.pt train.py
```
- **Fallback CLI Chain**: Default `--gpu` chain is `H100,G4,A100,L4,T4` with `COLAB_CLI_ASSIGN_RETRIES=0` on high tiers so HTTP 503 fails fast cleanly down to the strongest available runtime.

## 3. Secret-Safe Merkle Sync & 3-Tier Storage (`Frequency x Size x Lifecycle`)

- **Privacy Redline + Hash Cache (`ws_<sha256[:12]>`)**: `--upload` prunes `.git`, `node_modules`, `__pycache__`, `.venv`, `dist`, `build`, blocks `.env`, `*.pem`, `*.key`, `id_rsa*`, `*secret*`, `*credential*`, `token.json` (`skipped_sensitive`), and uses `colab_xfer.py` Keep-Alive chunked transport (`<20 MB` hot code). Store `>50 MB` reusable weights/plates in Drive `_colab_hub`; run all active I/O strictly on `/content/work` local NVMe SSD.
- **Timeout & Signal Trap**: `--timeout <sec>` defaults to `1800`s; `SIGINT`/`SIGTERM` triggers guaranteed zero-leak `colab stop`.

## 4. Layer 4 Execution Receipt (`COLAB_RECEIPT_JSON`)

Always prints single-line `COLAB_RECEIPT_JSON={...}` (or writes `--receipt <path>`) with `job_id`, `route`, `hardware` (`nvidia-smi` VRAM probe), `sync`, `execution`, `artifacts`, and `teardown.zero_leak`.
1. Attach receipt metrics (`hardware.gpu`, `duration_sec`, `zero_leak: true`, `orphan_sessions: 0`) to Layer 4's 4-Line Delivery Receipt Card.
2. Never pass `--keep` unless actively debugging a live session.
