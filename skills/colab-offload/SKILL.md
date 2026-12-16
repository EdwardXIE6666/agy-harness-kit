---
name: colab-offload
description: SOTA L4-to-A100 zero-leak Google Colab compute offload with AST auto-routing, BF16-on-T4 hard block, SSH guard, secret-safe Merkle sync, watchdog traps, and 7-attack 0-CCU verification.
---

# Unified Zero-Leak Colab Compute Offload (v2.2)

Adapts **SkyPilot**, **Modal**, **OpenHands**, and **Ray** offload primitives into a zero-dependency runner (`scripts/colab_offload.py`) wired directly into Layers 2, 3, and 4. **Default policy: `L4 (<=22GB VRAM)` -> `A100 (>22GB VRAM)`, and hard-block BF16 / modern models on `T4` (`2.6 vs 65 TFLOPS = 25x slower`) unless `--allow-t4-bf16` is explicitly passed.**

## 1. Unified Route Classifier (`--route auto|local|colab`)

AST/regex preflight (`_detect_workload_route`) inspects imports (`torch`, `transformers`, `diffusers`, `vllm`, `faster_whisper`, `jax`, `unsloth`, `bpy`):

| Workload | Route | Provisioning Priority |
| :--- | :--- | :--- |
| Plain Python, Git, docs, MCP/UI, `<10s` checks | **`local`** (`--route auto`) | Local Python (`0s` cold boot) |
| Heavy ML, Remotion video, ComfyUI, Cycles, Whisper | **`colab` Primary (`--attach`)** | `L4 (<=22GB)` -> `A100 (>22GB)` Web Connect + `colab_attach.py` + `about:blank` |
| Headless CLI fallback (when Web UI unavailable) | **`colab` CLI Chain** | `--gpu L4,A100` (`COLAB_CLI_ASSIGN_RETRIES=0`; no silent T4 downgrade) |

## 2. Primary Web Bridge, SSH Guard & Hard Blocks

- **Primary Track (`L4` / `A100` Web-to-CLI Bridge)**: Open Colab Web UI, select `L4` or `A100`, click **Connect**, run `colab_attach.py -s gpu`, and **immediately navigate the browser tab to `about:blank`** before running `colab exec` (prevents kernel WebSocket contention):
```bash
python scripts/colab_offload.py --attach -s gpu --upload ./src --download /content/work/out.pt train.py
```
- **Fail-Closed SSH Guard (`scripts/colab_ssh_guard.py`)**: Blocks interactive `colab ssh` on unattached or CPU-only sessions so stray VMs are never spawned silently.
- **Anti-Trap Hard Blocks**:
  1. **BF16 on T4 (`rc=2`)**: Blocks both explicit `--gpu T4` and post-probe attached `Tesla T4` runtimes when the script uses `bfloat16`/`unsloth`/`diffusers`/`FluxPipeline`.
  2. **Self-Unassign Conflict (`rc=2`)**: Blocks `--self-unassign` combined with `--download` or `--keep` before VM termination can destroy artifacts.
  3. **Live Telemetry Monitor**: Use `scripts/colab_monitor.py` for non-blocking GPU/VRAM/progress inspection.

## 3. Secret-Safe Merkle Sync, 3-Tier Storage & Red-Team Suite

- **Privacy Redline + Hash Cache (`ws_<sha256[:12]>`)**: `--upload` prunes `.git`, `node_modules`, `__pycache__`, `.venv`, `dist`, `build`, blocks `.env`, `*.pem`, `*.key`, `id_rsa*`, `*secret*`, `*credential*`, `token.json` BEFORE provisioning, and uses `colab_xfer.py` Keep-Alive chunked transport (`<20 MB` hot code). Store `>50 MB` reusable weights/plates in Drive `_colab_hub`; run all active I/O strictly on `/content/work` local NVMe SSD.
- **Timeout, Signal Trap & 0-CCU Red-Team**: `--timeout <sec>` defaults to `1800`s; `SIGINT`/`SIGTERM` triggers guaranteed zero-leak `colab stop`. Verify all 7 guardrails offline with `python scripts/verify_colab_rules.py`.

## 4. Layer 4 Execution Receipt (`COLAB_RECEIPT_JSON`)

Always prints single-line `COLAB_RECEIPT_JSON={...}` (or writes `--receipt <path>`) with `job_id`, `route`, `hardware` (`nvidia-smi` VRAM probe), `sync`, `execution`, `artifacts`, and `teardown.zero_leak`.
1. Attach receipt metrics (`hardware.gpu`, `duration_sec`, `zero_leak: true`, `orphan_sessions: 0`) to Layer 4's 4-Line Delivery Receipt Card.
2. Never pass `--keep` unless actively debugging a live session.
