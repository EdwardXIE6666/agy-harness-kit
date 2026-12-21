---
trigger: always_on
---

# Optional Coding Execution Split: Main Agent vs External Coder (SSOT)

Use this optional rule when pairing a primary interactive agent with an external CLI coding executor (e.g., separate quota or headless worker).

## 1. Routing Threshold
- **Main Agent Direct (default for speed)**: changes touching `<=3` files AND `<=150` estimated changed lines; trivial tweaks; agent config/docs/non-code work; explicit `"edit directly"` request; or external executor auth/quota/timeout fallback (never retry blindly).
- **Delegate to External Coder**: changes touching `>3` core files OR `>150` estimated changed lines, multi-layer refactors, bulk test generation, parallel independent modules, or explicit delegation request.
- **Non-Git Workspaces**: if a code task exceeds the delegation threshold without `.git`, do not silently bypass fences; offer `python scripts/init_project_harness.py --git <dir>` first or confirm with the user before broad direct edits.

## 2. Responsibilities & Sizing Gate
- **Plan Phase**: clarify scope, decompose, lock interfaces/briefs/owned files/verify commands (read-only scouting only).
- **Execution Phase**: dispatch scoped worker briefs, verify summary, file diff, and targeted checks at each gate, then sign off.
- **Decompose** any task with `>5` core files, `>=2` loosely coupled layers, or `>300` lines into `3–6 min / <=20 turns` slices:
  1. **Sequential Pipeline**: fresh session per stage; run targeted tests per stage and full suite at the end.
  2. **Contract-First Parallel**: lock shared interfaces first, then run 2–3 workers on strictly disjoint `Owned files` (or isolated `git worktree` directories).
  3. **Scout -> Plan -> Execute**: run a read-only scout first on unfamiliar codebases before dispatching write slices.
  - Auto-run 2 routine sequential stages; ask user approval for `>=3` stages or parallel fan-out.

## 3. Model Tiering
- **Fast / bulk**: lightweight model + low thinking for boilerplate, mechanical edits, and bulk test generation.
- **Standard (default)**: balanced model + medium thinking for multi-file features, refactors, and bug fixes.
- **Deep / hard**: flagship reasoning model + high thinking for complex algorithms, concurrency bugs, and architecture changes.

## 4. Deterministic Harness & Telemetry Ledger
- **Execution Fences**: Pass explicit `--owned`, `--forbidden`, and `--verify-cmd` to every worker slice; enforce post-edit syntax backpressure (`py_compile` / `node --check` / JSON / conflict markers), `3x` cross-edit STALL abort, bash-spin abort, and assertion-integrity guards (no silent test deletions or skips).
- **Rolling-Window Telemetry**: Append 1 JSONL record per real run (`source: "prod"`, `status`, `tier`, `durationSec`, `turns`, `blocked`, `syntaxFixups`; never pollute during `--dry-run`, evals, or unit tests). Audit the last 20 `prod` runs with `python scripts/telemetry_audit.py --log <jsonl>` (`>=75%` pass rate, `>=25%` fast-tier offload, `<=25%` abnormal exits including `verify_failed`, `fence_violation`, and `assertion_guard_failed`).
