#!/usr/bin/env python3
"""Portable mechanical guardrail checker for AI agent harness rules and scripts."""

import argparse
import pathlib
import re
import subprocess
import sys

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
LEAK_PATTERNS = [
    ("Windows user path", re.compile(r"[A-Za-z]:[/\\]Users[/\\]", re.IGNORECASE)),
    ("macOS user path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("Linux home path", re.compile(r"/home/[A-Za-z0-9._-]+/")),
    ("Potential secret/token", re.compile(r"(?:sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|ghp_[A-Za-z0-9]{20,})")),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify harness rule hygiene, size budgets, and scripts.")
    parser.add_argument("--rules-dir", default="rules", help="Directory containing AGENTS.md and lessons.md.")
    parser.add_argument("--max-agents-bytes", type=int, default=5000, help="Max allowed bytes for AGENTS.md.")
    parser.add_argument("--max-lessons", type=int, default=15, help="Max allowed bullets in lessons.md.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any check fails.")
    args = parser.parse_args()

    rules_dir = pathlib.Path(args.rules_dir).resolve()
    scripts_dir = pathlib.Path(__file__).resolve().parent
    results = []

    md_files = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    if not md_files:
        results.append(("Rule Files Present", "FAIL", f"No .md files found in {rules_dir}"))
    else:
        results.append(("Rule Files Present", "PASS", f"Found {len(md_files)} rule file(s)"))

    # 1. English-only check
    cjk_hits = []
    for p in md_files:
        cnt = len(CJK_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
        if cnt > 0:
            cjk_hits.append(f"{p.name}({cnt})")
    if not cjk_hits:
        results.append(("English-Only Rules", "PASS", "0 CJK characters in rule files"))
    else:
        results.append(("English-Only Rules", "FAIL", f"Non-English chars in: {', '.join(cjk_hits)}"))

    # 2. Size & lessons budget
    agents_md = rules_dir / "AGENTS.md"
    lessons_md = rules_dir / "lessons.md"
    a_bytes = agents_md.stat().st_size if agents_md.is_file() else -1
    l_bullets = (
        sum(1 for ln in lessons_md.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.lstrip().startswith("- "))
        if lessons_md.is_file()
        else -1
    )
    if 0 < a_bytes <= args.max_agents_bytes and 0 <= l_bullets <= args.max_lessons:
        results.append(("Rule & Lessons Budget", "PASS", f"AGENTS.md={a_bytes}B(<={args.max_agents_bytes}), lessons={l_bullets}/{args.max_lessons}"))
    else:
        results.append(("Rule & Lessons Budget", "FAIL", f"AGENTS.md={a_bytes}B, lessons={l_bullets}/{args.max_lessons}"))

    # 3. Hardcoded local paths / secret leak check
    leaks = []
    for p in md_files:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for label, pat in LEAK_PATTERNS:
            if pat.search(txt):
                leaks.append(f"{p.name}:{label}")
    if not leaks:
        results.append(("Sanitization Check", "PASS", "0 machine-specific paths or secret patterns"))
    else:
        results.append(("Sanitization Check", "FAIL", f"Detected: {', '.join(leaks)}"))

    # 4. Handoff dry-run
    handoff_py = scripts_dir / "handoff_new_chat.py"
    if handoff_py.is_file():
        proc = subprocess.run(
            [sys.executable, str(handoff_py), "--title", "DoctorCheck", "--summary", "Health check", "--dry-run"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode == 0 and "DRY_RUN_OK" in proc.stdout:
            results.append(("Auto-Handoff DryRun", "PASS", "handoff_new_chat.py --dry-run OK"))
        else:
            results.append(("Auto-Handoff DryRun", "FAIL", f"rc={proc.returncode} {proc.stderr.strip()}"))
    else:
        results.append(("Auto-Handoff DryRun", "FAIL", f"Missing {handoff_py}"))

    # 5. Colab offload v2.0 dry-run (AST auto-route + ordered GPU chain receipt)
    offload_py = scripts_dir / "colab_offload.py"
    if offload_py.is_file():
        p_auto = subprocess.run(
            [sys.executable, str(offload_py), "--route", "auto", "--dry-run", str(pathlib.Path(__file__).resolve())],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        p_chain = subprocess.run(
            [sys.executable, str(offload_py), "--gpu", "L4,T4", "--dry-run", str(pathlib.Path(__file__).resolve())],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        xfer_py = scripts_dir / "colab_xfer.py"
        p_xfer = subprocess.run(
            [sys.executable, str(xfer_py), "--help"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ) if xfer_py.is_file() else None
        ok_auto = p_auto.returncode == 0 and '"route":"local"' in p_auto.stdout
        ok_chain = p_chain.returncode == 0 and '"requested_tiers":["L4","T4"]' in p_chain.stdout
        ok_xfer = p_xfer is not None and p_xfer.returncode == 0
        if ok_auto and ok_chain and ok_xfer:
            results.append(("Colab Offload DryRun", "PASS", "auto->local + L4,T4 failover + colab_xfer + receipt JSON OK"))
        else:
            results.append(("Colab Offload DryRun", "FAIL", f"auto_rc={p_auto.returncode} chain_rc={p_chain.returncode} xfer_ok={ok_xfer}"))

    fails = sum(1 for _, st, _ in results if st == "FAIL")
    print("=== HARNESS DOCTOR ===")
    for name, st, detail in results:
        print(f"[{st}] {name:<22} | {detail}")
    print(f"HARNESS_CHECK={'PASS' if fails == 0 else 'FAIL'} (fails={fails})")

    return 1 if (args.strict and fails > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
