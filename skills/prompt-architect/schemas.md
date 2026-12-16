# Domain Multi-Dimensional Master Spec Schemas

Select the matching schema in Step 2 of [SKILL.md](SKILL.md). Every populated spec must satisfy all dimensions listed for its domain.

## 1. Video / Motion / Commercial (`16:9` or `9:16`)

1. **Delivery & Render Container**: resolution (`1920x1080` / `1080x1920`), exact `fps` (`60` for UI/code motion, `24` for cinema), color space (`Rec.709` / `AgX` / `sRGB`), duration (`00.000s`), codec/loudness (`H.264`, `-14 LUFS`, `-1 dBTP` ceiling).
2. **Millisecond & Frame Shot Table**: every shot numbered `S01..SN` with exact `Start-End (ms & Frames @ fps)`, `Beat Purpose`, `Visual Composition (BG/Mid/FG Z-layers)`, `Exact Action & Subject State`, `Camera/Cursor Trajectory`, `Audio/SFX Cue (ms)`. Never collapse multi-beat sequences into coarse buckets.
3. **Motion Physics & Timing Math**: explicit easing (`spring(mass, stiffness, damping)` or `cubic-bezier(x1,y1,x2,y2)`), stagger intervals (`ms`), hold durations (`ms`), cursor acceleration/click overshoot scale (`1.0 -> 0.94 -> 1.0`).
4. **Optics, Color Palette & Typography**: `perspective(px)` / `rotateX/Y(deg)` / focal length (`mm`), background/surface/accent Hex palette, WCAG contrast (`>= 7:1` for headlines), font families, weights, `px` sizes, tracking, and platform safe-zone margins (`%`).
5. **4-Layer Audio Architecture**: Layer 1 Music (`BPM`, cut/beat-sync timestamps, ducking `dB`), Layer 2 SFX (`Click/Pop/Whoosh/Sub-drop` exact `ms`), Layer 3 Voiceover/TTS (word budget matching `ms` slots, zero filler words), Layer 4 Subtitles (max chars/line, dwell frames).
6. **Inter-Shot Continuity & Negative Locks**: explicit continuity bridges (action/eyeline/color carry-over) + banned defects (`NEVER` pixel-diffusion UI text, zero static holds `> 4000ms`, zero linear easing on UI cards).
7. **Dual-Pass Verification Gate**: 3-stage human-gated render (3 orthogonal Styleframes ~5% compute for human director sign-off -> low-res Animatic for pacing -> 1x HD export; revisions strictly per-Shot ID slice re-render + lossless `ffmpeg` concat) + dual-pass audio+video QA.

## 2. Software / Web / Agent Engineering

1. **System Boundary & Reframe**: architecture pattern, ownership boundaries, explicit non-goals (`NEVER`).
2. **Contracts & Data Schemas**: exact API endpoints, request/response JSON shapes, TypeScript/DB schemas, idempotency keys, and backward-compatibility constraints.
3. **State Machine & Edge Cases**: valid states, transitions, concurrency/race guards, failure modes, retry/backoff caps, and rollback strategy.
4. **Quantitative SLOs & Budgets**: p95 latency (`ms`), bundle/memory ceiling (`KB`/`MB`), token/API cost cap, accessibility/responsive breakpoints (`390px` mobile + desktop), and compute route (Local vs Colab GPU tier chain, `--timeout`, secret-safe `--upload/--download`, and `COLAB_RECEIPT_JSON` zero-leak gate for ML/GPU jobs).
5. **Security & Permissions**: auth/authz checks, secret isolation, input validation, least-privilege tool scopes.
6. **Executable Proof Harness**: exact test/lint/build/typecheck commands, negative test cases, and stop-loss condition (`2-fail STALL`).

## 3. Visual / Image / 3D / CAD

1. **Camera & Composition**: aspect ratio, focal length (`24mm`/`50mm`/`85mm`), aperture/DoF, camera elevation/tilt (`deg`), rule-of-thirds/layer placement, margin breathing room (`%`).
2. **Lighting & Color Temperature**: key/fill/rim light angles, Kelvin color temp (`3200K`/`5600K`), specular/bloom rules, shadow softness.
3. **Material, PBR & Micro-Imperfections**: roughness/metallic ranges, lived-in surface cues (micro-scratches, skin pores, film grain, dust), banned plastic/symmetry artifacts.
4. **Asset & Layer Separation**: exact multi-pass/layer outputs (`RGBA` PNG, `Z-depth`, `Normal`, `T-pose` / 4-view turnaround, `STEP`/`GLB` tolerance `mm`), and compute route (Local vs Colab GPU offload for Cycles/ComfyUI/4K upscale with 0-leak receipt).
5. **Visual QA Gate**: blind still-frame audit (`2-3` frames max per loop), alpha-bleed check, contrast ratio `>= 4.5:1`.

## 4. Hardware / PCB / Robotics

1. **Electrical & Power Budgets**: rails (`3.3V`/`5V`/servo rail), peak current (`A`), trace width (`mm`/`mil`), via current rating, thermal margin (`C`).
2. **Stackup, Return Path & EMC/ESD**: layer count, reference GND planes, single-point `0R` ground split, `50R`/`90R`/`100R` differential impedance, TVS/ESD diodes, inductor keep-out copper rules.
3. **Mechanical & Pinout Constraints**: board outline (`mm`), mounting holes, keep-out zones, connector orientation, pin mapping table, decoupled actuator power + common GND.
4. **Machine Verification Gate**: `kicad-cli pcb drc` zero errors, 3D render visual check, simulator pre-flash sanity loop.

## 5. Strategy / Research / Presentations / Docs

1. **Audience & Core Thesis**: target reader, decision to unlock, falsifiable core claim.
2. **Quantitative Constraints & KPIs**: budget, timeline, target metrics, baseline vs. target delta.
3. **SOTA Benchmark Matrix**: >= 2 proven industry references with concrete metrics/patterns adapted.
4. **Section / Slide Beat Sheet**: numbered sequence with core takeaway, visual/chart type, word budget (`<= N` chars/slide), and source citations.
5. **Visual & Fact QA Gate**: rendered-page layout check (zero overflow/overlap/truncation) + citation verification against primary outputs.
