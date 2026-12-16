#!/usr/bin/env python3
"""7-attack adversarial verification suite for Colab GPU rules & guardrails (0 CCU)."""

from __future__ import annotations

import argparse
import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
SSH_GUARD = SCRIPTS_DIR / "colab_ssh_guard.py"
OFFLOAD = SCRIPTS_DIR / "colab_offload.py"
DOCTOR = SCRIPTS_DIR / "harness_doctor.py"

DOC_PATHS = [
    REPO_ROOT / "rules" / "AGENTS.md",
    REPO_ROOT / "skills" / "colab-offload" / "SKILL.md",
]


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify Colab GPU guardrails with 7 adversarial attacks.")
    ap.add_argument(
        "--skip-doctor",
        action="store_true",
        help="Skip invoking harness_doctor.py (used when called from harness_doctor.py to avoid recursion)",
    )
    args = ap.parse_args(argv)
    results: list[tuple[str, bool, str]] = []

    with tempfile.TemporaryDirectory() as td:
        td_path = pathlib.Path(td)
        bf16_py = td_path / "train_bf16.py"
        bf16_py.write_text(
            "import torch\nx = torch.zeros((4, 4), dtype=torch.bfloat16)\n",
            encoding="utf-8",
        )
        plain_py = td_path / "plain_gpu.py"
        plain_py.write_text(
            "import torch\nprint(torch.cuda.is_available())\n",
            encoding="utf-8",
        )
        secret_env = td_path / ".env"
        secret_env.write_text("API_KEY=secret123\n", encoding="utf-8")

        # Attack 1: SSH guard blocks unattached session without creating any VM
        p1 = _run([sys.executable, str(SSH_GUARD), "-s", "__verify_unattached_gpu__"])
        ok1 = p1.returncode != 0 and "BLOCKED" in (p1.stderr + p1.stdout)
        results.append(("Attack 1: SSH guard blocks unattached gpu", ok1, f"rc={p1.returncode} {p1.stderr.strip()}"))

        # Attack 2: Default colab_offload.py --dry-run uses L4,A100 (no silent T4)
        p2 = _run([sys.executable, str(OFFLOAD), "--dry-run", str(bf16_py)])
        out2 = p2.stdout + p2.stderr
        ok2 = p2.returncode == 0 and "--gpu L4" in out2 and "--gpu T4" not in out2
        results.append(("Attack 2: Default chain uses L4,A100 (no T4)", ok2, f"rc={p2.returncode}"))

        # Attack 3: BF16 script targeting T4 is hard-blocked unless --allow-t4-bf16
        p3 = _run([sys.executable, str(OFFLOAD), "--dry-run", "--gpu", "T4", str(bf16_py)])
        out3 = p3.stdout + p3.stderr
        ok3 = p3.returncode == 2 and "BLOCKED" in out3 and "--allow-t4-bf16" in out3
        results.append(("Attack 3: BF16 on T4 hard-blocked", ok3, f"rc={p3.returncode} {p3.stderr.strip()}"))

        # Attack 4: --self-unassign + --download hard-blocked
        p4 = _run(
            [
                sys.executable,
                str(OFFLOAD),
                "--dry-run",
                "--self-unassign",
                "--download",
                "/content/work/out.zip",
                str(plain_py),
            ]
        )
        out4 = p4.stdout + p4.stderr
        ok4 = p4.returncode == 2 and "BLOCKED" in out4
        results.append(("Attack 4: --self-unassign + --download blocked", ok4, f"rc={p4.returncode} {p4.stderr.strip()}"))

        # Attack 5: Sensitive .env blocked BEFORE VM provisioning
        p5 = _run([sys.executable, str(OFFLOAD), "--dry-run", "--upload", str(secret_env), str(plain_py)])
        out5 = p5.stdout + p5.stderr
        ok5 = p5.returncode == 2 and "Blocked uploading sensitive file" in out5 and "colab new" not in out5
        results.append(("Attack 5: Secret .env blocked pre-provision", ok5, f"rc={p5.returncode} {p5.stderr.strip()}"))

        # Attack 7 (tested in tempdir): Post-probe attached-T4 BF16 hard block
        if str(SCRIPTS_DIR) not in sys.path:
            sys.path.insert(0, str(SCRIPTS_DIR))
        import colab_offload

        orig_probe = colab_offload._probe_remote_hardware
        orig_prov = colab_offload._provision_session
        orig_run = colab_offload._run
        exec_called: list[list[str]] = []

        def fake_run(cmd, **_kwargs):
            if len(cmd) >= 2 and cmd[0] == "colab" and cmd[1] == "exec":
                exec_called.append(cmd)
            if len(cmd) >= 2 and cmd[0] == "colab" and cmd[1] == "sessions":
                return 0, "[colab] No active sessions found on server."
            return 0, ""

        buf_out, buf_err = io.StringIO(), io.StringIO()
        try:
            colab_offload._probe_remote_hardware = lambda _s, dry_run=False: {"gpu": "Tesla T4", "vram_mb": 15360}
            colab_offload._provision_session = lambda _a, _s, _c, dry_run=False: (0, False, "colab-existing", None)
            colab_offload._run = fake_run
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                rc7 = colab_offload.main(["--use-existing", "-s", "gpu", str(bf16_py)])
        finally:
            colab_offload._probe_remote_hardware = orig_probe
            colab_offload._provision_session = orig_prov
            colab_offload._run = orig_run
        err7 = buf_err.getvalue().strip()
        ok7 = rc7 == 2 and "BLOCKED" in err7 and not exec_called
        results.append(("Attack 7: Post-probe attached-T4 BF16 blocked", ok7, f"rc={rc7} {err7}"))

    # Attack 6: Cross-doc consistency + optional harness_doctor.py zero failures
    stale_hits = []
    for dp in DOC_PATHS:
        if not dp.is_file():
            stale_hits.append(f"missing:{dp.name}")
            continue
        txt = dp.read_text(encoding="utf-8")
        for needle in ("A100 > L4", "A100>L4", "A100` → `L4", "A100,L4,T4"):
            if needle in txt:
                stale_hits.append(f"{dp.name}:{needle}")

    if args.skip_doctor:
        ok6 = not stale_hits
        detail6 = f"stale={stale_hits} doctor=skipped"
    else:
        p6 = _run([sys.executable, str(DOCTOR), "--rules-dir", str(REPO_ROOT / "rules"), "--strict"])
        doc_out = p6.stdout + p6.stderr
        ok6 = (not stale_hits) and p6.returncode == 0 and "FAILS=0" in doc_out and "HARNESS_CHECK=PASS" in doc_out
        detail6 = f"stale={stale_hits} doctor_rc={p6.returncode}"
    results.insert(5, ("Attack 6: Cross-doc consistency & harness_doctor PASS", ok6, detail6))

    all_ok = True
    for name, passed, detail in results:
        tag = "PASS" if passed else "FAIL"
        print(f"[{tag}] {name} | {detail}")
        if not passed:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
