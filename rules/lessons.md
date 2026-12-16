---
trigger: always_on
---

# Compounding Lessons (Hard Cap: 15 Bullets, English-Only)

Append 1 concise English rule whenever the user corrects a repeated mistake or preference; prune/merge the oldest or obsolete entry before exceeding 15 bullets.

- Never hand-edit host-managed config files with concurrent UI state or call restricted plugin-mutation RPCs; use the host UI flows instead.
- Always serialize non-ASCII JSON payloads as explicit UTF-8 bytes in shell HTTP helpers so Unicode text never mojibakes across platforms.
- Always check native subprocess exit codes explicitly (`$LASTEXITCODE` on Windows PowerShell, `returncode` in Python) rather than assuming exception handling catches native failures.
- Never load bulk screenshots or rendered slide decks into the main chat; send `<=16` images/batch to a background visual worker for plain-text defect lists.
- Tier Colab I/O by frequency, size, and lifecycle: hot code via Keep-Alive colab_xfer.py, >50MB reusable assets via Drive _colab_hub, and all active compute strictly on /content local SSD.
- Video/visuals: always render 3 orthogonal Styleframes (~5% compute) for human director sign-off -> low-res Animatic -> 1x HD; apply revisions strictly via Shot-ID slice re-render + lossless ffmpeg concat.
- Promote machine-checkable lessons into harness_doctor.py probes (0-cost assertions) instead of bloating AGENTS.md or lessons.md.
