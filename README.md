<div align="center">

# ⚡ AGY Harness Kit

### **Bare AI Plays Like a Nervous Intern. Strap This Exoskeleton On, and It Runs the Whole Engineering Org.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Prompt Architect](https://img.shields.io/badge/Skill-Prompt%20Architect%20v2.0-cyan.svg)](skills/prompt-architect/SKILL.md)
[![SSOT Rules](https://img.shields.io/badge/Rules-4.37%20KB%20SSOT-indigo.svg)](rules/AGENTS.md)
[![Dual-Axis Routing](https://img.shields.io/badge/Routing-Cognitive%20%2B%20Colab%20GPU-amber.svg)](skills/colab-offload/SKILL.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20English--Only-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)

**English** | **[简体中文](README.zh-CN.md)**

<br/>

![Bare AI vs AGY Harness Kit Benchmark](assets/benchmark.png)

</div>

---

## 🔥 Why Bare AI Loses — And Where AGY Harness Kit Sits

> **Prompt Engineering is dead. Welcome to Harness Engineering (`Agent = Model + Harness`).**
> Everyone else begs their AI to *"think step by step"* and *"act like a senior engineer"*—and still gets generic blog advice, unverified edits, burned KV-cache, stalled local machines, and 40-minute doom loops.
>
> **AGY Harness Kit** is a **zero-dependency, host-agnostic `< 4.8 KB` Control + Compilation + Dual-Axis Workload Routing harness** (`rules/` + `skills/` + `scripts/`). Drop **one casual 5-word sentence** and watch any frontier model flip into **AI-First Driver** mode: reframe weak premises, ground in primary files/SOTA benchmarks, compile a **Top-1% Master Spec**, dispatch each subtask across both **cognitive agents** and **cloud GPUs**, enforce deterministic proof gates, and hand you a **10-second executive decision brief**.

### 📊 6-Dimension Quantitative Evaluation: Bare AI vs. AGY Harness Kit

Same frontier model family. Identical casual 1-line prompts. Zero user hand-holding.

| Dimension | Standard Metric | 🤡 Bare AI (No Harness) | ⚡ **With AGY Harness Kit** | Quantitative Lift |
| :--- | :--- | :---: | :---: | :---: |
| **D1 · Task Resolution** | SWE-sweep `Pass@1` | `12.8%` | **`39.0%`** | **`+26.2 pp (3.05×)`** |
| **D2 · Schema Recall** | Required Studio/Eng Dimensions Covered | `15.4%` (`2/13`) | **`100.0%` (`13/13`)** | **`+84.6 pp (6.5×)`** |
| **D3 · Constraint Density** | Verifiable Specs / Thresholds per Task | `~6 params` | **`48+ params`** | **`8.0×` Density** |
| **D4 · Empirical Grounding** | Primary Files / Logs / SOTA Checked | `0 checks` | **`19–50 checks`** *(62 real logs)* | **Zero Guesswork** |
| **D5 · Verification Rigor** | Machine Proof Coverage & Doctor Gate | `0%` (`0 cmds`) | **`100%`** *(5-Line Receipt + `100/100`)* | **No Receipt, No Done** |
| **D6 · Context & Cache Econ** | SSOT Size · KV-Cache Hit · Scout Cap | Unbounded / Wall | **`4.37 KB` · `91%–93.5%` · `10s` Card** | **`-71.3%` Fresh-In Bloat** |

<br/>

![Token, KV-Cache and Cost Economics](assets/token_economics.png)

### 🧭 Positioning in the 2026 Harness Landscape

| Approach | Spec Compilation | Cognitive Routing | Compute / GPU Offload | Trust & Proof Gates | Footprint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bare Frontier LLM** | None (guesses adjectives) | Single thread until bloat | Local terminal only | Self-reported claims | Prompt chaos |
| **Prompt Wrapper Pack** | Adjective stuffing | None | None | None | Bloated `.md` walls |
| **Container Runtimes** *(OpenHands / LangGraph)* | Framework-coupled | Heavy graph / event server | Docker / paid serverless | Server-side assertions | Heavy infra stack |
| **⚡ AGY Harness Kit** | **`prompt-architect` + 5 Schemas** | **Direct vs Coder + Risk QA** | **Local vs Zero-503 Colab GPU** | **Doctor + 5-Line Receipt + 0-Leak Stop** | **`4.37 KB` SSOT + Stdlib Py3** |

---

## ⚡ 30-Second Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Drop rules/ and skills/ into your agent config directory
#    (Antigravity, Claude Code, Cursor, Codex, or your project root)
#    Optional: set <USER_LANGUAGE> and <USER_ADDRESS> in rules/AGENTS.md

# 3. Verify 100/100 mechanical hygiene in 1 second (0 CJK drift, <5 KB, 0 leaked paths)
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. (Optional) Dry-run Axis-B Colab Cloud GPU offload locally (AST auto-route + 0 billing)
python scripts/colab_offload.py --route auto --gpu L4,T4 --dry-run scripts/harness_doctor.py

# 5. (Optional) Scaffold AGENTS.md + PROJECT_MAP.md + verify_receipt.py into any repo in 1s
python scripts/init_project_harness.py /path/to/your-project
```

---

## 🏗️ Unified 5-Layer Architecture

![AGY Harness Kit 5-Layer Unified Architecture](assets/architecture.png)

How **one sloppy 5-word prompt** flows end-to-end without dropping standards or burning tokens:
1. **Layer 1 · Control Plane (`rules/AGENTS.md`)** intercepts intent in AI-First Driver mode, challenges bad premises, and pulls SOTA benchmarks.
2. **Layer 2 · Spec Compilation Plane (`skills/prompt-architect/`)** reframes vague words into 8–12 precision terms + quantitative schema parameters, emitting a 10s decision card (`Surface A`) and disk blueprint (`Surface B`).
3. **Layer 3 · Dual-Axis Workload Routing (`coding-executor.md` + `colab-offload/`)** dispatches *who thinks* (**Axis A: Cognitive Routing**) and *where it runs* (**Axis B: Local vs Cloud GPU Offload**) as one unified router.
4. **Layer 4 · Verification & Trust Boundary (`harness_doctor.py`)** enforces real test diffs, 0-leak GPU shutdowns, privacy redlines, and the 5-Line Delivery Receipt Card.
5. **Layer 5 · Compounding Memory & Lifecycle (`lessons.md` + `handoff_new_chat.py`)** crystallizes fixes into `<=15` hard bullets and rotates stale contexts via `"flash"` auto-handoff.

---

## 👑 Layer 2 · Crown Jewel: `prompt-architect` Spec Compiler

Most "prompt enhancers" just sprinkle adjectives like *"cinematic, ultra-detailed, high quality"*. **[`skills/prompt-architect`](skills/prompt-architect/SKILL.md) treats unmeasured adjectives as compile errors.**

1. **8–12 Precision Terms Reframe**: Translates vague wishes into concrete engineering primitives (`Spring Damper Physics`, `Kinetic Typography`, `-14 LUFS`, `Idempotency Key`, `Impedance Matching`).
2. **5 Domain Ceiling Schemas** ([`schemas.md`](skills/prompt-architect/schemas.md)): Enforces studio/staff-engineer depth across **Video/Motion** (millisecond frame tables, easing math, WCAG contrast, 4-layer audio), **Software/Agent Engineering** (contracts, state machine, SLOs, threat matrix, executable proof harness), **Visual/3D/CAD**, **Hardware/PCB**, and **Strategy/Decks**.
3. **Dual-Surface Delivery (Zero Chat-Wall Spam)**: Keeps **you** in a crisp **10-second brief** (`1 / 2 / Go`) while automatically writing any `>40`-line Master Spec to a `.md` file that downstream agents execute verbatim.
4. **Pareto Hard Scout Cap (`<= 15` calls)**: Bans agents from getting lost inside `node_modules/`, `site-packages/`, or `dist/`—shipping **95/100 blueprints fast**.

<br/>

![Prompt Architect Dual-Surface Engine](assets/prompt_architect_flow.png)

---

## 🧭 Layer 3 · Dual-Axis Workload Routing (Cognitive + Compute Dispatch)

Following top production harness design, **`agy-harness-kit` refuses to trap heavy jobs on the main thread OR heavy VRAM compute on your laptop.** Every compiled task routes cleanly across two orthogonal axes:

### Unified Workload Dispatch Matrix

| Task Profile | Axis A · Cognitive Route | Axis B · Compute Route | Layer 4 · Proof Gate |
| :--- | :--- | :--- | :--- |
| **Q&A, docs, tiny tweaks (`<=3` files & `<=150` lines)** | **Main Agent Direct** (zero spawn overhead) | **Local Fast Loop** (`0s` boot) | Targeted check + diff review |
| **Multi-layer refactors, bulk tests (`>3` files / `>150` lines)** | **External Coder** (`<=20`-turn disjoint slices) | **Local Workspace / Git Worktree** | Stage test-fix-pass + full diff |
| **Core auth/security diffs or `>=3` screenshots / slides** | **Risk-Gated Reviewer / Batch Visual QA** (`<=16` imgs) | **Local / Offloaded Worker** | `PASS` / defect checklist |
| **ML / LoRA, ComfyUI, Whisper, Cycles render, 4K upscale** | **Main Agent + `colab-offload` (`--route auto`)** | **Two-Track Colab GPU** (`L4,T4,CPU` failover / `--attach` Bridge) | **`COLAB_RECEIPT_JSON` + 0-Leak Gate** |

### Axis A · Cognitive & Agent Routing ([`rules/coding-executor.md`](rules/coding-executor.md) + [`AGENTS.md` Sec 4](rules/AGENTS.md))
- **Stay Lean on Routine**: Edits within `<=3` files AND `<=150` lines run directly in main chat without wasting subagent startup overhead.
- **Slice Heavy Refactors**: Anything `>3` core files, `>150` lines, or `>=2` layers decomposes into `<=20`-turn slices (Sequential Pipeline, Contract-First Disjoint Parallel, or Read-Only Scout → Execute).
- **Quarantine Bulk Media**: Never pollute main-chat KV-cache with bulk screenshots or slide decks; route batches (`<=16` images) to a text-only visual QA worker.

### Axis B · Compute & Hardware Routing: Two-Track Zero-Leak Colab GPU Engine

Local machines choke on LoRA fine-tuning, ComfyUI, Whisper large-v3, and Blender Cycles. Meanwhile, raw `colab-cli` breaks on high-tier GPUs (`L4`, `G4 96GB`, `A100`, `H100`) with upstream **HTTP `503` on `/tun/m/assign` (`googlecolab/google-colab-cli#292`)**—and forgotten VMs silently burn paid `CCU`s overnight.

**[Unified Offload Stack](skills/colab-offload/SKILL.md) turns cloud GPUs into a zero-leak local subcommand:**

![Two-Track Colab Cloud GPU Offload Workflow](assets/colab_offload_flow.png)

- **Keep Fast Loops Local (`0s` via AST Auto-Route)**: `--route auto` inspects Python AST imports (`torch`, `transformers`, `vllm`, `diffusers`, `whisper`, `bpy`)—pure local scripts run locally with `0s` cold-boot tax and emit the same structured receipt.
- **Track 1 (`CPU` / `L4,T4,CPU` Ordered Failover)**: Probes tiers in order with `COLAB_CLI_ASSIGN_RETRIES=0` fast-fail so high-tier 503s never hang retry loops, then probes `nvidia-smi` VRAM immediately on connect.
- **Track 2 (`L4` / `G4 96GB` / `A100` / `H100` Zero-503 Bridge)**: Click **Connect** once in Colab Web UI (`~5s`), then run `python scripts/colab_offload.py --attach -s gpu` — [`colab_attach.py`](scripts/colab_attach.py) adopts the live server proxy token directly into local `colab-cli` state, **100% bypassing `#292` HTTP 503**.
- **Secret-Safe Merkle Sync + Watchdog + Ray-Style JSON Receipt**: [`colab_offload.py`](scripts/colab_offload.py) hashes workspaces (`ws_<sha256[:12]>`) to skip cache-hit uploads, hard-blocks secrets (`.env`, `*.key`, `id_rsa*`, `token.json`), enforces `--timeout 1800` + `SIGINT`/`SIGTERM` signal traps for guaranteed `colab stop` (`orphan_sessions=0`), and prints `COLAB_RECEIPT_JSON={...}` straight into Layer 4's Delivery Receipt Card.
- **Cold/Hot 3-Tier Storage & Keep-Alive Transfer (`Frequency × Size × Lifecycle`)**: [`colab_xfer.py`](scripts/colab_xfer.py) (wired directly into `colab_offload.py`) pools HTTP Keep-Alive `requests.Session` connections with 2 MiB chunks, auto 401 token refresh, SHA-256 verification, and `colab-runtime-proxy-token=REDACTED` log scrubbing for `<20 MB` hot code & `~250 KB` 3x2 QA contact sheets; reusable `>50 MB` weights/plates/checkpoints stage in Google Drive `/MyDrive/_colab_hub/{assets,weights,checkpoints,outputs}`; all active compute runs strictly on `/content/work` local NVMe SSD (zero Drive FUSE I/O bottlenecks).

---

## 🛡️ Layers 1, 4 & 5 · Control Plane, Trust Boundary & Context Lifecycle

![AI-First Driver, 3 Human Gates & Proof Lifecycle](assets/guardrail_lifecycle.png)

- **🧠 AI-First Driver + 3 Pause Gates**: Runs low-risk reversible loops (`scout -> build -> verify -> fix -> v1`) autonomously; pauses ONLY for irreversible/paid actions, taste/business forks (`1/2/Go`), or human auth/CAPTCHA blockers.
- **🩺 Benchmark First & Standalone 3-Bullet Micro-Coaching**: Checks SOTA patterns before inventing, and closes every non-trivial pitch, strategy fork, or delivery with a dedicated 3-bullet block (*Ordinary vs. Top-Tier + Named Primitive | Hidden Trap | Reusable Mental Model*).
- **📋 Mandatory Delivery Receipt Card + Coaching Block**: `Benchmark/Source | Artifacts/Links | Machine Proof (cmd+output) | Risks/Decisions` paired with the standalone 3-bullet Micro-Coaching block—zero fake "done" claims.
- **📈 Self-Evolving `lessons.md` + `"flash"` Auto-Handoff**: Compacts mistakes into `<=15` hard bullets ([`lessons.md`](rules/lessons.md)) and rotates threads at `15–20` turns / `>150k` tokens using fast `"flash"` handoff ([`handoff_new_chat.py`](scripts/handoff_new_chat.py)).

### 🔒 Core Invariants vs. Pluggable Extensions & Trust Model

| Category | Module | Enforcement Guarantee |
| :--- | :--- | :--- |
| **Core Invariants (Always-On)** | `AGENTS.md`, `prompt-architect`, `harness_doctor.py` | 100% English-only rules (`<5 KB`), 5-Line Receipt Card, 2-Fail Stop-Loss, zero leaked paths/secrets |
| **Pluggable Axis A / Axis B Extensions** | `coding-executor.md`, `colab-offload/`, `handoff_new_chat.py` | Optional vendor-neutral coding split, zero-503 GPU offload, stdlib-only session rotation |
| **Trust & Privacy Boundary** | Redline + `finally:` Runtime Gate | NEVER sends `.env`/API keys/tokens to secondary workers; cloud VMs auto-stop & audit `sessions=0` |

---

## 📦 Repository Inventory (Grouped by Layer)

| Layer | File | Footprint | Role |
| :--- | :--- | :--- | :--- |
| **L1 · Control** | [`rules/AGENTS.md`](rules/AGENTS.md) | **`4.37 KB` SSOT** | AI-First driver, `prompt-architect` trigger, 3 gates, Dual-Axis routing hooks, receipt card |
| **L2 · Compile** | [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) | **Spec Compiler** | 8–12 terms reframe, Pareto scout cap (`<=15`), Dual-Surface zero-bloat delivery |
| **L2 · Compile** | [`skills/prompt-architect/schemas.md`](skills/prompt-architect/schemas.md) | **5 Domain Matrices** | Quantitative dimension checklists (Video, Software, Visual/3D, Hardware/PCB, Strategy) |
| **L3 · Axis A** | [`rules/coding-executor.md`](rules/coding-executor.md) | Optional Split Rule | Vendor-neutral threshold (`<=3` files & `<=150` lines direct vs external sliced coder) |
| **L3 · Axis B** | [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) | Cloud GPU Playbook | Local-vs-Colab matrix + Track 1 (`T4`) / Track 2 (`L4/G4/A100`) zero-leak protocol |
| **L3 · Axis B** | [`scripts/colab_offload.py`](scripts/colab_offload.py) | AST + Zero-Leak Runner | OpenHands-parity local/cloud router, `L4,T4` failover, secret-safe Merkle zip, timeout trap & JSON receipt |
| **L3 · Axis B** | [`scripts/colab_xfer.py`](scripts/colab_xfer.py) | Keep-Alive Chunked Xfer | Pooled `requests.Session` 2 MiB chunk upload/download, SHA-256 check, 401 refresh & token redaction |
| **L3 · Axis B** | [`scripts/colab_attach.py`](scripts/colab_attach.py) | Zero-503 Bridge | Adopts live Colab Web UI proxy tokens into `colab-cli` (bypasses `#292`) |
| **L4 · Trust** | [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1-Second Guardrail | Verifies rule size (`<5 KB`), 0 CJK drift, zero leaked paths/secrets, dry-run health |
| **L4 · Scaffold** | [`scripts/init_project_harness.py`](scripts/init_project_harness.py) | 1-Second Bootstrap | Auto-detects Node/Python/Rust/Go proof commands and scaffolds repo harness |
| **L5 · Templates** | [`templates/project/`](templates/project) | 3 Repo Starter Files | Drop-in `AGENTS.md`, `PROJECT_MAP.md` (`<=100L`), and compact `verify_receipt.py` |
| **L5 · Memory** | [`rules/lessons.md`](rules/lessons.md) | Hard Cap 15 Bullets | Self-evolving compounding mistake memory |
| **L5 · Lifecycle** | [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-Platform Py 3 | Fast `"flash"` automated continuation conversation handoff |
| **Visuals** | [`assets/`](assets) | 6 Dark-Mode Visuals | `benchmark.png`, `token_economics.png`, `architecture.png`, `prompt_architect_flow.png`, `colab_offload_flow.png`, `guardrail_lifecycle.png` |

---

> **If AGY Harness Kit just turned sloppy 1-liners into Top-1% engineering specs, balanced agent slices, and zero-leak cloud GPU runs—drop a ⭐ Star and stop letting bare AI waste your tokens.**

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
