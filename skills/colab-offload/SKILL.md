---
name: colab-offload
description: Two-track zero-leak Google Colab GPU/CPU compute offload workflow bypassing high-tier CLI 503 failures with guaranteed runtime shutdown.
---

# Two-Track Zero-Leak Colab GPU Offload

Offload heavy compute to Google Colab GPUs while keeping source code, docs, editors, and daemons local. Always enforce zero-leak teardown (`0.00 CCU/hr`).

## 1. Local vs. Colab Decision Matrix

| Workload | Route | Reason |
| :--- | :--- | :--- |
| Git, docs, small scripts, UI/MCP, `<10s` tests | **Local** | Zero cold-boot latency |
| ML/LoRA fine-tuning, ComfyUI, Whisper, Cycles render, 4K upscale | **Colab GPU** | VRAM & RAM bound |
| High-RAM CPU batch builds / large archive ETL | **Colab CPU/High-RAM** | Memory bound |

## 2. Two-Track Provisioning (Zero-503 Guarantee)

Official `colab-cli` supports automated `CPU` and `T4` assignment, while high-tier runtimes (`L4`, `G4`, `A100`, `H100`) frequently fail with HTTP `503` via CLI assignment (`googlecolab/google-colab-cli#292`). Use two tracks:

### Track 1: `CPU` / `T4` Fast CLI Track (~17s Boot)
`colab_offload.py` sets `COLAB_CLI_ASSIGN_RETRIES=0` so non-`T4`/`CPU` CLI failures fast-fail immediately without burning retry loops:
```bash
python scripts/colab_offload.py --gpu T4 --pip torch --download outputs/train.log train.py
```

### Track 2: `L4` / `G4` / `A100` / `H100` Web-to-CLI Bridge
1. Open `https://colab.research.google.com` in browser, select runtime (`G4` 96GB / `A100` / `L4`), and click **Connect** once (`~5s`).
2. Adopt the live assignment into `colab-cli` session storage and run remotely:
```bash
python scripts/colab_offload.py --attach -s gpu --gpu A100 --upload ./data --download ./artifacts/out.pt run_job.py
```
Or inspect/adopt standalone with `python scripts/colab_attach.py --list` / `python scripts/colab_attach.py -s gpu --gpu G4`.

## 3. Ephemeral `/content` Hygiene & Runner Flags

- **Ephemeral Workspace**: Remote `/content` is wiped on stop. Package inputs with `--upload` (supports files or directories; directories auto-zip and extract remotely) and pull outputs before exit via `--download`.
- **Key Flags**:
  - `--pip <pkg ...>`: Pre-install packages on the remote VM before execution.
  - `--env KEY=VAL`: Inject environment variables without touching remote disks.
  - `--timeout <sec>`: Remote script execution timeout (default `3600`).
  - `--keep`: Keep VM alive after script exit ONLY for multi-step debugging (manual cleanup mandatory).
  - `--dry-run`: Validate full command sequence locally without spawning or billing a VM.

## 4. Mandatory 3-Point Zero-Leak Proof Gate

`colab_offload.py` wraps execution in a `try ... finally` block that stops the runtime even if the script crashes or times out. Before reporting completion:
1. Confirm `[STOP]`, `[CLEAN]`, and `[USAGE]` phases ran cleanly (`colab stop` issued).
2. Verify active sessions list is empty (`colab sessions` reports 0 active sessions unless `--keep` was explicitly requested).
3. Confirm expected artifacts downloaded cleanly to local workspace.
