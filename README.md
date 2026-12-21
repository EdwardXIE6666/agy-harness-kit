<div align="center">

# ⚡ AGY Harness Kit

### **Bare AI Plays Like a Nervous Intern. Strap This Exoskeleton On, and It Runs the Whole Engineering Org.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v2.3%20Live%20Guardrails-cyan.svg)](scripts/harness_doctor.py)
[![SSOT Rules](https://img.shields.io/badge/Rules-%3C4.8%20KB%20SSOT-indigo.svg)](rules/AGENTS.md)
[![Closed-Loop Doctor](https://img.shields.io/badge/Doctor-9--Check%20100%2F100-emerald.svg)](scripts/harness_doctor.py)
[![Live Hook Suite](https://img.shields.io/badge/Live%20Hooks-18%2F18%20PASS-violet.svg)](scripts/test_hook.mjs)
[![Held-Out Routing](https://img.shields.io/badge/Held--Out%20pass%401-100.0%25-emerald.svg)](assets/v23_quantitative_lift.png)
[![Colab Red-Team](https://img.shields.io/badge/Colab%20Red--Team-7%2F7%200--CCU-amber.svg)](scripts/verify_colab_rules.py)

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
| **D5 · Verification Rigor** | Machine Proof Coverage & Doctor Gate | `0%` (`0 cmds`) | **`100%`** *(4-Line Receipt + 3-Bullet Coaching + `100/100`)* | **No Receipt, No Done** |
| **D6 · Context & Cache Econ** | SSOT Size · KV-Cache Hit · Scout Cap | Unbounded / Wall | **`<4.5 KB` · `91%–93.5%` · `10s` Card** | **`-71.3%` Fresh-In Bloat** |

<br/>

![Token, KV-Cache and Cost Economics](assets/token_economics.png)

### 📈 v2.2 → v2.3 Empirical Quantitative Lift & 7-Day Telemetry Forensics

Verified across cross-day held-out routing (`22` unseen cases × `3` trials, anti-contamination `4-gram Jaccard = 0.072 < 0.25`), real autonomous E2E coding/security tasks, and **7-day production transcript forensics (`45` sessions / `5,193` tool turns / `6,155` warm cache turns)**:

![AGY Harness Kit v2.2 to v2.3 Empirical Quantitative Lift](assets/v23_quantitative_lift.png)

| Production Metric | `v2.2` Baseline | ⚡ **`v2.3` Hardened** | Quantitative Lift / Mechanical Fix |
| :--- | :---: | :---: | :--- |
| **Held-Out Routing `pass@1`** (`22 × 3`, `0%` leak) | `88.3%` | **`100.0%`** | **`+11.7 pp`** (`+4.5 pp` vs fair ctrl `95.5%`, **`-0.19s`** router latency) |
| **3-Trial Stability `pass^3` & `F1`** | `85.0%` · `0.978` | **`100.0%` · `1.000`** | **`+15.0 pp`** stability · **`0.0%`** negative false positives |
| **Autonomous Agentic E2E** | Manual checks | **`100.0%` (`3/3 + 2/2`)** | Autonomous unseen bugfix / fence / verify gates (`5.0` avg turns) |
| **Usable Context Runway** | `150K / 16t` (`"flash"`) | **`410K / 512K (80%)`** | **`+173%`** runway · `90%` urgent / `<60%` reset · **no silent `"flash"` downgrade** |
| **Warm KV-Cache Hit & Cold Breaks** (`n=6,155`) | `88.3%` · `6.6%` cold | **`93.8%` · `2.4%` cold** | **`-63.6%`** cold breaks (`235` `model_switch` resets eliminated in single-model steady state) |
| **Live Hook Guardrail Suite** | `0` runtime hooks | **`18/18 PASS`** (`0` `*`) | `PreToolUse(manage_task)` blocks **`60.7%`** poll spin; mid-turn `inv>=2` catches serial chains |
| **Prompt Surface Discipline** | `52` skills (`95/100`) | **`40` skills (`100/100`)** | **`-23.1%`** prompt bloat · **`9-Check 100/100`** Closed-Loop Doctor v2.3 |

### 🧭 Positioning in the 2026 Harness Landscape

| Approach | Spec Compilation | Cognitive Routing | Compute / GPU Offload | Trust & Proof Gates | Footprint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bare Frontier LLM** | None (guesses adjectives) | Single thread until bloat | Local terminal only | Self-reported claims | Prompt chaos |
| **Prompt Wrapper Pack** | Adjective stuffing | None | None | None | Bloated `.md` walls |
| **Container Runtimes** *(OpenHands / LangGraph)* | Framework-coupled | Heavy graph / event server | Docker / paid serverless | Server-side assertions | Heavy infra stack |
| **⚡ AGY Harness Kit** | **`prompt-architect` + 5 Schemas** | **Direct vs Coder + Telemetry** | **Local vs `L4->A100` + T4-BF16 Block** | **100/100 Doctor + 7-Attack Red-Team** | **`<4.5 KB` SSOT + Stdlib Py3** |

---

## ⚡ 30-Second Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Drop rules/ and skills/ into your agent config directory
#    (Antigravity, Claude Code, Cursor, Codex, or your project root)
#    Optional: set <USER_LANGUAGE> and <USER_ADDRESS> in rules/AGENTS.md

# 3. Verify 100/100 Closed-Loop Doctor v2.3 hygiene (9 checks: CJK, budgets, skills, full sanitization, sync, no-flash handoff, 7-attack Colab, strict prod telemetry, 18/18 live hooks)
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. Run the 18-test real-time lifecycle hook suite (80%/90% context gate + mid-turn efficiency + PreToolUse poll block)
node scripts/test_hook.mjs

# 5. Run the 7-attack 0-CCU Colab guardrail red-team suite offline
python scripts/verify_colab_rules.py

# 6. (Optional) Dry-run Axis-B Colab Cloud GPU offload locally (AST auto-route + L4,A100 + 0 billing)
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# 7. (Optional) Audit strict prod telemetry self-test or scaffold into any repo in 1s (with optional safe --git)
python scripts/telemetry_audit.py --self-test
python scripts/init_project_harness.py --git /path/to/your-project
```

---

## 🏗️ Unified 5-Layer Architecture

![AGY Harness Kit 5-Layer Unified Architecture](assets/architecture.png)

How **one sloppy 5-word prompt** flows end-to-end without dropping standards or burning tokens:
1. **Layer 1 · Control Plane (`rules/AGENTS.md`)** intercepts intent in AI-First Driver mode, challenges bad premises, and pulls SOTA benchmarks.
2. **Layer 2 · Spec Compilation Plane (`skills/prompt-architect/`)** reframes vague words into 8–12 precision terms + quantitative schema parameters, emitting a 10s decision card (`Surface A`) and disk blueprint (`Surface B`).
3. **Layer 3 · Dual-Axis Workload Routing (`coding-executor.md` + `colab-offload/`)** dispatches *who thinks* (**Axis A: Cognitive Routing**) and *where it runs* (**Axis B: Local vs Cloud GPU Offload**) as one unified router.
4. **Layer 4 · Verification & Trust Boundary (`harness_doctor.py`)** enforces real test diffs, 0-leak GPU shutdowns, 7-attack 0-CCU red-team checks, privacy redlines, and the 4-Line Delivery Receipt Card + 3-Bullet Coaching block.
5. **Layer 5 · Compounding Memory & Lifecycle (`lessons.md` + `handoff_new_chat.py` + `harness_guard_hook.mjs`)** crystallizes fixes into `<=15` hard bullets, promotes machine-checkable rules into `harness_doctor.py` + live hooks, and rotates sessions cleanly at `>=80%` (`~410K/512K`) with zero silent model downgrades.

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
| **ML / LoRA, ComfyUI, Whisper, Cycles render, 4K upscale** | **Main Agent + `colab-offload` (`--route auto`)** | **Colab GPU (`L4->A100` / `--attach` + T4-BF16 Block)** | **`COLAB_RECEIPT_JSON` + 7/7 Red-Team** |

### Axis A · Cognitive & Agent Routing ([`rules/coding-executor.md`](rules/coding-executor.md) + [`AGENTS.md` Sec 4](rules/AGENTS.md))
- **Stay Lean on Routine**: Edits within `<=3` files AND `<=150` lines run directly in main chat without wasting subagent startup overhead.
- **Slice Heavy Refactors**: Anything `>3` core files, `>150` lines, or `>=2` layers decomposes into `<=20`-turn slices (Sequential Pipeline, Contract-First Disjoint Parallel, or Read-Only Scout → Execute).
- **Quarantine Bulk Media**: Never pollute main-chat KV-cache with bulk screenshots or slide decks; route batches (`<=16` images) to a text-only visual QA worker.

### Axis B · Compute & Hardware Routing: Two-Track Zero-Leak Colab GPU Engine

Local machines choke on LoRA fine-tuning, ComfyUI, Whisper large-v3, and Blender Cycles. Meanwhile, raw `colab-cli` breaks on high-tier GPUs (`L4`, `G4 96GB`, `A100`, `H100`) with upstream **HTTP `503` on `/tun/m/assign` (`googlecolab/google-colab-cli#292`)**—and forgotten VMs silently burn paid `CCU`s overnight.

**[Unified Offload Stack](skills/colab-offload/SKILL.md) turns cloud GPUs into a zero-leak local subcommand:**

![Two-Track Colab Cloud GPU Offload Workflow](assets/colab_offload_flow.png)

- **Keep Fast Loops Local (`0s` via AST Auto-Route)**: `--route auto` inspects Python AST imports (`torch`, `transformers`, `vllm`, `diffusers`, `whisper`, `bpy`)—pure local scripts run locally with `0s` cold-boot tax and emit the same structured receipt.
- **Track 1 (`L4 -> A100` Ordered Failover + BF16-on-T4 Hard Block)**: Defaults to `--gpu L4,A100` (`L4 <=22GB -> A100 >22GB`) with `COLAB_CLI_ASSIGN_RETRIES=0` fast-fail and hard-blocks BF16/modern models on `T4` (`25x` slower trap) both pre-connect and post-probe unless `--allow-t4-bf16` is explicitly passed.
- **Track 2 (`L4` / `A100` Zero-503 Web Bridge + SSH Guard)**: Click **Connect** once in Colab Web UI (`~5s`), run `python scripts/colab_offload.py --attach -s gpu` ([`colab_attach.py`](scripts/colab_attach.py) adopts the live proxy token, bypassing `#292` HTTP 503), and navigate the tab to `about:blank`. [`colab_ssh_guard.py`](scripts/colab_ssh_guard.py) blocks unattached `colab ssh` from spawning stray CPU VMs, while [`colab_monitor.py`](scripts/colab_monitor.py) handles live VRAM/PID telemetry.
- **Secret-Safe Merkle Sync + Watchdog + Ray-Style JSON Receipt**: [`colab_offload.py`](scripts/colab_offload.py) hashes workspaces (`ws_<sha256[:12]>`) to skip cache-hit uploads, hard-blocks secrets (`.env`, `*.key`, `id_rsa*`, `token.json`), enforces `--timeout 1800` + `SIGINT`/`SIGTERM` signal traps for guaranteed `colab stop` (`orphan_sessions=0`), and prints `COLAB_RECEIPT_JSON={...}` straight into Layer 4's Delivery Receipt Card.
- **Cold/Hot 3-Tier Storage & Keep-Alive Transfer (`Frequency × Size × Lifecycle`)**: [`colab_xfer.py`](scripts/colab_xfer.py) (wired directly into `colab_offload.py`) pools HTTP Keep-Alive `requests.Session` connections with 2 MiB chunks, auto 401 token refresh, SHA-256 verification, and `colab-runtime-proxy-token=REDACTED` log scrubbing for `<20 MB` hot code & `~250 KB` 3x2 QA contact sheets; reusable `>50 MB` weights/plates/checkpoints stage in Google Drive `/MyDrive/_colab_hub/{assets,weights,checkpoints,outputs}`; all active compute runs strictly on `/content/work` local NVMe SSD (zero Drive FUSE I/O bottlenecks).

---

## 🔁 Closed-Loop Doctor v2.3, Live Lifecycle Hooks & Strict Prod Telemetry

![Closed-Loop Doctor & Live Hook Expansion v2.3](assets/closed_loop_doctor.png)

Instead of letting prompt rules bloat as you hit edge cases, **v2.3 graduates both static invariants and live token-waste patterns into zero-overhead executable probes & circuit breakers**:
1. **9-Check 100-Point Doctor v2.3 (`scripts/harness_doctor.py`)**: Enforces 0-CJK across rules/skills/hooks, `AGENTS.md` / `lessons.md` budgets, skill hygiene, full `.md/.py/.mjs/.json` path & secret sanitization, cross-doc sync, no-silent-flash handoff dry-run, 7-attack Colab red-team, strict `source=="prod"` telemetry, and `18/18` live hook guardrails.
2. **Real-Time Lifecycle Hooks (`hooks/hooks.json` + `scripts/harness_guard_hook.mjs`)**: Zero wildcard (`*`) hot-path overhead. Runs `SessionStart` workspace checks, `PreInvocation` `80%/90%` context gating + mid-turn (`invocationNum >= 2`) per-bucket efficiency nudges (serial `run_command` / `read_file` / solo meta), and a narrow `PreToolUse("manage_task")` hard-deny circuit breaker blocking repeated status polling in the same turn.
3. **Strict Prod Telemetry Ledger (`scripts/telemetry_audit.py`)**: Filters strictly to `source == "prod"` runs (excluding `eval`/`dry_run` noise), verifying `>=75%` pass rate, `>=25%` fast-tier offload, `<=25%` abnormal exits (including `verify_failed`, `fence_violation`, `assertion_guard_failed`), and `eq/ok` billable token yield.

---

## 🛡️ Layers 1, 4 & 5 · Control Plane, Trust Boundary & Context Lifecycle

![AI-First Driver, 3 Human Gates & Proof Lifecycle](assets/guardrail_lifecycle.png)

- **🧠 AI-First Driver + 3 Pause Gates**: Runs low-risk reversible loops (`scout -> build -> verify -> fix -> v1`) autonomously; pauses ONLY for irreversible/paid actions, taste/business forks (`1/2/Go`), or human auth/CAPTCHA blockers.
- **🩺 Benchmark First & Standalone 3-Bullet Micro-Coaching**: Checks SOTA patterns before inventing, and closes every non-trivial pitch, strategy fork, or delivery with a dedicated 3-bullet block (*Ordinary vs. Top-Tier + Named Primitive | Hidden Trap | Reusable Mental Model*).
- **📋 Mandatory 4-Line Receipt Card + Coaching Block**: `Benchmark/Source | Artifacts/Links | Machine Proof (cmd+output) | Risks/Decisions` paired with the standalone 3-bullet Micro-Coaching block—zero fake "done" claims.
- **📈 Self-Evolving `lessons.md` + 80% Auto-Handoff**: Compacts mistakes into `<=15` hard bullets ([`lessons.md`](rules/lessons.md)), graduates machine-checkable items into Doctor probes & live hooks, and rotates threads cleanly at `>=80%` (`~410K/512K`) via [`handoff_new_chat.py`](scripts/handoff_new_chat.py) with zero silent `"flash"` downgrade.

### 🔒 Core Invariants vs. Pluggable Extensions & Trust Model

| Category | Module | Enforcement Guarantee |
| :--- | :--- | :--- |
| **Core Invariants (Always-On)** | `AGENTS.md`, `prompt-architect`, `harness_doctor.py` | 100% English-only rules (`<5 KB`), 4-Line Receipt + 3-Bullet Coaching, 2-Fail Stop-Loss, zero leaked paths/secrets |
| **Pluggable Axis A / Axis B Extensions** | `coding-executor.md`, `colab-offload/`, `telemetry_audit.py`, `handoff_new_chat.py` | Vendor-neutral coding split + telemetry audit, zero-503 `L4->A100` GPU offload, stdlib session rotation |
| **Trust & Privacy Boundary** | Redline + `verify_colab_rules.py` | NEVER sends `.env`/API keys/tokens to secondary workers; 7/7 0-CCU attacks blocked; cloud VMs auto-stop (`sessions=0`) |

---

## 📦 Repository Inventory (Grouped by Layer)

| Layer | File | Footprint | Role |
| :--- | :--- | :--- | :--- |
| **L1 · Control** | [`rules/AGENTS.md`](rules/AGENTS.md) | **`<4.5 KB` SSOT** | AI-First driver, `prompt-architect` trigger, 3 gates, Dual-Axis routing hooks, 4-line receipt card |
| **L2 · Compile** | [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) | **Spec Compiler** | 8–12 terms reframe, Pareto scout cap (`<=12` plan / `<=15` hard), Dual-Surface zero-bloat delivery |
| **L2 · Compile** | [`skills/prompt-architect/schemas.md`](skills/prompt-architect/schemas.md) | **5 Domain Matrices** | Quantitative dimension checklists (Video, Software, Visual/3D, Hardware/PCB, Strategy) |
| **L3 · Axis A** | [`rules/coding-executor.md`](rules/coding-executor.md) | Split & Telemetry Rule | Direct (`<=3F & <=150L`) vs sliced coder + deterministic fences & rolling telemetry ledger |
| **L3 · Axis A** | [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) | Rolling Auditor | Audits last-20-run JSONL (`>=25%` fast-tier offload, `<=25%` abnormal exits) + `--self-test` |
| **L3 · Axis B** | [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) | Cloud GPU Playbook | `L4->A100` policy, T4-BF16 hard block, Web Bridge (`about:blank`) & 0-leak protocol |
| **L3 · Axis B** | [`scripts/colab_offload.py`](scripts/colab_offload.py) | AST + Zero-Leak Runner | Local/cloud AST router, `L4,A100` failover, T4-BF16 block, secret-safe Merkle sync & JSON receipt |
| **L3 · Axis B** | [`scripts/colab_xfer.py`](scripts/colab_xfer.py) | Keep-Alive Chunked Xfer | Pooled `requests.Session` 2 MiB chunk upload/download, SHA-256 check, 401 refresh & token redaction |
| **L3 · Axis B** | [`scripts/colab_attach.py`](scripts/colab_attach.py) | Zero-503 Bridge | Adopts live Colab Web UI proxy tokens into `colab-cli` (bypasses `#292`) |
| **L3 · Axis B** | [`scripts/colab_ssh_guard.py`](scripts/colab_ssh_guard.py) | Fail-Closed SSH Guard | Blocks unattached/CPU SSH sessions from silently spawning stray Colab VMs |
| **L3 · Axis B** | [`scripts/colab_monitor.py`](scripts/colab_monitor.py) | Live GPU Monitor | Non-blocking remote PID liveness, VRAM, and log telemetry inspector |
| **L3 · Axis B** | [`scripts/test_colab_fast_path.py`](scripts/test_colab_fast_path.py) | 8-Test Transport Suite | Verifies chunked transfer, stalled-stream recovery, PID liveness & timeout retries |
| **L4 · Trust** | [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | **100/100 Doctor v2.3** | 9-check verifier: CJK, budgets, skills, full sanitization, sync, no-flash handoff, 7-attack Colab, strict telemetry, 18/18 hooks |
| **L4 · Live Hooks** | [`hooks/hooks.json`](hooks/hooks.json) + [`harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) | **Real-Time Guardrails** | `SessionStart`, `80%/90%` context gate, mid-turn `inv>=2` batch/spin nudge & narrow `PreToolUse(manage_task)` poll hard-block |
| **L4 · Hook Tests** | [`scripts/test_hook.mjs`](scripts/test_hook.mjs) | **18/18 Unit Suite** | Hermetic tests for context gates, `<60%` reset, mid-turn nudges, per-bucket debounce & `PreToolUse` poll blocking |
| **L4 · Red-Team** | [`scripts/verify_colab_rules.py`](scripts/verify_colab_rules.py) | **7-Attack 0-CCU Suite** | Verifies SSH guard, `L4,A100`, T4-BF16 pre/post-probe blocks, `.env` guard & Doctor consistency |
| **L4 · Scaffold** | [`scripts/init_project_harness.py`](scripts/init_project_harness.py) | 1-Second Bootstrap | Auto-detects Node/Python/Rust/Go proof commands, scaffolds repo harness + optional safe `--git` init |
| **L5 · Templates** | [`templates/project/`](templates/project) | 3 Repo Starter Files | Drop-in `AGENTS.md`, `PROJECT_MAP.md` (`<=100L`), and compact `verify_receipt.py` |
| **L5 · Memory** | [`rules/lessons.md`](rules/lessons.md) | 10/15 Hard Cap | Self-evolving compounding mistake memory + Doctor/hook graduation rule |
| **L5 · Lifecycle** | [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-Platform Py 3 | 80% ceiling automated continuation handoff (inherits active model; no silent `"flash"` downgrade) |
| **Visuals** | [`assets/`](assets) | **8 Dark-Mode Visuals** | `v23_quantitative_lift.png`, `benchmark.png`, `token_economics.png`, `architecture.png`, `prompt_architect_flow.png`, `colab_offload_flow.png`, `guardrail_lifecycle.png`, `closed_loop_doctor.png` |

---

> **If AGY Harness Kit just turned sloppy 1-liners into Top-1% engineering specs, balanced agent slices, and zero-leak cloud GPU runs—drop a ⭐ Star and stop letting bare AI waste your tokens.**

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
