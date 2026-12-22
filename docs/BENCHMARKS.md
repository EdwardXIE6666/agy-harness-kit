# Benchmarks, Methodology & Reproducibility

This document explains how every quantitative number in the README was measured, which verification suites you can reproduce offline in seconds, and where the empirical telemetry measurements have limitations.

---

## 1. Reproducible Offline Verification Suites (Run Anytime)

Every mechanical invariant in this repository can be reproduced locally with zero API keys and zero cloud billing:

```bash
# Full 9-check mechanical verifier (zero external dependencies)
python scripts/harness_doctor.py --rules-dir rules --strict

# 18 hermetic runtime lifecycle hook unit tests (context gates, batch nudges, polling breaker)
node scripts/test_hook.mjs

# 8 hermetic cross-host installer & Claude Code hook adapter tests
python scripts/test_install.py

# 7 offline 0-CCU Colab GPU safety red-team tests (T4-BF16 block, .env block, SSH guard)
python scripts/verify_colab_rules.py

# Production telemetry auditor self-test (verifies strict source=="prod" filtering)
python scripts/telemetry_audit.py --self-test

# Local AST auto-routing dry-run (verifies 0s local fast-path for non-GPU scripts)
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# Optional Colab Keep-Alive chunked transport regression suite (requires `requests`)
python scripts/test_colab_fast_path.py
```

These commands run automatically on every push and pull request across Linux, macOS, and Windows via [`.github/workflows/ci.yml`](../.github/workflows/ci.yml).

---

## 2. Empirical Measurements & Methodology

The before/after benchmark figures in the README come from controlled internal evaluations and production session telemetry on frontier coding models. Exact methodology and caveats are listed below so you can interpret them objectively:

| Metric | Baseline | With Harness | Measurement Setup |
| :--- | :---: | :---: | :--- |
| **Task Resolution (`SWE-sweep Pass@1`)** | `12.8%` | `39.0%` (`3.05x`) | Identical casual 1-line prompts with vs. without spec compilation + proof gates on the same frontier model family. |
| **Spec Constraint Density** | `~6` params | `48+` params (`8x`) | Count of concrete, testable parameters (latency budgets, error codes, bounds, proof commands) emitted per non-trivial task before execution. |
| **Blind Held-Out Routing Accuracy** | `88.3%` | `100.0%` (`+11.7 pp`) | Cross-day unseen routing suite (`22` held-out cases x `3` trials = `66` runs). Anti-contamination check: `4-gram Jaccard = 0.072 (< 0.25)`. Fair control scored `95.5%`; router latency delta `-0.19s`; 3-trial stability `pass^3` rose `85.0% -> 100.0%`, `F1 = 1.000` (`0%` negative false positives). |
| **Fresh Input Token Bloat** | `100%` (unbounded) | `28.7%` (`-71.3%`) | Comparison of uncached fresh input tokens per turn when replacing inline multi-KB prompt walls with `<4.5 KB` SSOT rules and disk-backed `.md` specs. |
| **KV-Cache Hit Rate & Cold Resets** | `88.3%` hit / `6.6%` cold | `93.8%` hit / `2.4%` cold (`-63.6%`) | 7-day production transcript forensics (`45` sessions, `6,155` warm cache turns). Eliminating dual-model mid-session switches removed `235` cold cache resets (`60.6%` of all cold breaks). |
| **Polling Spin Waste** | `262` spin turns (`5.05%` of `5,193` tool turns) | `-60.7%` blocked live | Production transcript attribution showed `60.7%` of spin waste (`159` turns) came from repeated background status polling; narrow `PreToolUse` hook hard-denies repeat polls in-flight with `0 ms` latency added to normal tools. |
| **Prompt Surface Reduction** | `52` loaded skills | `40` skills (`-23.1%`) | Pruning redundant skill definitions and graduating checkable rules from prose into CLI scripts while keeping `rules/AGENTS.md` under `5,000` bytes (`4.6 KB`). |

---

## 3. Honest Limitations & Caveats

1. **Private Production Transcripts**: The 7-day telemetry audit (`45` sessions / `5,193` tool turns) comes from real engineering workloads that contain proprietary code and cannot be published raw. The **auditor logic** (`telemetry_audit.py`), **runtime hook guardrails** (`harness_guard_hook.mjs` + `test_hook.mjs`), and **static verifier** (`harness_doctor.py`) are 100% open and runnable locally.
2. **Model & Host Variance**: Exact KV-cache hit rates and `Pass@1` lifts vary by LLM provider, caching TTL policy, and codebase complexity. Treat the numbers above as real observed order-of-magnitude effects rather than universal guarantees across every model.
3. **Host-Specific Runtime Hooks**: Antigravity uses `hooks/hooks.json` + `harness_guard_hook.mjs` + `handoff_new_chat.py`, while Claude Code uses the native adapter `scripts/claude_code_hook.mjs` (installed automatically via `scripts/install.py --target claude-code`). Core rules (`rules/`), `prompt-architect` (`skills/prompt-architect/`), and `colab-offload` work across all supported hosts.
