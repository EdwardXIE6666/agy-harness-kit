# Contributing to AGY Harness Kit

Contributions are welcome — especially host adapters (Claude Code, Cursor, Codex), new domain schemas, and reproducible evaluation fixtures.

## Core Design Constraints

Before opening a pull request, keep these repository invariants in mind:
1. **Zero external dependencies in core**: `rules/`, `skills/`, `hooks/`, `scripts/harness_doctor.py`, `scripts/harness_guard_hook.mjs`, `scripts/handoff_new_chat.py`, `scripts/telemetry_audit.py`, and `scripts/init_project_harness.py` must run on standard-library Python 3 and Node.js only.
2. **English-only rules, skills, and hooks**: All `.md` files under `rules/` and `skills/`, plus `.json` / `.mjs` under `hooks/` and `scripts/`, must contain 0 CJK characters (enforced automatically by `harness_doctor.py`).
3. **Strict size budgets**: Keep `rules/AGENTS.md` under `5,000` bytes and `rules/lessons.md` at `<= 15` bullet items. Graduate repeatable rules into automated checks rather than adding prose.
4. **No personal paths or secrets**: Never commit local user paths (`/Users/...`, `C:\Users\...`), API keys, or tokens.

## Verification Checklist Before Submitting a PR

Run these checks locally before pushing:

```bash
# 1. Core 9-check verifier (must exit 0 with FAILS=0)
python scripts/harness_doctor.py --rules-dir rules --strict

# 2. Local AST dry-run
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# 3. Optional Colab Keep-Alive transport tests (requires `requests`)
python scripts/test_colab_fast_path.py
```

## High-Value Contribution Areas

- **Host Adapters**: Native hook and install adapters for Claude Code (`.claude/settings.json`), Cursor (`.cursor/rules/*.mdc`), and Codex.
- **Public Evaluation Cases**: Open, self-contained routing and spec-compilation fixtures that anyone can run in CI.
- **Cross-Platform Edge Cases**: Shell and path handling fixes tested across Linux, macOS, and Windows.
