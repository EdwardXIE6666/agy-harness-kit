<div align="center">

# ⚡ AGY Harness Kit

### **Bare AI Plays Like a Nervous Intern. Add 5 Progressive Guardrails, and It Runs Like a Staff Engineering Team.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Footprint](https://img.shields.io/badge/Core%20Rules-%3C4.5%20KB-6366f1.svg)](rules/AGENTS.md)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-0ea5e9.svg)](scripts/harness_doctor.py)
[![SWE Pass@1](https://img.shields.io/badge/SWE%20Pass%401-3.05x%20Lift-10b981.svg)](assets/hero_scorecard.png)
[![KV-Cache Hit](https://img.shields.io/badge/KV--Cache%20Hit-93.8%25-10b981.svg)](assets/upgrade_04_cache_hooks_scorecard.png)
[![Input Bloat](https://img.shields.io/badge/Fresh%20Input--71.3%25-8b5cf6.svg)](assets/upgrade_04_cache_hooks_scorecard.png)

**English** | **[简体中文](README.zh-CN.md)**

<br/>

![Bare AI vs AGY Harness Kit Objective Benchmark](assets/hero_scorecard.png)

</div>

---

> **Prompt Engineering is dead. Welcome to Harness Engineering (`Agent = Model + Harness`).**
> **AGY Harness Kit** is a zero-dependency, host-agnostic `<4.5 KB` guardrail kit (`rules/` + `skills/` + `hooks/` + `scripts/`) that works with Claude Code, Cursor, Codex, Antigravity, or any LLM coding agent. Instead of begging models to *"think step by step"*, it upgrades your agent through **5 progressive engineering layers** backed by objective, measurable outcomes.

### 🗺️ 5 Progressive Upgrades at a Glance

| Step | Upgrade | Everyday Agent Pain | Objective Outcome |
| :---: | :--- | :--- | :--- |
| **01** | [**Spec Compiler**](#upgrade-1--turn-vague-prompts-into-measurable-specs) | Short prompts → vague guesses & chat walls | **`8×`** more testable constraints (`~6 → 48+` params) |
| **02** | [**Smart Task Routing**](#upgrade-2--route-small-edits-vs-heavy-refactors) | Tiny edits over-engineered; big refactors blow up context | **`100%`** blind routing accuracy (`-0.19s` faster) |
| **03** | [**Cloud GPU Offload**](#upgrade-3--zero-leak-cloud-gpu-offload) | Local laptop stalls + forgotten cloud GPUs burning credits | **`0s`** CPU local startup · **`0`** idle VMs left running |
| **04** | [**Token & Cache Economics**](#upgrade-4--cut-token-bloat--protect-kv-cache) | Uncached prompt walls, cache resets & polling loops | **`-71.3%`** fresh input bloat · **`93.8%`** cache hit · **`-60.7%`** polling waste |
| **05** | [**Anti-Bloat Proof Loop**](#upgrade-5--graduate-lessons-into-automated-checks) | Prompt rules grow forever; agents claim "done" untested | **`<4.5 KB`** fixed core · **`-23%`** smaller prompt surface · real test proof |

---

## Upgrade 1 · Turn Vague Prompts into Measurable Specs

**The Pain:** Give a bare AI a casual request (*"Make the auth module clean and fast"*) and it guesses ~6 vague parameters, skips edge cases, and dumps a wall of generic advice.

**How It Works:** [`skills/prompt-architect`](skills/prompt-architect/SKILL.md) treats unmeasured adjectives (*"clean, fast, sleek"*) as **compile errors**. Before writing code, it compiles your intent into concrete engineering constraints and separates human decisions from agent specs.

![Upgrade 01 Spec Compiler](assets/upgrade_01_spec_compiler.png)

#### Concrete Example: 1-Line Input → Actual Compiled Outputs

- **Your 1-line prompt**: `"Make the login API faster and more reliable"`
- **Bare AI**: Replies with generic tips (*"add caching, handle errors, optimize SQL"*)—no measurable targets, nothing testable.
- **After `prompt-architect` compiles it, you get two actual artifacts:**

**1. In Chat (10-Second Human Brief):**
```text
Premise check: "faster & reliable" has no target latency or failure contract.
- Option 1 (Recommended): Redis session cache + idempotent retry (2 files, ~60 lines)
- Option 2: Stateless JWT + token-bucket rate limiter (5 files, migration needed)
Full spec saved to: specs/login_api_spec.md — reply "1" or "2" to execute.
```

**2. On Disk (`specs/login_api_spec.md` — passed verbatim to the coding agent):**
```markdown
# Spec: Login API Hardening
- Scope: `src/auth/login.ts`, `src/auth/session_cache.ts` (forbidden: DB schema)
- Contract: POST /api/login -> 200 {token, expires_in} | 401 INVALID_CRED | 429 RATE_LIMITED
- SLO: P95 < 80ms @ 200 QPS; Redis timeout <= 150ms with fail-closed 503
- Idempotency: Require `X-Request-Id` deduplication window (60s)
- Proof Gate: `npm test -- auth.login.spec.ts` (0 fails) + `k6 run load/login.js` (P95 < 80ms)
```

*Why this works:* You make a decision in 10 seconds without reading a wall of text, while the coding agent executes against exact files, error codes, latency budgets, and test commands instead of guessing.

- **Testable Constraints Over Adjectives**: Converts fuzzy wishes into measurable parameters (`~6 → 48+` concrete specs per task).
- **5 Built-In Domain Checklists** ([`schemas.md`](skills/prompt-architect/schemas.md)): Covers **Software/Agents**, **Video/Motion**, **Visual/3D/CAD**, **Hardware/PCB**, and **Strategy/Decks**.
- **Two Clean Surfaces + Bounded Exploration**: Gives **you** a 10-second `Option 1 / 2 / Go` decision brief (no chat walls), writes full specs to `.md` for downstream agents, and caps initial repo exploration at `<=15` reads so agents don't get lost in `node_modules/` or `dist/`.

---

## Upgrade 2 · Route Small Edits vs. Heavy Refactors

**The Pain:** Bare agents either waste time spinning up heavy subagents for a 2-line fix, or try to brute-force a multi-module refactor inside one bloated chat until they lose track of constraints.

**How It Works:** [`rules/coding-executor.md`](rules/coding-executor.md) + [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) enforce clear size thresholds so every task hits the right execution lane—verified on an unseen held-out benchmark (`88.3% → 100%` accuracy, `85.0% → 100%` 3-run stability, and `-0.19s` lower routing latency).

![Upgrade 02 Smart Task Routing](assets/upgrade_02_routing_scorecard.png)

| Task Size | Automatic Route | Verification Gate |
| :--- | :--- | :--- |
| **Small edit (`<=3` files & `<=150` lines)** | **Direct in main session** (`0s` startup overhead) | Targeted check + diff review |
| **Heavy refactor (`>3` files or `>150` lines)** | **Isolated coder slices (`<=20` turns/slice)** with file write fences | Per-slice `test → fix → pass` + full diff |
| **Bulk images (`>=3` screenshots / slides)** | **Separate visual QA worker (`<=16` images/batch)** | Text-only defect list (keeps main cache clean) |

---

## Upgrade 3 · Zero-Leak Cloud GPU Offload

**The Pain:** Running PyTorch, Whisper, ComfyUI, or Blender Cycles locally freezes laptops—and running them on cloud notebooks often leaves idle GPUs burning credits overnight or accidentally uploads `.env` secrets.

**How It Works:** [`skills/colab-offload`](skills/colab-offload/SKILL.md) wraps cloud GPUs into a fail-closed local command with automatic import detection, secret blocking, and guaranteed shutdown.

![Upgrade 03 Zero-Leak Cloud GPU Offload](assets/upgrade_03_colab_offload.png)

- **Zero Overhead for CPU Scripts**: `--route auto` inspects Python AST imports (`torch`, `transformers`, `diffusers`, `whisper`, `bpy`). Scripts without GPU dependencies run locally with `0s` cold boot.
- **Fast Cloud GPU + Secret Protection**: Routes heavy workloads to `L4 / A100` GPUs with automatic code sync, skips slow fallback traps, and strictly blocks `.env` / private keys from ever uploading.
- **Guaranteed Auto-Shutdown**: Timeout watchdogs and `SIGINT`/`SIGTERM` signal traps guarantee `colab stop` on exit—leaving **`0` idle VMs** running overnight.

---

## Upgrade 4 · Cut Token Bloat & Protect KV-Cache

**The Pain:** Long agent sessions quietly multiply API bills in three ways: stuffing uncached text into every turn, invalidating prompt KV-cache by switching models mid-session, and burning turns on repetitive status polling or one-by-one shell commands.

**How It Works:** Compact `<4.5 KB` rules, zero-wildcard runtime hooks ([`hooks/hooks.json`](hooks/hooks.json) + [`scripts/harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs)), and clean session handoff ([`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py)) cut token waste live with **`0 ms`** latency tax on normal tool calls.

![Upgrade 04 Token and KV-Cache Economics](assets/upgrade_04_cache_hooks_scorecard.png)

- **-71.3% Fresh Input Token Bloat**: Keeping core rules under `<4.5 KB` and offloading long specs to disk `.md` files cuts uncached input tokens dramatically.
- **-63.6% KV-Cache Cold Resets (`6.6% → 2.4%`)**: Staying on one model per steady-state session keeps warm KV-cache hit rate at **`93.8%`** (where cached tokens cost `5×–10×` less than fresh input).
- **-60.7% Wasted Polling Turns (`0 ms` Hot-Path Tax)**: Narrow runtime hooks (zero `*` wildcards) block repetitive status polling in-flight and nudge batching on serial tool chains without slowing down normal tools.

---

## Upgrade 5 · Graduate Lessons into Automated Checks

**The Pain:** Most agent setups rot over time: every bug fix adds another paragraph to `AGENTS.md` until the system prompt bloats, instructions contradict each other, and agents report *"All done!"* without running tests.

**How It Works:** [`scripts/harness_doctor.py`](scripts/harness_doctor.py) + [`rules/lessons.md`](rules/lessons.md) keep the control plane permanently lean by capping written lessons (`<=15` bullets) and graduating repeatable checks into deterministic scripts.

![Upgrade 05 Graduate Lessons into Code](assets/upgrade_05_closed_loop_doctor.png)

- **Permanent `<4.5 KB` Core Footprint (`-23%` Less Prompt Bloat)**: Instead of growing prose walls, recurring fixes become fast CLI checks (verifying rule budgets, secret/path sanitization, cross-doc sync, and runtime hooks).
- **Real Test Output Required**: Non-trivial deliveries must include actual command outputs and diffs—never self-reported "done" claims.
- **Autonomous Until Real Decisions**: Runs reversible `explore → build → test → fix` loops automatically, pausing only for irreversible/paid actions, design forks, or human logins/CAPTCHAs.

---

## ⚡ 30-Second Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Copy rules/, skills/, and hooks/ into your agent config directory
#    (Claude Code, Cursor, Codex, Antigravity, or your project root)

# 3. Verify repo hygiene, hooks, and GPU safety locally (zero external deps)
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. (Optional) Dry-run GPU auto-routing locally (0 cloud billing)
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# 5. (Optional) Bootstrap guardrails into any repo in 1 second
python scripts/init_project_harness.py --git /path/to/your-project
```

---

## 🧭 Comparison & Repository Map

| Approach | Spec Compilation | Task Routing | Cloud GPU Offload | Verification | Footprint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bare LLM** | None (guesses) | Single thread until bloat | Local only | Self-reported | Ad-hoc prompts |
| **Prompt Packs** | Adjective stuffing | None | None | None | Long `.md` walls |
| **Heavy Frameworks** *(OpenHands / LangGraph)* | Framework-locked | Server / event graph | Docker / paid cloud | Server-side | Heavy infra stack |
| **⚡ AGY Harness Kit** | **Checklist Compiler (`8×`)** | **Direct vs Sliced** | **Local vs `L4/A100` (`0` Leak)** | **CLI Checks + Live Hooks** | **`<4.5 KB` + Py3 Stdlib** |

<details>
<summary><strong>📦 Full Repository Inventory</strong></summary>

| Pillar | File | Role |
| :--- | :--- | :--- |
| **Core** | [`rules/AGENTS.md`](rules/AGENTS.md) | `<4.5 KB` core control plane, decision gates & proof requirements |
| **01 · Compile** | [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) + [`schemas.md`](skills/prompt-architect/schemas.md) | Spec compiler + 5 domain checklists |
| **02 · Route** | [`rules/coding-executor.md`](rules/coding-executor.md) + [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) | Direct vs sliced routing rules + production telemetry auditor |
| **03 · GPU** | [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) + [`colab_offload.py`](scripts/colab_offload.py) | AST auto-router, `L4/A100` offload, secret guard & zero-leak runner |
| **03 · GPU** | [`colab_xfer.py`](scripts/colab_xfer.py), [`colab_attach.py`](scripts/colab_attach.py), [`colab_ssh_guard.py`](scripts/colab_ssh_guard.py), [`colab_monitor.py`](scripts/colab_monitor.py) | Chunked Keep-Alive transfer, web runtime attach, SSH guard & VRAM monitor |
| **03 · Tests** | [`scripts/verify_colab_rules.py`](scripts/verify_colab_rules.py) + [`test_colab_fast_path.py`](scripts/test_colab_fast_path.py) | Offline GPU safety tests + transport regression tests |
| **04 · Hooks** | [`hooks/hooks.json`](hooks/hooks.json) + [`harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) + [`test_hook.mjs`](scripts/test_hook.mjs) | Runtime polling circuit breaker, batching nudges & unit tests |
| **04 · Handoff** | [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-platform Python 3 clean session handoff |
| **05 · Doctor** | [`scripts/harness_doctor.py`](scripts/harness_doctor.py) + [`rules/lessons.md`](rules/lessons.md) | Automated CLI health verifier + `<=15` compounding lessons cap |
| **05 · Starter** | [`scripts/init_project_harness.py`](scripts/init_project_harness.py) + [`templates/project/`](templates/project) | 1-second project bootstrapper + starter templates |

</details>

---

> **If AGY Harness Kit turns vague prompts into clean specs, balanced code slices, and lower token bills—drop a ⭐ Star.**

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
