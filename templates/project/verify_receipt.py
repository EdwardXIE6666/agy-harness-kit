"""Run proof commands and print compact pass/fail receipts without flooding context."""

from __future__ import annotations

import argparse
import subprocess
import sys

DEFAULT_COMMANDS: list[str] = [
    # Auto-populated by init_project_harness.py
]


def run_cmd(cmd: str, max_lines: int) -> bool:
    """Execute one shell command and print a compact receipt."""
    proc = subprocess.run(cmd, shell=True, text=True, capture_output=True, errors="replace")
    if proc.returncode == 0:
        print(f"[PASS] {cmd}")
        return True
    combined = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip().splitlines()
    tail = combined[-max_lines:] if len(combined) > max_lines else combined
    print(f"[FAIL] {cmd} | EXPECTED: exit 0 | SAW: exit {proc.returncode}")
    for line in tail:
        print(f"  | {line}")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Compact verification receipt runner.")
    parser.add_argument("--cmd", action="append", default=[], help="Command to run (repeatable)")
    parser.add_argument("--max-lines", type=int, default=25, help="Tail lines shown on failure")
    args = parser.parse_args()

    cmds = args.cmd or [c for c in DEFAULT_COMMANDS if c.strip()]
    if not cmds:
        print("[SKIP] No proof commands configured. Pass --cmd or set DEFAULT_COMMANDS.")
        return 0

    results = [run_cmd(c, args.max_lines) for c in cmds]
    git_res = subprocess.run(["git", "status", "--short"], text=True, capture_output=True, errors="replace")
    if git_res.returncode == 0:
        changes = [ln for ln in git_res.stdout.splitlines() if ln.strip()]
        print(f"GIT_STATUS: {len(changes)} changed file(s)")
        for ln in changes[:10]:
            print(f"  {ln}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
