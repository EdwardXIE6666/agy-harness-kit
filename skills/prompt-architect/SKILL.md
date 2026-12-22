---
name: prompt-architect
description: Compile plain-language goals into Top-1% studio-grade, conditional, proof-first Master Specs and executable prompts. Trigger on every non-trivial planning, debugging, evaluation, creative, engineering, hardware, or strategy task before pitching routes or executing.
---

# Prompt Architect v2.1 (Conditional Proof-First Spec Compiler)

Never settle for conceptual labels, unmeasured adjectives, or bloated static checklists. Compile every non-trivial goal into a **proof-first, assumption-tagged Master Spec** paired with a 10-second executive decision brief.

## Scout Budget (95/100 Pareto Cap)

Aim for **95/100 staff-engineer / studio-director quality fast**, not 99/100 after 50 reads:
- **Hard planning scout cap**: max **`<= 12` planning calls** (packed into `<= 3` parallel batches; hard global cap `<= 15` per AGENTS.md) before drafting the Master Spec. Stop scouting as soon as primary bottlenecks, contracts, and SOTA patterns are clear; defer deep SDK/reference reading to post-approval execution.
- **Read narrowly**: load only the matching domain playbook, `schemas.md`, and direct target files — never dig into `node_modules/`, `site-packages/`, `dist/`, or unrelated logs during planning.
- **Pack probes**: at most `1` consolidated local telemetry/probe script (all metrics in one run) and `<= 1` external SOTA search (skip search if local playbooks already cover current SOTA cleanly).

Done when: planning finishes scouting within budget (`<= 12` calls) with zero blind guesses on direct target files.

## Step 1 — Depth Triage & Vocabulary Elevation

1. **Select Spec Depth** (prevent Schema Padding / over-engineering):
   - **`L1 Focused`** (scoped feature, bugfix, CLI flag, single-module change): Universal Core + ONLY triggered domain modules. Mark inapplicable modules `N/A`.
   - **`L2 Full`** (multi-module refactor, greenfield system, commercial video, PCB, benchmark suite, executive deck): Universal Core + full matching domain matrix.
2. **Select Domain Matrix** from the 7 domains in [schemas.md](schemas.md) (`Software`, `Debugging/RCA`, `Data/ML Eval`, `Video/Motion`, `Visual/3D/CAD`, `Hardware/PCB`, `Strategy/Docs`).
3. **Replace vague adjectives** (`polished`, `smooth`, `clean`, `fast`, `reliable`, `better`) with `6-12` concrete domain primitives, equations, timestamps, Hex codes, or falsifiable predicates.

Done when: depth (`L1`/`L2`), domain matrix, and precision primitives are locked with zero unqualified adjectives.

## Step 2 — Proof-First & Conditional Expansion

1. **Populate the Universal Core FIRST** (before architectural prose):
   - **Proof-First Acceptance**: exact pass/fail command or objective predicate (must fail BEFORE edit and pass AFTER edit, plus `>= 1` negative/edge case).
   - **Scope & Negative Locks (`NEVER`)**: owned files/boundaries + explicit forbidden edits (untouched modules, no unrequested deps, no weakened test assertions, banned defects).
   - **Fact vs. Assumption Separation**: tag every critical number/constraint as `[VERIFIED]` (from user/code/logs) or `[ASSUMED]` (proposed SOTA default). NEVER let invented defaults masquerade as confirmed requirements.
2. **Expand Triggered Domain Modules** per [schemas.md](schemas.md):
   - Populate every `[Core]` module for the matched domain; activate `[Conditional]` modules ONLY when the task touches that surface (e.g., auth, concurrency, GPU compute, responsive UI).
   - Keep concrete bracketed slots (`[APP_NAME]`, `[PRIMARY_HEX]`) for missing user assets, paired with `[ASSUMED]` defaults so the spec stays immediately auditable.

Done when: Proof-First tests, `NEVER` locks, `[VERIFIED]`/`[ASSUMED]` tags, and all triggered modules are concretely populated.

## Step 3 — Dual Self-Audit Gate (Completeness + Anti-False-Precision)

Verify both predicates before responding:
1. **Execution Completeness**: *"Could a staff engineer or studio director execute this spec verbatim without guessing any critical contract, boundary, timing, or edge case?"*
2. **Anti-False-Precision & Anti-Bloat**: *"Did I smuggle any `[ASSUMED]` number as a `[VERIFIED]` requirement, or invent unnecessary complexity just to fill an inapplicable checklist slot?"*

Done when: both gates pass with zero hidden assumptions and zero padded requirements.

## Step 4 — Dual-Surface Delivery (Zero Chat-Wall Bloat)

Present two cleanly separated surfaces so human attention stays light while machine granularity stays maxed:
- **Surface A — 10s Decision Brief (for the user)**: Premise check (challenge weak assumptions upfront), `1 / 2` route options with 1-line tradeoffs, and explicit sign-off callouts for any high-impact `[ASSUMED]` defaults.
- **Surface B — Full Master Spec (dedicated artifact)**: For specs `> 40` lines, ALWAYS write the complete un-truncated Master Spec to a dedicated `.md` file and link it clearly in chat (never dump a 5,000+ char wall inline); pass the `.md` file verbatim to downstream coders/subagents.

Done when: both Surface A and Surface B are delivered, ending with the 4-line Delivery Receipt Card + standalone 3-bullet Micro-Coaching block (per AGENTS.md).
