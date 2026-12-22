# Changelog

All notable changes to **AGY Harness Kit** are documented in this file.

## [v2.4.0] - 2026-12-22

### Added
- **Cross-Platform CI (`.github/workflows/ci.yml`)**: Automated verification on Linux, macOS, and Windows for the zero-dependency core suite, AST local dry-run, and optional Colab transport tests.
- **`prompt-architect` v2.1 (Conditional Proof-First Schemas)**:
  - Proof-First acceptance tests and `NEVER` negative locks moved to the top of every compiled spec.
  - Explicit `[VERIFIED]` vs. `[ASSUMED]` tagging to prevent false precision.
  - `L1 Focused` vs. `L2 Full` conditional depth tiers to prevent checklist padding on scoped tasks.
  - Expanded from 5 to 7 domain matrices (added **Debugging / Incident RCA** and **Data / ML / Benchmark Evaluation**).
- **Documentation & Transparency**:
  - Added [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) documenting measurement methodology, offline reproducible commands, and honest limitations.
  - Added [`CONTRIBUTING.md`](CONTRIBUTING.md) and explicit Host Compatibility Matrix in both READMEs.
  - Replaced dark-mode visuals with 12 light-mode bilingual visuals (`assets/*.png` + `assets/zh/*.png`) and rewrote `README.md` / `README.zh-CN.md` as a cohesive 5-stage workflow.

### Fixed
- Removed leftover private playbook reference (`x-ai-playbook`) from `rules/AGENTS.md`.

## [v2.3.0] - 2026-12-21

### Added
- Real-time zero-wildcard lifecycle hooks (`hooks/hooks.json`, `scripts/harness_guard_hook.mjs`) with 18 hermetic unit tests (`scripts/test_hook.mjs`).
- 9-check Closed-Loop Harness Doctor v2.3 (`scripts/harness_doctor.py`).
- Model-preserving 80% auto-handoff script (`scripts/handoff_new_chat.py`), removing silent `"flash"` downgrades.

## [v2.2.0] - 2026-12-16

### Added
- 7-attack offline 0-CCU Colab GPU red-team suite (`scripts/verify_colab_rules.py`).
- Strict `source == "prod"` production telemetry auditor (`scripts/telemetry_audit.py`).
- Keep-Alive chunked Colab transfer (`scripts/colab_xfer.py`) and 8-test transport suite (`scripts/test_colab_fast_path.py`).
