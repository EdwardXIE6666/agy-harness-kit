---
name: colab-offload
description: SOTA two-track zero-leak Google Colab compute offload with AST auto-routing, ordered GPU failover, secret-safe Merkle sync, watchdog traps, and structured JSON receipts.
---

# Unified Zero-Leak Colab Compute Offload (v2.1)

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

## 3.5. Cold/Hot 3-Tier Storage & Keep-Alive Transfer (`Frequency x Size x Lifecycle`)

| Tier | Workload / Artifact | Transport & Storage | Rule |
| :--- | :--- | :--- | :--- |
| **Tier 1: Hot Code & Small Artifacts** (`< 20 MB`, high churn) | Git code, scripts, configs, `~250 KB` 3x2 cloud QA contact sheets | `scripts/colab_xfer.py` (in-process `requests.Session` Keep-Alive pool, 2 MiB chunks, `workers=2`, `45s` connect timeout, auto 401/403 token refresh, 5x exponential backoff, SHA-256 verification, `colab-runtime-proxy-token=REDACTED` stderr scrubbing; wired into `colab_offload.py`) | Works identically on headless CLI `T4` and Edge-attached `L4`/`A100`/`G4` |
| **Tier 2: Cold Heavy Reusable Assets** (`> 50 MB` to multi-GB, low churn / multi-run) | Model weights, datasets, video plates, checkpoints, heavy renders | Google Drive `/MyDrive/_colab_hub/{assets,weights,checkpoints,outputs}` | Upload once, reuse across runs, survive VM teardowns (`colab_xfer.py` warns on `>50 MB`) |
| **Tier 3: Active Compute Scratch** (ephemeral VM runtime) | `node_modules`, `pip` wheels, extracted frames, training loops, renders | **Always `/content/work` local NVMe SSD** | **NEVER** run `npm install`, `pip`, `git`, rendering, or training I/O directly inside `/content/drive` (FUSE RPC bottleneck); Stage-In to `/content/work` and Stage-Out before `colab stop` |

```python
import os, shutil

HUB, WORK = "/content/drive/MyDrive/_colab_hub", "/content/work"
os.makedirs(WORK, exist_ok=True)
if os.path.isdir("/content/drive/MyDrive"):
    for sub in ("assets", "weights", "checkpoints", "outputs"):
        os.makedirs(f"{HUB}/{sub}", exist_ok=True)
    shutil.copy2(f"{HUB}/assets/input_plate.mp4", f"{WORK}/input_plate.mp4")  # Stage-In to SSD
# ... run compute strictly inside /content/work & emit ~250 KB 3x2 qa_contact_sheet.jpg for colab_xfer download ...
if os.path.isdir(HUB):
    shutil.copy2(f"{WORK}/final_out.mp4", f"{HUB}/outputs/final_out.mp4")    # Stage-Out before stop
```

## 4. Layer 4 Execution Receipt (`COLAB_RECEIPT_JSON`)

Always prints single-line `COLAB_RECEIPT_JSON={...}` (or writes `--receipt <path>`) with `job_id`, `route`, `hardware` (`nvidia-smi` VRAM probe), `sync`, `execution`, `artifacts`, and `teardown.zero_leak`.
1. Attach receipt metrics (`hardware.gpu`, `duration_sec`, `zero_leak: true`, `orphan_sessions: 0`) to Layer 4's 5-Line Delivery Receipt Card.
2. Never pass `--keep` unless actively debugging a live session.
