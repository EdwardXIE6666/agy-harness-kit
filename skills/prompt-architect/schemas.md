# Conditional Proof-First Master Spec Schemas (v2.1)

Select depth (`L1 Focused` vs `L2 Full`) and the matching domain matrix in Step 1-2 of [SKILL.md](SKILL.md).

## 0. Universal Core (Mandatory & First for ALL Domains)

Always populate these 3 blocks at the top of every spec before domain expansion:
1. **Proof-First Acceptance & Negative Cases**: exact verification command or falsifiable predicate that fails BEFORE the change and passes AFTER, plus `>= 1` negative/boundary test case.
2. **Scope & Negative Locks (`NEVER`)**: owned files/targets + explicit forbidden zones (untouched modules, no unrequested dependencies, no relaxed/mocked-out assertions, banned domain artifacts).
3. **Fact vs. Assumption Ledger**: tag critical metrics/constraints as `[VERIFIED]` (from user prompt, codebase, or primary logs) vs `[ASSUMED]` (proposed SOTA default requiring user sign-off if high-impact). Never present `[ASSUMED]` defaults as hard facts.

---

## 1. Software / Web / Agent Engineering

- **`[Core]` Contracts & Data Schemas**: exact endpoints, CLI flags, request/response shapes, types, idempotency keys, and backward-compatibility boundaries.
- **`[Core]` Failure Modes & Rollback**: error codes, fail-closed defaults, retry/backoff caps, and clean rollback path.
- **`[Conditional · if stateful/async]` State Machine & Concurrency**: valid states, transitions, lock/race guards, timeout/cancellation semantics.
- **`[Conditional · if latency/scale/UI/GPU-bound]` Quantitative SLOs & Compute Route**: p95 latency (`ms`), memory/bundle ceiling, responsive breakpoints (`390px` + desktop), or Local vs Colab GPU offload (`--timeout`, secret-safe sync, `COLAB_RECEIPT_JSON`).
- **`[Conditional · if trust boundary]` Security & Permissions**: auth/authz enforcement, secret redaction, input validation, least-privilege tool scopes.

## 2. Debugging / Incident RCA

- **`[Core]` Minimal Repro & Failure Signal**: exact 1-command reproduction script/input, observed error/trace, and expected invariant.
- **`[Core]` Symptom vs. Root Cause Boundary**: explicitly separate observable symptoms from candidate root causes (`NEVER` patch symptoms with silent `try/except` or retry hacks).
- **`[Core]` Hypothesis Elimination Table**: ranked hypotheses (`H1..Hn`), discriminating diagnostic probe for each, and decisive pass/fail evidence.
- **`[Core]` Blast-Radius & Regression Lock**: smallest surgical fix surface + permanent regression test proving the original bug cannot recur.

## 3. Data / ML / Benchmark Evaluation

- **`[Core]` Baseline vs. Target & Seed Lock**: exact baseline metric, primary target metric, random seeds, sample size (`n`), and deterministic replay command.
- **`[Core]` Anti-Leakage & Split Hygiene**: strict train/val/held-out isolation, contamination check (e.g., n-gram overlap / cross-day split), and explicit exclusion of dry-run/synthetic records from prod metrics.
- **`[Core]` Negative Controls & Confounders**: fair control comparison, false-positive rate (`NegFP`), and failure-mode attribution breakdown.
- **`[Conditional · if GPU-bound]` Compute & Zero-Leak GPU Route**: GPU tier priority (`L4 -> A100`, block slow `T4` BF16), `--timeout`, secret-safe transfer, and guaranteed `colab stop` (`orphan_sessions=0`).

## 4. Video / Motion / Commercial (`16:9` or `9:16`)

- **`[Core]` Delivery Container & Negative Locks**: resolution (`1920x1080` / `1080x1920`), exact `fps` (`60` UI / `24` cinema), color space (`Rec.709` / `sRGB`), duration (`00.000s`), loudness (`-14 LUFS`, `-1 dBTP`); `NEVER` pixel-diffusion UI text, static holds `> 4000ms`, or linear UI easing.
- **`[Core]` Millisecond & Frame Shot Table**: numbered `S01..SN` with `Start-End (ms & Frames)`, `Beat Purpose`, `BG/Mid/FG Layers`, `Action`, `Camera/Cursor Trajectory`, `Audio Cue (ms)`.
- **`[Core]` Motion Physics, Optics & Typography**: `spring(mass, stiffness, damping)` / `cubic-bezier`, Hex palette, WCAG contrast (`>= 7:1` headlines), font weights/sizes, platform safe zones (`%`).
- **`[Core]` 4-Layer Audio & Continuity**: Music (`BPM`, ducking `dB`), SFX (`ms`), Voiceover (word budget matching slots), Subtitles, plus shot-to-shot continuity bridges.
- **`[Core]` 3-Stage Render Gate**: 3 orthogonal Styleframes (~5% compute human sign-off) -> low-res Animatic -> 1x HD export (revise strictly by Shot-ID slice + lossless `ffmpeg` concat).

## 5. Visual / Image / 3D / CAD

- **`[Core]` Camera, Composition & Negative Locks**: aspect ratio, focal length (`24mm`/`50mm`/`85mm`), aperture/DoF, camera tilt (`deg`), safe margins (`%`); `NEVER` plastic/over-symmetric CGI artifacts or unreadable micro-text.
- **`[Core]` Lighting, Palette & Materials**: key/fill/rim angles, Kelvin temp (`3200K`/`5600K`), PBR roughness/metallic ranges, lived-in surface cues.
- **`[Conditional · if 3D/CAD/multi-pass]` Asset Separation & GPU Route**: exact outputs (`RGBA` PNG, `Z-depth`, `STEP`/`GLB` tolerance `mm`) + Local vs Colab GPU offload receipt.
- **`[Core]` Blind Visual QA Gate**: still-frame check (`<= 3` frames/loop), alpha-bleed check, contrast `>= 4.5:1`.

## 6. Hardware / PCB / Robotics

- **`[Core]` Electrical, Power & Negative Locks**: rails (`3.3V`/`5V`/actuator rail), peak current (`A`), trace width (`mm`/`mil`), thermal margin (`C`); `NEVER` share raw servo/motor noise with MCU power rail without isolation + common GND.
- **`[Core]` Stackup, Return Path & EMC/ESD**: layer count, reference GND planes, single-point `0R` split, `50R`/`90R`/`100R` differential impedance, TVS/ESD diodes, inductor keep-outs.
- **`[Core]` Mechanical & Pinout Constraints**: outline (`mm`), mounting holes, keep-outs, connector orientation, verified pin mapping table.
- **`[Core]` Machine DRC & Pre-Flash Gate**: `kicad-cli pcb drc` zero errors, 3D render check, simulator sanity pass before flashing.

## 7. Strategy / Research / Presentations / Docs

- **`[Core]` Audience, Falsifiable Thesis & Negative Locks**: target reader, decision to unlock, falsifiable claim; `NEVER` include uncited stats, vanity self-scores, or unexplained insider jargon.
- **`[Core]` Objective Constraints & KPIs**: budget, timeline, externally verifiable baseline vs. target delta.
- **`[Core]` SOTA Reference Matrix**: `>= 2` proven external benchmarks or patterns with concrete tradeoffs.
- **`[Conditional · if deck/doc]` Section / Slide Beat Sheet**: numbered flow, 1 core takeaway per section, visual metaphor type, word budget, and rendered visual layout QA (zero clipping/overlap).
