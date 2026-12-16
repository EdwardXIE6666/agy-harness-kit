---
name: prompt-architect
description: Compile plain-language goals into Top-1% studio-grade, multi-dimensional, quantitative Master Specs and executable prompts. Trigger on every non-trivial planning, creative, engineering, hardware, or strategy task before pitching routes or executing.
---

# Prompt Architect (Top-1% Master Spec Compiler)

Never settle for conceptual labels or 3-line buzzword summaries. Compile every non-trivial goal into an **un-truncated, production-grade Master Spec** paired with a 10-second executive decision brief.

## Scout Budget (95/100 Pareto Cap)

Aim for **95/100 staff-engineer / studio-director quality fast**, not 99/100 after 50 reads:
- **Hard planning scout cap**: max **`<= 12` planning calls** (packed into `<= 3` parallel batches; hard global cap `<= 15` per AGENTS.md) before drafting the Master Spec. Stop scouting as soon as primary bottlenecks, contracts, and SOTA patterns are clear; defer deep SDK/reference reading to post-approval execution.
- **Read narrowly**: load only the matching domain playbook, `schemas.md`, and direct target files — never dig into `node_modules/`, `site-packages/`, `dist/`, or unrelated logs during planning.
- **Pack probes**: at most `1` consolidated local telemetry/probe script (all metrics in one run) and `<= 1` external SOTA search (skip search if local playbooks already cover current SOTA cleanly).

Done when: planning finishes scouting within budget (`<= 12` calls) without dropping any required dimension of [schemas.md](schemas.md).

## Step 1 — Domain Reframe (Vocabulary Elevation)

1. Identify the true target domain and check any installed domain playbook (or run `1` quick SOTA web search if the domain is unfamiliar).
2. Extract **8-12 domain-native precision terms** from top practitioners (e.g., `Spring Damper Physics`, `Kinetic Typography`, `Z-Depth Parallax`, `-14 LUFS`, `Idempotency Key`, `Impedance Matching`).
3. Replace every vague, unqualified adjective (`polished`, `high quality`, `smooth`, `clean`, `professional`, `fast`, `reliable`) with exact parameters, equations, timestamps, Hex codes, coordinates, or machine-verifiable predicates.

Done when: 8-12 precision terms are explicitly listed and zero unqualified adjectives remain.

## Step 2 — Ceiling-First Multi-Dimensional Expansion

1. Read [schemas.md](schemas.md) and select the matching domain dimension matrix.
2. Expand the task into a **complete, un-truncated Master Spec** covering every required dimension in that schema (never compress into 2-3 high-level slogans):
   - **Video / Motion**: millisecond + frame-accurate (`00.000s`, `@ 60fps`) shot-by-shot breakdown with physics math (`spring(mass, stiffness, damping)` / `cubic-bezier`), Z-layers, typography/Hex/contrast/safe-zones, 3D camera/cursor choreography, 4-layer audio millisecond cues (`-14 LUFS`), inter-shot continuity, and negative locks.
   - **Engineering / Strategy / Visual / Hardware**: full contracts, invariants, SLOs, optics/materials, electrical/DRC budgets, or beat sheets per [schemas.md](schemas.md).
3. When concrete user assets (app name, brand Hex, screenshots, API keys) are not yet provided at planning time, fill every millisecond/parameter row with realistic Top-1% studio defaults and explicit bracketed slots (`[APP_NAME]`, `[PRIMARY_HEX]`, `[SCREENSHOT_1]`) so the blueprint is immediately auditable and drop-in executable.

Done when: every required dimension in the matched schema is populated with concrete numbers, ranges, or testable contracts.

## Step 3 — Top-1% Ceiling Self-Audit Gate

Ask: *"Could a Top-1% studio director, staff engineer, or hardware lead execute this spec verbatim without guessing any critical timing, physics, visual, audio, schema, or edge-case parameter?"*
If NO, drill down and fill every ambiguous slot before responding.

Done when: no critical execution parameter relies on guesswork and every acceptance criterion is objectively verifiable.

## Step 4 — Dual-Surface Delivery (Zero Chat-Wall Bloat)

Present two cleanly separated surfaces so human attention stays light while machine granularity stays maxed:
- **Surface A — 10s Decision Brief (for the user)**: Premise check (challenge suboptimal user assumptions upfront), `1 / 2` route options with 1-line tradeoffs, and 2-3 plain-language questions to fill bracketed slots.
- **Surface B — Full Master Spec (dedicated artifact)**: For specs `> 40` lines, ALWAYS write the complete un-truncated multi-dimensional Master Spec to a dedicated `.md` artifact/spec file and link it clearly in chat (never dump a 5,000+ char wall of text inline); keep chat limited to Surface A + 1 compact core-SLO/metrics summary table + spec file link, and pass the spec file/text verbatim to downstream execution/subagents.

Done when: both Surface A (concise decision brief) and Surface B (linked Master Spec artifact) are delivered, ending with the 4-line Delivery Receipt Card + standalone 3-bullet Micro-Coaching block (per AGENTS.md).
