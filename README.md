# AGY Harness Kit

A lightweight (`<4.5 KB`, zero-dependency) engineering harness for coding agents — built to drop into Claude Code, Cursor, Codex, Antigravity, or any repo root.

[![CI](https://github.com/EdwardXIE6666/agy-harness-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/EdwardXIE6666/agy-harness-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-gray.svg)](LICENSE)
[![Core Footprint](https://img.shields.io/badge/Core-%3C4.5%20KB-blue.svg)](rules/AGENTS.md)
[![Dependencies](https://img.shields.io/badge/Core%20Deps-None%20(Stdlib)-green.svg)](scripts/harness_doctor.py)

**English** · [简体中文](README.zh-CN.md)

---

Most coding agents don't fail because the underlying model is weak. They fail because of everything around the model: vague prompts turn into guesswork, multi-file refactors pile into one long thread until invariants break, heavy GPU scripts stall laptops or leak cloud billing, and long sessions quietly burn tokens on cache resets and polling loops.

**AGY Harness Kit** addresses these five failure modes as a single, end-to-end workflow — packaged as plain Markdown rules, two focused skills, and standard-library scripts with no framework lock-in.

![Bare AI vs AGY Harness Kit](assets/hero_scorecard.png)

*See [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) for measurement methodology, offline reproducible suites, and caveats.*

## How the pieces fit together

Every non-trivial task moves through the same five stages:

```text
Your 1-line request
  │
  ├─ 1. Compile   skills/prompt-architect/   Turn vague words into a proof-first .md spec
  ├─ 2. Route     rules/coding-executor.md   Direct edit for small fixes; isolated slices for big ones
  ├─ 3. Offload   skills/colab-offload/      Keep CPU fast locally; burst GPU to cloud & auto-stop
  ├─ 4. Guard     hooks/ + handoff           Keep KV-cache warm; stop polling loops in-flight
  └─ 5. Verify    scripts/harness_doctor.py  Require real test output; turn lessons into scripts
```

Each layer solves the bottleneck left by the previous one. You can adopt the entire kit at once, or drop in only the pieces you need.

---

## 1. Compile the prompt before writing code

When you type *"Make the login API faster and more reliable"*, a bare agent starts editing immediately against ~6 unspoken guesses. Instead, [`skills/prompt-architect`](skills/prompt-architect/SKILL.md) compiles your request into an executable `.md` spec using the conditional domain matrices in [`schemas.md`](skills/prompt-architect/schemas.md) (covering Software, Debugging/RCA, Data/ML Eval, Video/Motion, 3D/CAD, Hardware/PCB, and Docs/Strategy).

![Prompt Compilation in Action](assets/upgrade_01_spec_compiler.png)

Here is what that 1-line request actually compiles into before any file is touched:

```markdown
# Spec: Login API Hardening [L2 Full · Software]

## 0. Proof-First Acceptance & Negative Locks
- Must fail BEFORE edit, pass AFTER: `npm test -- tests/auth.login.spec.ts` (200/401/429/503/replay)
- Load gate: `k6 run load/login.js` -> `p(95) < 80ms` [ASSUMED - confirm target], `0%` unexpected 5xx
- NEVER: modify DB migration schema, log raw passwords/tokens, add unrequested deps, or weaken tests

## 1. Vocabulary Elevation (Adjectives -> Engineering Primitives)
- "faster"   -> P95 Latency Budget (< 80ms [ASSUMED]), Redis Read-Through Cache, Connection Pooling
- "reliable" -> Idempotency Key (`X-Request-Id`), Fail-Closed Circuit Breaker, Token-Bucket Rate Limit

## 2. Core Contracts & Failure Modes
- Owned files [VERIFIED]: `src/auth/login.ts`, `src/auth/session_cache.ts`, `tests/auth.login.spec.ts`
- `POST /api/login`: `200 { token, expires_in: 3600 }` | `401 INVALID_CRED` | `429 RATE_LIMITED` | `503 CACHE_UNAVAILABLE`
- Duplicate `X-Request-Id` within 60s [ASSUMED] -> return cached result; Redis timeout > 150ms -> fail-closed `503`

## 3. Conditional Modules (Activated Only When Relevant)
- [Triggered · Auth] Constant-time hash compare (`timingSafeEqual`); redact `Authorization`/`password`
- [Skipped · N/A] Responsive UI / Cloud GPU Offload (not applicable — avoids schema padding)
```

Three design details make this work in practice:
- **Proof and `NEVER` locks come first**, so the agent knows what must fail/pass and what it cannot touch before thinking about implementation.
- **`[VERIFIED]` vs. `[ASSUMED]` tags** separate facts read from your repo from proposed defaults, preventing false precision from quietly turning into over-engineering.
- **Conditional depth (`L1 Focused` vs. `L2 Full`)** plus a `<=15` read cap during planning keeps small tasks lean and stops agents from wandering through `node_modules/` or `dist/`.

---

## 2. Route execution to match task size

Once the spec is ready, the next failure mode is mismatching the execution model to the work: spawning subagents for a 2-line typo wastes time, while cramming a 10-file refactor into one chat window degrades accuracy.

[`rules/coding-executor.md`](rules/coding-executor.md) splits work along clear, objective thresholds — reaching `100%` accuracy and `100%` 3-run consistency on unseen routing tasks (`-0.19s` faster than baseline):

![Smart Task Routing](assets/upgrade_02_routing_scorecard.png)

- **Small changes (`<=3` files and `<=150` lines)** stay directly in the main session with zero spawn overhead.
- **Larger refactors (`>3` files or `>150` lines)** split into bounded coder slices (`<=20` turns each) with explicit file write fences and per-slice test checks, audited by [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py).
- **Bulk visual checks (`>=3` screenshots or slides)** run in an isolated QA worker returning text-only defect lists, so images don't bloat the main context.

---

## 3. Offload GPU work without leaking idle VMs

For ordinary code, local execution is fastest. When a task pulls in PyTorch, Whisper, ComfyUI, or Blender Cycles, local laptops stall — while manual cloud notebooks easily leak idle GPU charges overnight or accidentally upload `.env` files.

[`skills/colab-offload`](skills/colab-offload/SKILL.md) and [`scripts/colab_offload.py`](scripts/colab_offload.py) handle this transparently:

![Zero-Leak Cloud GPU Offload](assets/upgrade_03_colab_offload.png)

Running `--route auto` inspects Python AST imports first. Pure CPU scripts stay local with `0s` startup overhead. Scripts with GPU imports sync code (strictly blocking `.env` and private keys) to an `L4` or `A100` runtime, stream files via Keep-Alive chunks ([`colab_xfer.py`](scripts/colab_xfer.py)), and wrap execution in timeout and `SIGINT`/`SIGTERM` traps so the VM always shuts down cleanly (`0` idle VMs left running).

---

## 4. Keep KV-cache warm and stop runtime waste

Even with clean specs and routing, long sessions quietly inflate API cost in three places: re-sending bulky uncached prompt walls every turn, switching models mid-session (wiping prompt KV-cache), and letting agents spin in status-polling loops or one-by-one shell commands.

![Token and KV-Cache Economics](assets/upgrade_04_cache_hooks_scorecard.png)

- **Compact rules + disk specs (`-71.3%` fresh input bloat)**: Keeping core rules under `<4.5 KB` and writing long specs to `.md` files cuts uncached input tokens sharply.
- **Single-model steady state (`-63.6%` cache cold resets)**: Avoiding mid-session model switching brings warm KV-cache hit rate to `93.8%` (where cached tokens cost `5×–10×` less than fresh input).
- **Narrow runtime hooks (`-60.7%` polling waste, `0 ms` normal tool tax)**: [`hooks/hooks.json`](hooks/hooks.json) and [`scripts/harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) forbid `*` wildcard tool matchers so normal tools pay zero overhead, while blocking repeated status polling live and nudging batching on serial tool chains. When a long thread approaches capacity, [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) rotates cleanly to a fresh session preserving the active model.

---

## 5. Close the loop so rules don't rot

Most agent configurations degrade over time: every bug adds another paragraph to `AGENTS.md` until rules contradict each other, and agents start claiming *"fixed"* without running tests.

![Graduate Lessons into Code](assets/upgrade_05_closed_loop_doctor.png)

This kit prevents prompt drift with two simple constraints:
1. **Cap written memory, graduate rules to code**: [`rules/lessons.md`](rules/lessons.md) is capped at `<=15` one-line bullets. Whenever a recurring check can be verified mechanically, it moves out of prose and into [`scripts/harness_doctor.py`](scripts/harness_doctor.py), keeping the core rules permanently under `<4.5 KB` (`-23%` smaller prompt surface).
2. **Require machine proof**: Non-trivial tasks aren't finished until real command output and diffs back up the claim. Low-risk reversible loops run autonomously; the agent only pauses for irreversible/paid actions, genuine design forks, or human auth/CAPTCHA steps.

---

## Quickstart

```bash
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 1. Install into your project for your host (non-destructive; supports --dry-run & --uninstall)
python scripts/install.py --target claude-code --dest /path/to/your-project
# Other targets: --target cursor | --target codex | --target antigravity
# Add --with-colab to also install optional Cloud GPU offload scripts

# 2. Verify rule budgets, secret sanitization, hooks, and cross-host installer locally
python scripts/harness_doctor.py --rules-dir rules --strict
python scripts/test_install.py

# 3. Cleanly revert at any time (restores existing CLAUDE.md / AGENTS.md / settings.json)
python scripts/install.py --dest /path/to/your-project --uninstall
```

## Host compatibility

Core rules and spec compilation are plain Markdown and work anywhere. `scripts/install.py` adapts directory layout, frontmatter, and native hooks automatically per host:

| Component | Claude Code | Cursor | Codex | Antigravity |
| :--- | :---: | :---: | :---: | :---: |
| **One-command installer & uninstall** (`scripts/install.py`) | Full (`CLAUDE.md` + `.claude/`) | Full (`.cursor/rules/*.mdc`) | Full (`AGENTS.md` + `.agents/`) | Full (`rules/` + `hooks/`) |
| **Core rules & `prompt-architect` v2.1** | Full | Full | Full | Full |
| **Runtime Guardrail Hooks** (`SessionStart` + `PreToolUse`) | Native (`claude_code_hook.mjs`) | Rules only | Rules only | Native (`harness_guard_hook.mjs`) |
| **Doctor, Telemetry & Colab GPU Offload** (`--with-colab`) | Full (CLI) | Full (CLI) | Full (CLI) | Full (CLI) |
| **Local Session Auto-Handoff** (`handoff_new_chat.py`) | Manual handoff | Manual handoff | Manual handoff | Native API |

## Repository layout

```text
agy-harness-kit/
├── rules/
│   ├── AGENTS.md                 # Core <4.5 KB control plane & proof gates
│   ├── coding-executor.md        # Direct vs. sliced coding thresholds
│   └── lessons.md                # Capped (<=15) compounding mistake ledger
├── skills/
│   ├── prompt-architect/         # v2.1 conditional proof-first compiler + 7 schemas
│   └── colab-offload/            # Auto local/cloud GPU routing playbook
├── hooks/
│   └── hooks.json                # Zero-wildcard runtime hook bindings
├── scripts/
│   ├── install.py                # Cross-host installer & clean manifest uninstaller (+ test_install.py)
│   ├── claude_code_hook.mjs      # Native Claude Code SessionStart & PreToolUse(Bash) hook adapter
│   ├── harness_doctor.py         # Automated hygiene, sync, hook & safety verifier
│   ├── harness_guard_hook.mjs    # Runtime polling breaker & batching nudges (+ test_hook.mjs)
│   ├── handoff_new_chat.py       # Clean session rotation preserving active model
│   ├── telemetry_audit.py        # Production execution telemetry auditor
│   ├── init_project_harness.py   # 1-second repo bootstrapper
│   └── colab_*.py                # Offload, chunked transfer, web attach, SSH guard & monitor
├── docs/
│   └── BENCHMARKS.md             # Measurement methodology, reproducible commands & caveats
├── CHANGELOG.md
├── CONTRIBUTING.md
└── templates/project/            # Drop-in AGENTS.md, PROJECT_MAP.md & verify_receipt.py
```

## License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
