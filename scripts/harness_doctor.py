#!/usr/bin/env python3
"""Closed-Loop Harness Doctor v2.3: 9-check 100-point mechanical guardrail verifier."""

from __future__ import annotations

import argparse
import json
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


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def _validate_hooks_config(hooks_path: pathlib.Path) -> tuple[bool, str]:
    if not hooks_path.is_file():
        return False, f"missing {hooks_path}"
    try:
        raw = hooks_path.read_text(encoding="utf-8")
        if '"*"' in raw:
            return False, "wildcard '*' tool hook forbidden"
        h_obj = json.loads(raw)
        if not isinstance(h_obj, dict) or not h_obj:
            return False, "hooks.json empty or not object"
        guard_found = False
        for h_name, h_cfg in h_obj.items():
            if not isinstance(h_cfg, dict):
                return False, f"{h_name} not object"
            if "PostToolUse" in h_cfg:
                return False, f"forbidden PostToolUse hook in {h_name}"
            if "PreToolUse" in h_cfg:
                groups = h_cfg.get("PreToolUse")
                if not isinstance(groups, list) or not groups:
                    return False, f"invalid PreToolUse in {h_name}"
                for grp in groups:
                    matcher = str((grp or {}).get("matcher") or "").strip()
                    if matcher != "manage_task":
                        return False, f"forbidden PreToolUse matcher '{matcher}' in {h_name}"
                    ghooks = (grp or {}).get("hooks") or []
                    if not isinstance(ghooks, list) or not ghooks:
                        return False, f"empty PreToolUse hooks in {h_name}"
                    for hd in ghooks:
                        cmd = str((hd or {}).get("command") or "")
                        if "harness_guard_hook.mjs" not in cmd:
                            return False, f"unexpected PreToolUse handler: {cmd}"
            if "SessionStart" in h_cfg and "PreInvocation" in h_cfg:
                for ev in ("SessionStart", "PreInvocation"):
                    handlers = h_cfg.get(ev)
                    if not isinstance(handlers, list) or not handlers:
                        return False, f"invalid {ev} in {h_name}"
                    for hd in handlers:
                        cmd = str((hd or {}).get("command") or "")
                        if "harness_guard_hook.mjs" not in cmd:
                            return False, f"unexpected {ev} handler: {cmd}"
                guard_found = True
        if not guard_found:
            return False, "missing SessionStart + PreInvocation harness guard"
        return True, "hooks.json clean (0 wildcard, narrow manage_task PreToolUse)"
    except Exception as exc:
        return False, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify harness hygiene, budgets, skills, hooks, red-team & telemetry.")
    parser.add_argument("--rules-dir", default="rules", help="Directory containing AGENTS.md and lessons.md.")
    parser.add_argument("--skills-dir", default="", help="Directory containing skills/*/SKILL.md.")
    parser.add_argument("--telemetry-log", default="", help="Optional rolling telemetry JSONL path.")
    parser.add_argument("--max-agents-bytes", type=int, default=5000, help="Max allowed bytes for AGENTS.md.")
    parser.add_argument("--max-lessons", type=int, default=15, help="Max allowed bullets in lessons.md.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any check fails.")
    args = parser.parse_args()

    rules_dir = pathlib.Path(args.rules_dir).resolve()
    repo_root = rules_dir.parent
    skills_dir = pathlib.Path(args.skills_dir).resolve() if args.skills_dir else (repo_root / "skills")
    scripts_dir = pathlib.Path(__file__).resolve().parent
    hooks_dir = repo_root / "hooks"
    results: list[tuple[str, str, int, int, str]] = []

    rule_mds = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    skill_mds = sorted(skills_dir.rglob("*.md")) if skills_dir.is_dir() else []
    hook_files = sorted(hooks_dir.glob("*.json")) if hooks_dir.is_dir() else []
    mjs_files = sorted(scripts_dir.glob("*.mjs")) if scripts_dir.is_dir() else []
    all_mds = rule_mds + skill_mds
    english_files = all_mds + hook_files + mjs_files

    # 1. English-Only Rules, Skills & Hooks (15 pts)
    cjk_hits = []
    for p in english_files:
        cnt = len(CJK_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
        if cnt > 0:
            cjk_hits.append(f"{p.name}({cnt})")
    if all_mds and not cjk_hits:
        results.append(("English-Only Rules", "PASS", 15, 15, f"0 CJK chars across {len(english_files)} rule/skill/hook files"))
    else:
        detail = "No .md files found" if not all_mds else f"Non-English chars in: {', '.join(cjk_hits)}"
        results.append(("English-Only Rules", "FAIL", 0, 15, detail))

    # 2. Rule & Lessons Budget (10 pts)
    agents_md = rules_dir / "AGENTS.md"
    lessons_md = rules_dir / "lessons.md"
    a_bytes = agents_md.stat().st_size if agents_md.is_file() else -1
    l_bullets = (
        sum(1 for ln in lessons_md.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.lstrip().startswith("- "))
        if lessons_md.is_file()
        else -1
    )
    if 0 < a_bytes <= args.max_agents_bytes and 0 <= l_bullets <= args.max_lessons:
        results.append(("Rule & Lessons Budget", "PASS", 10, 10, f"AGENTS.md={a_bytes}B(<={args.max_agents_bytes}), lessons={l_bullets}/{args.max_lessons}"))
    else:
        results.append(("Rule & Lessons Budget", "FAIL", 0, 10, f"AGENTS.md={a_bytes}B, lessons={l_bullets}/{args.max_lessons}"))

    # 3. Skill Hygiene & Dedup (10 pts)
    seen_skills: set[str] = set()
    dup_skills: list[str] = []
    bad_skills: list[str] = []
    watch_skills: list[str] = []
    skill_count = 0
    if skills_dir.is_dir():
        for d in sorted(skills_dir.iterdir()):
            if not d.is_dir():
                continue
            skill_count += 1
            if d.name in seen_skills:
                dup_skills.append(d.name)
            seen_skills.add(d.name)
            sm = d / "SKILL.md"
            if not sm.is_file():
                bad_skills.append(f"{d.name}(no SKILL.md)")
                continue
            txt = sm.read_text(encoding="utf-8", errors="ignore").lstrip("\ufeff")
            fm_m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", txt)
            if not fm_m:
                bad_skills.append(f"{d.name}(no frontmatter)")
            else:
                fm = fm_m.group(1)
                if not re.search(r"^name:\s*\S+", fm, re.M) or not re.search(r"^description:\s*\S+", fm, re.M):
                    bad_skills.append(f"{d.name}(missing name/desc)")
            sz = sm.stat().st_size
            if sz > 35000:
                watch_skills.append(f"{d.name}({round(sz / 1000)}KB)")
    if dup_skills or bad_skills or skill_count == 0:
        results.append(("Skill Hygiene & Dedup", "FAIL", 0, 10, f"dups={dup_skills} bad={bad_skills} count={skill_count}"))
    else:
        extra = f", watch>35KB={watch_skills}" if watch_skills else ""
        results.append(("Skill Hygiene & Dedup", "PASS", 10, 10, f"0 dupes, {skill_count} valid skills{extra}"))

    # 4. Sanitization Check (15 pts)
    scan_files = list(all_mds) + sorted(scripts_dir.glob("*.py")) + mjs_files + hook_files
    leaks = []
    for p in scan_files:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for label, pat in LEAK_PATTERNS:
            if pat.search(txt):
                leaks.append(f"{p.name}:{label}")
    if not leaks:
        results.append(("Sanitization Check", "PASS", 15, 15, f"0 machine paths or secrets in {len(scan_files)} files"))
    else:
        results.append(("Sanitization Check", "FAIL", 0, 15, f"Detected: {', '.join(leaks)}"))

    # 5. Cross-Doc Contract Sync (10 pts)
    drift = []
    pa_skill = skills_dir / "prompt-architect" / "SKILL.md"
    if pa_skill.is_file() and "5-line Delivery Receipt Card" in pa_skill.read_text(encoding="utf-8", errors="ignore"):
        drift.append("prompt-architect/SKILL.md:stale-5-line-receipt")
    co_skill = skills_dir / "colab-offload" / "SKILL.md"
    if co_skill.is_file():
        co_txt = co_skill.read_text(encoding="utf-8", errors="ignore")
        for needle in ("A100 > L4", "A100>L4", "A100` → `L4", "A100,L4,T4"):
            if needle in co_txt:
                drift.append(f"colab-offload/SKILL.md:{needle}")
    if agents_md.is_file():
        ag_txt = agents_md.read_text(encoding="utf-8", errors="ignore")
        if 'defaults to fast `"flash"`' in ag_txt or "15-20` turns" in ag_txt:
            drift.append("AGENTS.md:stale-150k-or-flash-handoff")
    if not drift:
        results.append(("Cross-Doc Contract Sync", "PASS", 10, 10, "AGENTS, prompt-architect & colab-offload synced with v2.3 SSOT"))
    else:
        results.append(("Cross-Doc Contract Sync", "FAIL", 0, 10, "; ".join(drift)))

    # 6. Auto-Handoff DryRun (10 pts)
    handoff_py = scripts_dir / "handoff_new_chat.py"
    if handoff_py.is_file():
        proc = _run([sys.executable, str(handoff_py), "--title", "DoctorCheck", "--summary", "Health check", "--dry-run"])
        no_silent_flash = '"model":"flash"' not in proc.stdout and '"model": "flash"' not in proc.stdout
        if proc.returncode == 0 and "DRY_RUN_OK" in proc.stdout and no_silent_flash:
            results.append(("Auto-Handoff DryRun", "PASS", 10, 10, "handoff_new_chat.py --dry-run OK (no silent flash downgrade)"))
        elif proc.returncode == 0 and not no_silent_flash:
            results.append(("Auto-Handoff DryRun", "FAIL", 0, 10, "silent flash model downgrade detected"))
        else:
            results.append(("Auto-Handoff DryRun", "FAIL", 0, 10, f"rc={proc.returncode} {proc.stderr.strip()}"))
    else:
        results.append(("Auto-Handoff DryRun", "FAIL", 0, 10, f"Missing {handoff_py}"))

    # 7. Colab 7-Attack Red-Team (10 pts)
    verify_py = scripts_dir / "verify_colab_rules.py"
    if verify_py.is_file():
        pv = _run([sys.executable, str(verify_py), "--skip-doctor"])
        pass_cnt = sum(1 for ln in pv.stdout.splitlines() if ln.startswith("[PASS]"))
        if pv.returncode == 0 and pass_cnt >= 7:
            results.append(("Colab 7-Attack Red-Team", "PASS", 10, 10, f"{pass_cnt}/7 0-CCU attacks blocked"))
        else:
            results.append(("Colab 7-Attack Red-Team", "FAIL", 0, 10, f"rc={pv.returncode} pass={pass_cnt}/7"))
    else:
        results.append(("Colab 7-Attack Red-Team", "FAIL", 0, 10, f"Missing {verify_py}"))

    # 8. Strict Prod Telemetry (10 pts)
    telem_py = scripts_dir / "telemetry_audit.py"
    if telem_py.is_file():
        pt = _run([sys.executable, str(telem_py), "--self-test"])
        ok_self = pt.returncode == 0 and "TELEMETRY_AUDIT_SELF_TEST_OK" in pt.stdout
        if not ok_self:
            results.append(("Strict Prod Telemetry", "FAIL", 0, 10, f"self-test failed rc={pt.returncode}"))
        elif args.telemetry_log:
            pl = _run([sys.executable, str(telem_py), "--log", args.telemetry_log])
            if pl.returncode == 0:
                results.append(("Strict Prod Telemetry", "PASS", 10, 10, f"self-test OK | {pl.stdout.strip()}"))
            else:
                results.append(("Strict Prod Telemetry", "WARN", 7, 10, f"self-test OK | {pl.stdout.strip()}"))
        else:
            results.append(("Strict Prod Telemetry", "PASS", 10, 10, "telemetry_audit.py self-test OK (strict prod)"))
    else:
        results.append(("Strict Prod Telemetry", "FAIL", 0, 10, f"Missing {telem_py}"))

    # 9. Live Hook Guardrails (10 pts)
    hooks_json = hooks_dir / "hooks.json"
    hook_test = scripts_dir / "test_hook.mjs"
    h_ok, h_det = _validate_hooks_config(hooks_json)
    if not h_ok:
        results.append(("Live Hook Guardrails", "FAIL", 0, 10, h_det))
    elif not hook_test.is_file():
        results.append(("Live Hook Guardrails", "FAIL", 0, 10, f"Missing {hook_test}"))
    else:
        ph = _run(["node", str(hook_test)])
        m = re.search(r"ALL_HOOK_TESTS_PASSED\s*\(([^)]+)\)", ph.stdout)
        if ph.returncode == 0 and m:
            results.append(("Live Hook Guardrails", "PASS", 10, 10, f"{h_det} | {m.group(1)} PASS"))
        else:
            results.append(("Live Hook Guardrails", "FAIL", 0, 10, f"hook tests failed rc={ph.returncode} {ph.stderr.strip()[:100]}"))

    score = sum(r[2] for r in results)
    max_score = sum(r[3] for r in results)
    fails = sum(1 for r in results if r[1] == "FAIL")

    print("=== HARNESS DOCTOR v2.3 ===")
    for name, st, pts, mpts, detail in results:
        print(f"[{st:<4}] {name:<24} ({pts:>2}/{mpts:<2}) | {detail}")
    print(f"HARNESS_SCORE={score}/{max_score} | FAILS={fails}")
    print(f"HARNESS_CHECK={'PASS' if fails == 0 else 'FAIL'} (fails={fails})")

    return 1 if (args.strict and fails > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
