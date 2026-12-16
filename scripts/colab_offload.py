"""Unified Colab workload offload runner with guaranteed VM cleanup."""

from __future__ import annotations

import argparse
import os
import posixpath
import shutil
import subprocess
import sys
import tempfile
import uuid
from typing import Optional

HIGH_TIER_GPUS = frozenset({"L4", "G4", "A100", "H100"})
SUPPORTED_GPUS = ("CPU", "T4", "L4", "G4", "A100", "H100")


def _run(
    cmd: list[str],
    *,
    env: Optional[dict[str, str]] = None,
    stdin_text: Optional[str] = None,
    dry_run: bool = False,
) -> int:
    if dry_run:
        suffix = " (with stdin)" if stdin_text else ""
        print("[dry-run] " + " ".join(cmd) + suffix)
        return 0
    proc = subprocess.run(cmd, env=env, input=stdin_text, text=True)
    return proc.returncode


def _upload_item(session: str, local_path: str, *, dry_run: bool) -> int:
    abs_path = os.path.abspath(local_path)
    base = os.path.basename(abs_path.rstrip("\\/"))
    if os.path.isfile(abs_path):
        remote_dst = f"/content/work/{base}"
        return _run(["colab", "upload", "-s", session, abs_path, remote_dst], dry_run=dry_run)

    with tempfile.TemporaryDirectory() as td:
        archive_base = os.path.join(td, base)
        if dry_run:
            zip_path = archive_base + ".zip"
        else:
            zip_path = shutil.make_archive(archive_base, "zip", abs_path)
        remote_zip = f"/content/work/{base}.zip"
        rc = _run(["colab", "upload", "-s", session, zip_path, remote_zip], dry_run=dry_run)
        if rc != 0:
            return rc
        unzip_code = (
            "import os, zipfile\n"
            f"os.makedirs('/content/work/{base}', exist_ok=True)\n"
            f"with zipfile.ZipFile({remote_zip!r}) as zf:\n"
            f"    zf.extractall('/content/work/{base}')\n"
        )
        return _run(
            ["colab", "exec", "-s", session, "--timeout", "0"],
            stdin_text=unzip_code,
            dry_run=dry_run,
        )


