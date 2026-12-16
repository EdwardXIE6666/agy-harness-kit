<div align="center">

# ⚡ AGY Harness Kit v2.0

### **Bare AI Plays Like a Nervous Intern. Strap This On, and It Runs the Whole Engineering Org.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Prompt Architect](https://img.shields.io/badge/Skill-Prompt%20Architect%20v2.0-cyan.svg)](skills/prompt-architect/SKILL.md)
[![SSOT Rules](https://img.shields.io/badge/Rules-%3C%204.8%20KB%20SSOT-indigo.svg)](rules/AGENTS.md)
[![Colab Offload](https://img.shields.io/badge/GPU%20Offload-Two--Track%20Colab-amber.svg)](skills/colab-offload/SKILL.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20English--Only-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)

**English** | **[简体中文](README.zh-CN.md)**

<br/>

![Bare AI vs AGY Harness Kit v2.0 Benchmark](assets/benchmark.png)

</div>

---

## 🔥 Why Bare AI Loses — And Why This Kit Crushes It

> **Prompt Engineering is dead. Welcome to Harness Engineering.**
> Everyone else is begging their AI to *"think step by step"* and *"act like a senior engineer"*—and still getting generic blog advice, hallucinated UI text, broken code, and 40-minute doom loops.
>
> **AGY Harness Kit v2.0** doesn't ask nicely. It locks a **`< 4.8 KB` Single-Source-of-Truth control plane** + our flagship **[`prompt-architect`](skills/prompt-architect/SKILL.md)** compiler onto **any** frontier model. Drop **one sloppy 5-word sentence** and watch the agent flip into **AI-First Driver** mode: challenge weak premises, ground itself in real logs/files & SOTA benchmarks, output a **Top-1% Studio/Staff-Engineer Master Spec** (`SKILL.md` + 5 domain schemas), verify with hard machine gates, and hand you a **10-second executive decision card**.

### 📊 6-Dimension Quantitative Evaluation: Bare AI vs. AGY Harness Kit v2.0

Same frontier model family. Identical casual 1-line prompts. Zero user hand-holding.

| Dimension | Standard Metric | 🤡 Bare AI (No Harness) | ⚡ **With AGY Harness Kit v2.0** | Quantitative Lift |
| :--- | :--- | :---: | :---: | :---: |
| **D1 · Task Resolution** | SWE-sweep `Pass@1` | `12.8%` | **`39.0%`** | **`+26.2 pp (3.05×)`** |
| **D2 · Schema Recall** | Required Studio/Eng Dimensions Covered | `15.4%` (`2/13`) | **`100.0%` (`13/13`)** | **`+84.6 pp (6.5×)`** |
| **D3 · Constraint Density** | Verifiable Specs / Thresholds per Task | `~6 params` | **`48+ params`** | **`8.0×` Density** |
| **D4 · Empirical Grounding** | Primary Files / Logs / SOTA Checked | `0 checks` | **`19–50 checks`** *(62 real logs)* | **Zero Guesswork** |
| **D5 · Verification Rigor** | Machine Proof Coverage & Doctor Gate | `0%` (`0 cmds`) | **`100%`** *(5-Line Receipt + `100/100`)* | **No Receipt, No Done** |
| **D6 · Context & Cache Econ** | SSOT Size · KV-Cache Hit · Scout Cap | Unbounded / Wall | **`4.13 KB` · `91%–93.5%` · `10s` Card** | **`-71.3%` Fresh-In Bloat** |

<br/>

![Token, KV-Cache and Cost Economics](assets/token_economics.png)

---

## 👑 Crown Jewel: The `prompt-architect` Skill

Most "prompt enhancer" skills just sprinkle synonyms like *"cinematic, ultra-detailed, high quality"* and call it a day. **`skills/prompt-architect` treats sloppy adjectives as compile errors.**

1. **8–12 Precision Terms Reframe**: Translates vague wishes into hardcore domain vocabulary (`Spring Damper Physics`, `Kinetic Typography`, `-14 LUFS`, `Idempotency Key`, `Impedance Matching`).
2. **5 Domain Ceiling Schemas** ([`schemas.md`](skills/prompt-architect/schemas.md)): Enforces studio/staff-engineer granularity across **Video/Motion** (millisecond/frame tables, easing math, WCAG palette, 4-layer audio), **Software/Agent Engineering** (contracts, state machine, SLOs, threat matrix, executable proof harness), **Visual/3D/CAD**, **Hardware/PCB**, and **Strategy/Decks**.
3. **Dual-Surface Delivery (Zero Chat-Wall Spam)**: Keeps **you** in a crisp **10-second A/B decision brief** (`1 / 2 / Go`) while automatically writing any `>40`-line Master Spec to a dedicated `.md` blueprint that downstream subagents/coders execute verbatim without guessing.
4. **Pareto Hard Scout Cap (`<= 15` calls)**: Bans agents from getting lost inside `node_modules/`, `site-packages/`, or `dist/`—delivering **95/100 staff-grade plans fast**, without burning half your quota.

<br/>

![Prompt Architect Dual-Surface Engine](assets/prompt_architect_flow.png)

---

## 🔥 What Else Is Packed Into v2.0

1. **🧠 AI-First Driver + 3 Pause Gates**: Stops obeying mediocre prompts blindly. Challenges bad assumptions upfront, runs all low-risk reversible loops (`scout -> build -> verify -> fix -> v1`) autonomously, and ONLY bothers you on **3 gates**: irreversible/paid actions, true taste/business forks (`1/2/Go`), or human auth/physical blockers.
2. **🩺 Benchmark First & Micro-Coaching**: Forces SOTA lookup before inventing from scratch, and closes pitches with 2–3 razor-sharp lines contrasting *ordinary vs. top-tier approach*.
3. **📋 Mandatory 5-Line Delivery Receipt Card**: `Benchmark/Source | Artifacts/Links | Machine Proof (cmd+output) | Risks/Decisions | Micro-Coaching`. Zero fake "done" claims.
4. **📈 Self-Evolving `lessons.md` + `PROJECT_MAP.md`**: Every mistake permanently hardens the rules (capped at `15` bullets so it never bloats).
5. **⚡ Zero-Bloat `"flash"` Auto-Handoff + `harness_doctor.py`**: Eliminates hidden `xhigh` token burn on handoff turns by defaulting continuation threads to `"flash"`, and audits your entire harness in 1 second (`0` CJK drift, `< 5 KB` cap, `0` leaked paths/secrets).

<br/>

![AI-First Driver, 3 Human Gates & Proof Lifecycle](assets/guardrail_lifecycle.png)

---

## 🌩️ Zero-Leak Cloud GPU Offload: Two-Track Colab Engine

Local laptops choke on LoRA fine-tuning, ComfyUI, Whisper large-v3, and Blender Cycles. Meanwhile, raw `colab-cli` breaks on high-tier GPUs (`L4`, `G4 96GB`, `A100`, `H100`) with upstream **HTTP `503` on `/tun/m/assign` (`googlecolab/google-colab-cli#292`)** — and forgotten VMs silently burn paid compute units (`CCUs`) overnight.

**`agy-harness-kit` turns cloud GPUs into a zero-friction, zero-leak local subprocess:**

![Two-Track Colab Cloud GPU Offload Workflow](assets/colab_offload_flow.png)

- **Track 1 (`CPU` / `T4` ~17s CLI Boot)**: Automated cold-start with `COLAB_CLI_ASSIGN_RETRIES=0` fast-fail protection.
- **Track 2 (`L4` / `G4 96GB` / `A100` / `H100` Zero-503 Bridge)**: Click **Connect** once in Colab Web UI (`~5s`), then run `python scripts/colab_offload.py --attach -s gpu` — `colab_attach.py` hijacks the live server proxy token directly into local `colab-cli` state, **100% bypassing `#292` HTTP 503**.
- **Guaranteed `0.00 CCU/hr` Teardown**: Auto-zips `--upload` directories into `/content/work/`, injects `--pip` / `--env`, pulls `--download` outputs, and wraps execution in an unbreakable `try ... finally` block that executes `colab stop` + `colab sessions` + `colab usage` even on crash or timeout.

---

## 🏗️ 5-Layer Architecture

![AGY Harness Kit 5-Layer Architecture](assets/architecture.png)

---

## 📦 What's in the Box

| File | Footprint | Role |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](rules/AGENTS.md) | **`< 4.8 KB` SSOT** | Master control brain: AI-First driver, `prompt-architect` trigger, 3 gates, receipt card, stop-loss |
| [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) | **New Crown Jewel** | Top-1% Master Spec compiler + Pareto scout budget + Dual-Surface zero-bloat delivery |
| [`skills/prompt-architect/schemas.md`](skills/prompt-architect/schemas.md) | **5 Domain Matrices** | Quantitative dimension checklists (Video, Software, Visual/3D, Hardware/PCB, Strategy) |
| [`rules/lessons.md`](rules/lessons.md) | Hard Cap 15 Bullets | Self-evolving compounding mistake memory |
| [`rules/coding-executor.md`](rules/coding-executor.md) | Optional Split Rule | Vendor-neutral threshold (`<=3 files & <=150 lines` direct vs external coder) |
| [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-Platform Py 3 | Fast `"flash"` automated continuation conversation handoff |
| [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) | Cloud GPU Skill | Two-track `T4` CLI & Web-to-CLI `L4/G4/A100` offload playbook + 0-leak proof gate |
| [`scripts/colab_offload.py`](scripts/colab_offload.py) | Zero-Leak Runner | Auto-zips inputs, runs remote `.py`/`.ipynb`, pulls artifacts, guarantees `colab stop` |
| [`scripts/colab_attach.py`](scripts/colab_attach.py) | Zero-503 Bridge | Adopts live Colab Web UI runtime tokens into `colab-cli` (bypasses issue `#292`) |
| [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1-Second Guardrail | Verifies rule size, 0 CJK drift, zero leaked paths/secrets, and dry-run health |
| [`assets/`](assets) | 6 Dark-Mode Visuals | `benchmark.png`, `prompt_architect_flow.png`, `token_economics.png`, `guardrail_lifecycle.png`, `colab_offload_flow.png`, `architecture.png` |

---

## ⚡ 30-Second Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Drop rules/ and skills/prompt-architect/ into your agent config directory
#    (Antigravity plugin rules/ + skills/, Claude Code, Cursor, or repo root)
#    Optional: set <USER_LANGUAGE> and <USER_ADDRESS> in rules/AGENTS.md

# 3. Verify 100/100 mechanical hygiene in 1 second
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. (Optional) Dry-run Two-Track Colab Cloud GPU offload locally (0 billing)
python scripts/colab_offload.py --gpu T4 --dry-run scripts/harness_doctor.py
```

> **If AGY Harness Kit v2.0 + `prompt-architect` just turned your sloppy 1-liners into Top-1% engineering deliverables, drop a ⭐ Star and stop letting bare AI waste your tokens.**

---

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
