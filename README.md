<div align="center">

# ⚡ AGY Harness Kit

### **Stop Writing 400-Line Babysitting Prompts. Strap a 5-Layer Nuclear Exoskeleton onto Your AI Agent.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![SSOT Rules](https://img.shields.io/badge/Rules-%3C%3D%205%20KB%20SSOT-indigo.svg)](rules/AGENTS.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20English--Only-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)
[![Harness Engineering](https://img.shields.io/badge/Paradigm-Harness%20Engineering-amber.svg)](#5-layer-architecture)

**English** | **[简体中文](README.zh-CN.md)**

<br/>

![AGY Harness Kit 5-Layer Architecture](assets/architecture.png)

</div>

---

## 🚀 Why This Changes Everything

> **Prompt Engineering is dead. Welcome to Harness Engineering.**
> While everyone else is busy copy-pasting bloated 12-page *"act as a 10x rockstar engineer"* system prompts that rot the context window, **AGY Harness Kit** distills the battle-tested playbooks of top SpaceX, Anthropic, and elite open-source builders into **one surgical `< 5 KB` Single-Source-of-Truth brain** that forces any coding agent to operate like a ruthless Staff Engineer—even when you only type **five sloppy words**.

### 💀 Ordinary AI Setup vs. ⚡ AGY Harness Kit

| Pain Point | 🐢 Ordinary AI Agent Setup | ⚡ With **AGY Harness Kit** |
| :--- | :--- | :--- |
| **Prompting Effort** | You write essays explaining style, edge cases, and output formats | **Drop a 5-word casual thought.** Built-in `Reframe + Sharpen` compiler auto-translates it into domain-exact 5-part specs |
| **Rule Bloat & Conflicts** | 8 overlapping `.md` files arguing with each other, burning tokens every turn | **One `< 5 KB` English-only `AGENTS.md` (SSOT)** — zero drift, zero contradiction, 58%+ context overhead wiped out |
| **Fake "Done" Claims** | *"Everything looks great!"* -> crashes on the first run | **No Receipt, No Done.** Mandatory tests + `git diff` + Anti-Slop cleanup + batch visual QA before delivery |
| **Infinite Doom Loops** | Burns 40 minutes patching its own broken patches | **2-Fail Stop-Loss & 3-Round Cap** — aborts broken paths fast and forces architectural rethink |
| **Goldfish Amnesia** | Repeats the exact same mistake in every fresh conversation | **Self-Evolving `lessons.md`** — every correction compounds permanently (hard-capped at 15 razor-sharp bullets) |
| **Context Meltdown** | 300-turn zombie chats slowing down 7x from cache misses | **Zero-Nag Auto-Handoff (`handoff_new_chat.py`)** + **`harness_doctor.py`** 1-second mechanical guardrail audit |

### 🔥 The 5 Superpowers Packed Inside

1. **🧠 Autonomous `Reframe + Sharpen` Prompt Compiler** — Never asks you for jargon, prompts, or commands. Translates vague wishes into measurable engineering specs, starts from raw primary files, runs quick experiments to settle technical choices itself, and delivers working v1 straight away for low-cost tasks (or a 10-second sanity-check blueprint before heavy lifts).
2. **🎯 Zero-Drift English-Only SSOT** — All agent-facing `.md` files stay strictly in crisp, unambiguous English to eliminate translation hallucination and preserve reasoning bandwidth, while still conversing with you in your preferred language.
3. **🛡️ Ruthless Proof Gates & Anti-Slop** — Strips filler comments and speculative defensive clutter (`try/catch` around impossible paths). Code requires passing tests; decks/UI require batch visual inspection; media requires keyframe-to-draft sign-off before burning HD credits.
4. **📈 Self-Evolving Compounding Memory (`lessons.md` + `PROJECT_MAP.md`)** — Every correction you give becomes a permanent guardrail (pruned automatically at 15 bullets so it never bloats), paired with `<= 100`-line per-repo maps so new sessions hit full speed in 1 second.
5. **🩺 Mechanical Guardrails (`harness_doctor.py` + `handoff_new_chat.py`)** — Pure Python 3 standard-library scripts with **zero background RAM overhead** that verify rule size, CJK drift, path/secret sanitization, and spin up clean continuation conversations automatically.

---

## 🏗️ 5-Layer Architecture

```mermaid
flowchart TD
    U["Plain-Language User Goal"] --> L1

    subgraph L1["Layer 1: Control Plane (SSOT Rules)"]
        R1["rules/AGENTS.md: Core ethos, compilation, gates, context lifecycle"]
        R2["rules/lessons.md: Self-evolving mistake log (hard cap 15 bullets)"]
    end

    L1 --> L2

    subgraph L2["Layer 2: Routing & Execution Plane"]
        E1["Main Agent: Fast direct edits (<=3 files & <=150 lines) and drafts"]
        E2["Optional External Coder: Large/parallel slices (>3 files or >150 lines)"]
        E3["Optional Reviewer / Visual QA: Risk-gated diff audit & batch screenshot QA"]
    end

    L2 --> L3

    subgraph L3["Layer 3: Capability Plane (Progressive Disclosure)"]
        M1["Lean Always-On MCPs: Core daily tools only"]
        S1["On-Demand Skills: Domain playbooks loaded only when triggered"]
    end

    L2 --> L4

    subgraph L4["Layer 4: Verification & Lifecycle Harness"]
        V1["Proof Gates: Tests + diff + Anti-Slop | Visual QA | Keyframe -> Draft -> HD"]
        V2["Stop-Loss Cap: 2-fail fallback & max 2-3 fix rounds before redesign"]
        V3["scripts/handoff_new_chat.py & scripts/harness_doctor.py"]
    end

    L4 --> L5

    subgraph L5["Layer 5: Project Memory Plane"]
        P1["Per-Repo PROJECT_MAP.md (<=100 lines: architecture, commands, pitfalls)"]
    end
```

---

## 📦 What's in the Box

| File | Footprint | Purpose |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](rules/AGENTS.md) | `< 5 KB` SSOT Brain | Drop-in master rulebook: compilation, proof gates, stop-loss, context hygiene |
| [`rules/lessons.md`](rules/lessons.md) | Hard Cap 15 Bullets | Self-evolving compounding mistake memory |
| [`rules/coding-executor.md`](rules/coding-executor.md) | Optional Split Rule | Vendor-neutral threshold (`<=3 files & <=150 lines` direct vs external coder) |
| [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-Platform Python 3 | Zero-copy-paste automated conversation handoff via local API |
| [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1-Second Guardrail | Verifies rule size, 0 CJK drift, zero leaked paths/secrets, and dry-run health |
| [`assets/architecture.png`](assets/architecture.png) | `2720×1530` Diagram | High-resolution 5-layer architecture visual |

---

## ⚡ 30-Second Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Drop rules/AGENTS.md & rules/lessons.md into your agent's global rules directory
#    (e.g., Antigravity plugin rules/, Claude Code CLAUDE.md, or repo root)
#    Optional: edit <USER_LANGUAGE> and <USER_ADDRESS> in rules/AGENTS.md

# 3. Run the 1-second mechanical guardrail check
python scripts/harness_doctor.py --rules-dir rules --strict
```

> **If this harness just saved you hours of prompt wrestling and debugging loops, drop a ⭐ Star so more builders can stop babysitting their AI!**

---

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