def _provision_session(args: argparse.Namespace, session: str, *, dry_run: bool) -> tuple[int, bool]:
    if args.use_existing:
        return 0, False

    if args.attach:
        attach_bin = shutil.which("colab-attach")
        if attach_bin:
            cmd = [attach_bin, "-s", session, "--wait", str(args.wait)]
        else:
            attach_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "colab_attach.py")
            cmd = [sys.executable, attach_py, "-s", session, "--wait", str(args.wait)]
        if args.attach_gpu:
            cmd.extend(["--gpu", args.attach_gpu])
        rc = _run(cmd, dry_run=dry_run)
        return rc, (rc == 0 and not dry_run)

    gpu = args.gpu.upper()
    cmd = ["colab", "new", "-s", session]
    env = os.environ.copy()
    if gpu != "CPU":
        cmd.extend(["--gpu", gpu])
    if gpu in HIGH_TIER_GPUS:
        env["COLAB_CLI_ASSIGN_RETRIES"] = "0"
    rc = _run(cmd, env=env, dry_run=dry_run)
    if rc != 0 and gpu in HIGH_TIER_GPUS:
        print(
            "[colab-offload] Tip: if backend returned HTTP 503 (#292), connect "
            f"{gpu} in Colab Web UI and re-run with: --attach -s gpu --wait 60",
            file=sys.stderr,
        )
    return rc, (rc == 0 and not dry_run)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="colab-offload",
        description="Run a local heavy script on Colab with upload, download, and guaranteed cleanup.",
    )
    parser.add_argument("script", help="Local .py or .ipynb script to run on Colab")
    parser.add_argument(
        "--gpu",
        default="T4",
        choices=SUPPORTED_GPUS,
        type=str.upper,
        help="GPU/CPU tier for fresh CLI session (default: T4)",
    )
    parser.add_argument(
        "--attach",
        action="store_true",
        help="Attach to an active Colab Web UI runtime via colab-attach (zero-503 path)",
    )
    parser.add_argument("--attach-gpu", help="Optional GPU filter passed to colab-attach")
    parser.add_argument(
        "--use-existing",
        action="store_true",
        help="Reuse an existing local colab session without creating or stopping it",
    )
    parser.add_argument("-s", "--session", help="Session name (default: offload-<6hex>)")
    parser.add_argument(
        "--wait", type=int, default=60, help="Wait seconds for --attach (default: 60)"
    )
    parser.add_argument(
        "--upload",
        action="append",
        default=[],
        help="Local file or directory to upload to /content/work/ (repeatable)",
    )
    parser.add_argument(
        "--pip",
        action="append",
        default=[],
        help="Python package to install on Colab via colab install (repeatable)",
    )
    parser.add_argument(
        "--env",
        action="append",
        default=[],
        help="Environment variable KEY=VALUE for colab exec (repeatable)",
    )
    parser.add_argument(
        "--download",
        action="append",
        default=[],
        help="Remote file path on Colab to download after execution (repeatable)",
    )
    parser.add_argument(
        "--out-dir",
        default=".",
        help="Local directory for --download files (default: current directory)",
    )
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep the Colab VM alive after finishing instead of auto-stopping",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned commands without allocating or touching a VM",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.attach and args.use_existing:
        print("[colab-offload] Cannot combine --attach and --use-existing.", file=sys.stderr)
        return 2

    if not os.path.isfile(args.script):
        print(f"[colab-offload] Script not found: {args.script}", file=sys.stderr)
        return 2
    for item in args.upload:
        if not os.path.exists(item):
            print(f"[colab-offload] Upload path not found: {item}", file=sys.stderr)
            return 2

    session = args.session or f"offload-{uuid.uuid4().hex[:6]}"
    prov_rc, created_or_attached = _provision_session(args, session, dry_run=args.dry_run)
    if prov_rc != 0:
        return prov_rc

    run_rc = 0
    stop_rc = 0
    try:
        if args.upload:
            mkdir_rc = _run(
                ["colab", "exec", "-s", session, "--timeout", "0"],
                stdin_text="import os\nos.makedirs('/content/work', exist_ok=True)\n",
                dry_run=args.dry_run,
            )
            if mkdir_rc != 0:
                run_rc = mkdir_rc
            else:
                for item in args.upload:
                    up_rc = _upload_item(session, item, dry_run=args.dry_run)
                    if up_rc != 0:
                        run_rc = up_rc
                        break

        if run_rc == 0 and args.pip:
            pip_rc = _run(["colab", "install", "-s", session, *args.pip], dry_run=args.dry_run)
            if pip_rc != 0:
                run_rc = pip_rc

        if run_rc == 0:
            exec_cmd = ["colab", "exec", "-s", session, "-f", args.script, "--timeout", "0"]
            for kv in args.env:
                exec_cmd.extend(["--env", kv])
            run_rc = _run(exec_cmd, dry_run=args.dry_run)

        if run_rc == 0 and args.download:
            if not args.dry_run:
                os.makedirs(args.out_dir, exist_ok=True)
            for remote_src in args.download:
                name = posixpath.basename(remote_src.rstrip("/")) or "artifact"
                local_dst = os.path.join(args.out_dir, name)
                dl_rc = _run(
                    ["colab", "download", "-s", session, remote_src, local_dst],
                    dry_run=args.dry_run,
                )
                if dl_rc != 0:
                    run_rc = dl_rc
                    break
    finally:
        if created_or_attached and not args.keep:
            stop_rc = _run(["colab", "stop", "-s", session], dry_run=args.dry_run)
        if not args.dry_run:
            _run(["colab", "sessions"])
            _run(["colab", "usage"])

    if run_rc != 0:
        return run_rc
    return stop_rc


if __name__ == "__main__":
    raise SystemExit(main())
