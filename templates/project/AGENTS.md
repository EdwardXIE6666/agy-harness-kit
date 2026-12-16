# Project Contract

## Proof Commands
{{PROOF_COMMANDS}}
- Rule: run `python scripts/verify_receipt.py` before declaring done; no exit-0 receipt, no merge.

## Done Means
- All proof commands pass after final edits with a clean `git diff`.
- Zero deleted/weakened assertions, zero unrequested abstractions or scope creep.

## Ownership & Map
- Read `PROJECT_MAP.md` (`<=100` lines) first before searching files; keep edits surgical.
- Update `PROJECT_MAP.md` when adding entrypoints, modules, or invariants.

## Never
- Never expose `.env`, keys, tokens, or secrets in code, logs, or prompts.
- Never weaken tests or mock away failures to force green.
- Never loop >2 times on the same error (`STALL` -> stop and rethink).
- Never push, deploy, drop tables, or run migrations without explicit approval.
