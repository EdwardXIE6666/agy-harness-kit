#!/usr/bin/env python3
"""Rolling-window JSONL telemetry auditor for coding-executor offload & stall health."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile

ABNORMAL_STATUSES = frozenset({"stall_abort", "bash_spin_abort", "turn_budget", "timeout", "failed"})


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
) -> dict:
    if not log_path.is_file():
        return {
            "status": "COLD",
            "total": 0,
            "fast_count": 0,
            "fast_pct": 0.0,
            "abnormal_count": 0,
            "abnormal_pct": 0.0,
            "detail": "cold(0/4 runs)",
        }

    records: list[dict] = []
    for line in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
            if isinstance(obj, dict):
                records.append(obj)
        except json.JSONDecodeError:
            continue

    win = records[-window:] if window > 0 else records
    total = len(win)
    if total < 4:
        return {
            "status": "COLD",
            "total": total,
            "fast_count": 0,
            "fast_pct": 0.0,
            "abnormal_count": 0,
            "abnormal_pct": 0.0,
            "detail": f"cold({total}/4 runs)",
        }

    fast_count = sum(1 for r in win if classify_tier(r) == "fast")
    abnormal_count = sum(1 for r in win if str(r.get("status") or "") in ABNORMAL_STATUSES)
    fast_pct = round((fast_count * 100.0) / total, 1)
    abnormal_pct = round((abnormal_count * 100.0) / total, 1)
    ok = fast_pct >= min_fast_pct and abnormal_pct <= max_abnormal_pct
    return {
        "status": "PASS" if ok else "WARN",
        "total": total,
        "fast_count": fast_count,
        "fast_pct": fast_pct,
        "abnormal_count": abnormal_count,
        "abnormal_pct": abnormal_pct,
        "detail": f"n={total}, fast={fast_pct:.1f}%(>={min_fast_pct:.0f}%), abnormal={abnormal_pct:.1f}%(<={max_abnormal_pct:.0f}%)",
    }


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        log = pathlib.Path(td) / "telemetry.jsonl"
        rows = [
            {"status": "ok", "tier": "hydrogen", "model": "fast-tier"},
            {"status": "ok", "tier": "neon", "model": "standard-tier"},
            {"status": "ok", "tier": "neon", "model": "standard-tier"},
            {"status": "stall_abort", "tier": "carbon", "model": "deep-tier"},
        ]
        log.write_text("\n".join(json.dumps(r) for r in rows) + "\n{corrupt json\n", encoding="utf-8")
        res = audit_jsonl(log, window=20)
        assert res["total"] == 4, f"expected total=4, got {res}"
        assert res["fast_count"] == 1 and res["fast_pct"] == 25.0, f"bad fast stats: {res}"
        assert res["abnormal_count"] == 1 and res["abnormal_pct"] == 25.0, f"bad abnormal stats: {res}"
        assert res["status"] == "PASS", f"expected PASS, got {res}"
    print("TELEMETRY_AUDIT_SELF_TEST_OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit rolling-window worker telemetry JSONL.")
    ap.add_argument("--log", default="", help="Path to telemetry JSONL log file")
    ap.add_argument("--window", type=int, default=20, help="Trailing runs window size")
    ap.add_argument("--min-fast-pct", type=float, default=25.0, help="Minimum fast-tier offload percentage")
    ap.add_argument("--max-abnormal-pct", type=float, default=25.0, help="Maximum abnormal exit percentage")
    ap.add_argument("--self-test", action="store_true", help="Run built-in unit self-test and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()

    if not args.log:
        print("[COLD] Provide --log <path> or --self-test", file=sys.stderr)
        return 1

    res = audit_jsonl(pathlib.Path(args.log), args.window, args.min_fast_pct, args.max_abnormal_pct)
    print(f"[{res['status']}] {res['detail']}")
    return 0 if res["status"] in ("PASS", "COLD") else 2


if __name__ == "__main__":
    raise SystemExit(main())
