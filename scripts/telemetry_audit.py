#!/usr/bin/env python3
"""Rolling-window JSONL telemetry auditor for coding-executor offload, pass rate & stall health (v2.3)."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile

ABNORMAL_STATUSES = frozenset({
    "stall_abort",
    "bash_spin_abort",
    "turn_budget",
    "timeout",
    "failed",
    "verify_failed",
    "fence_violation",
    "assertion_guard_failed",
})


def classify_tier(record: dict) -> str:
    raw = str(record.get("tier") or record.get("model") or "").lower()
    if any(k in raw for k in ("hydrogen", "fast", "flash")):
        return "fast"
    if "carbon" in raw:
        return "deep"
    if "neon" in raw:
        return "standard"
    return "default"


def audit_jsonl(
    log_path: pathlib.Path,
    window: int = 20,
    min_fast_pct: float = 25.0,
    max_abnormal_pct: float = 25.0,
    min_pass_pct: float = 75.0,
    strict_prod: bool = True,
    require_source: bool = False,
) -> dict:
    if not log_path.is_file():
        return {
            "status": "COLD",
            "total": 0,
            "excluded": 0,
            "pass_count": 0,
            "pass_pct": 0.0,
            "fast_count": 0,
            "fast_pct": 0.0,
            "abnormal_count": 0,
            "abnormal_pct": 0.0,
            "eq_per_ok": None,
            "detail": "cold(0/4 runs)",
        }

    records: list[dict] = []
    excluded = 0
    for line in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
            if not isinstance(obj, dict):
                continue
        except json.JSONDecodeError:
            continue
        if strict_prod:
            src = obj.get("source")
            if src is None:
                if require_source:
                    excluded += 1
                    continue
            elif str(src).strip().lower() != "prod":
                excluded += 1
                continue
        records.append(obj)

    win = records[-window:] if window > 0 else records
    total = len(win)
    if total < 4:
        return {
            "status": "COLD",
            "total": total,
            "excluded": excluded,
            "pass_count": 0,
            "pass_pct": 0.0,
            "fast_count": 0,
            "fast_pct": 0.0,
            "abnormal_count": 0,
            "abnormal_pct": 0.0,
            "eq_per_ok": None,
            "detail": f"cold({total}/4 prod runs, excl={excluded})",
        }

    pass_count = sum(1 for r in win if str(r.get("status") or "") == "ok")
    fast_count = sum(1 for r in win if classify_tier(r) == "fast")
    abnormal_count = sum(1 for r in win if str(r.get("status") or "") in ABNORMAL_STATUSES)
    pass_pct = round((pass_count * 100.0) / total, 1)
    fast_pct = round((fast_count * 100.0) / total, 1)
    abnormal_pct = round((abnormal_count * 100.0) / total, 1)

    tok_eq = 0.0
    has_tokens = False
    for r in win:
        toks = r.get("tokens")
        if isinstance(toks, dict) and any(k in toks for k in ("in", "cacheRead", "out")):
            has_tokens = True
            tok_eq += int(toks.get("in") or 0) + 0.1 * int(toks.get("cacheRead") or 0) + 5.0 * int(toks.get("out") or 0)
    eq_per_ok = round(tok_eq / pass_count) if (has_tokens and pass_count > 0) else None
    eq_note = f", eq/ok={eq_per_ok}" if eq_per_ok is not None else ""

    ok = pass_pct >= min_pass_pct and fast_pct >= min_fast_pct and abnormal_pct <= max_abnormal_pct
    return {
        "status": "PASS" if ok else "WARN",
        "total": total,
        "excluded": excluded,
        "pass_count": pass_count,
        "pass_pct": pass_pct,
        "fast_count": fast_count,
        "fast_pct": fast_pct,
        "abnormal_count": abnormal_count,
        "abnormal_pct": abnormal_pct,
        "eq_per_ok": eq_per_ok,
        "detail": f"prod={total}(excl={excluded}), pass={pass_pct:.1f}%(>={min_pass_pct:.0f}%), fast={fast_pct:.1f}%(>={min_fast_pct:.0f}%), abnormal={abnormal_pct:.1f}%(<={max_abnormal_pct:.0f}%){eq_note}",
    }


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        log = pathlib.Path(td) / "telemetry.jsonl"
        rows = [
            {"source": "eval", "status": "failed", "tier": "carbon", "model": "eval-noise"},
            {"source": "dry_run", "status": "timeout", "tier": "neon", "model": "dry-noise"},
            {"source": "prod", "status": "ok", "tier": "hydrogen", "model": "fast-tier", "tokens": {"in": 8000, "cacheRead": 40000, "out": 1000}},
            {"source": "prod", "status": "ok", "tier": "neon", "model": "standard-tier", "tokens": {"in": 12000, "cacheRead": 50000, "out": 1500}},
            {"source": "prod", "status": "ok", "tier": "neon", "model": "standard-tier", "tokens": {"in": 10000, "cacheRead": 30000, "out": 1200}},
            {"source": "prod", "status": "verify_failed", "tier": "carbon", "model": "deep-tier", "tokens": {"in": 15000, "cacheRead": 20000, "out": 2000}},
        ]
        log.write_text("\n".join(json.dumps(r) for r in rows) + "\n{corrupt json\n", encoding="utf-8")
        res = audit_jsonl(log, window=20, strict_prod=True, require_source=True)
        assert res["total"] == 4 and res["excluded"] == 2, f"bad strict prod filter: {res}"
        assert res["pass_count"] == 3 and res["pass_pct"] == 75.0, f"bad pass stats: {res}"
        assert res["fast_count"] == 1 and res["fast_pct"] == 25.0, f"bad fast stats: {res}"
        assert res["abnormal_count"] == 1 and res["abnormal_pct"] == 25.0, f"bad abnormal stats: {res}"
        assert res["eq_per_ok"] is not None and res["eq_per_ok"] > 0, f"missing eq_per_ok: {res}"
        assert res["status"] == "PASS", f"expected PASS, got {res}"
    print("TELEMETRY_AUDIT_SELF_TEST_OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit rolling-window worker telemetry JSONL (strict prod).")
    ap.add_argument("--log", default="", help="Path to telemetry JSONL log file")
    ap.add_argument("--window", type=int, default=20, help="Trailing prod runs window size")
    ap.add_argument("--min-pass-pct", type=float, default=75.0, help="Minimum ok pass percentage")
    ap.add_argument("--min-fast-pct", type=float, default=25.0, help="Minimum fast-tier offload percentage")
    ap.add_argument("--max-abnormal-pct", type=float, default=25.0, help="Maximum abnormal exit percentage")
    ap.add_argument("--require-source", action="store_true", help="Exclude records missing source=='prod'")
    ap.add_argument("--self-test", action="store_true", help="Run built-in unit self-test and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()

    if not args.log:
        print("[COLD] Provide --log <path> or --self-test", file=sys.stderr)
        return 1

    res = audit_jsonl(
        pathlib.Path(args.log),
        window=args.window,
        min_fast_pct=args.min_fast_pct,
        max_abnormal_pct=args.max_abnormal_pct,
        min_pass_pct=args.min_pass_pct,
        strict_prod=True,
        require_source=args.require_source,
    )
    print(f"[{res['status']}] {res['detail']}")
    return 0 if res["status"] in ("PASS", "COLD") else 2


if __name__ == "__main__":
    raise SystemExit(main())
