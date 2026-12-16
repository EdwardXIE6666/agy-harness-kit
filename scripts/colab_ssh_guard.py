"""Fail-closed SSH ProxyCommand guard preventing stray CPU VM creation."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
from typing import Any


def _load_sessions(config_path: str) -> dict[str, dict[str, Any]]:
    if not os.path.isfile(config_path):
        return {}
    try:
        with open(config_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    if isinstance(data, dict):
        if "sessions" in data and isinstance(data["sessions"], dict):
            return {k: v for k, v in data["sessions"].items() if isinstance(v, dict)}
        return {k: v for k, v in data.items() if isinstance(v, dict)}
    if isinstance(data, list):
        return {
            str(item["name"]): item
            for item in data
            if isinstance(item, dict) and item.get("name")
        }
    return {}


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if "--" in raw:
        idx = raw.index("--")
        guard_argv = raw[:idx]
        fwd_argv = raw[idx + 1 :]
    else:
        guard_argv = raw
        fwd_argv = []

    parser = argparse.ArgumentParser(
        prog="colab-ssh-guard",
        description="Require an attached GPU session before opening colab ssh --proxy-mode.",
    )
    parser.add_argument("-s", "--session", default="gpu", help="Expected attached session name")
    parser.add_argument("--config", default=None, help="Optional sessions.json path")
    parser.add_argument(
        "--allow-cpu",
        action="store_true",
        help="Allow CPU sessions instead of requiring a GPU",
    )
    args, unknown = parser.parse_known_args(guard_argv)
    if not fwd_argv:
        fwd_argv = unknown

    config_path = os.path.expanduser(args.config or "~/.config/colab-cli/sessions.json")
    sessions = _load_sessions(config_path)
    sess = sessions.get(args.session)
    if not sess:
        print(
            f"[colab-ssh-guard] BLOCKED: session '{args.session}' is not attached. "
            f"Connect L4/A100 in Edge and run: colab-attach -s {args.session}",
            file=sys.stderr,
        )
        return 1

    accel = str(sess.get("accelerator") or "NONE").strip().upper()
    variant = str(sess.get("variant") or "DEFAULT").strip().upper()
    if not args.allow_cpu and accel in ("NONE", "CPU", "") and variant != "GPU":
        print(
            f"[colab-ssh-guard] BLOCKED: session '{args.session}' is CPU-only "
            f"(accelerator={accel}; pass --allow-cpu to override).",
            file=sys.stderr,
        )
        return 1

    colab_exe = shutil.which("colab") or str(pathlib.Path.home() / ".local" / "bin" / ("colab.exe" if sys.platform == "win32" else "colab"))
    cmd = [colab_exe]
    if args.config:
        cmd.extend(["--config", args.config])
    cmd.extend(["ssh", "--proxy-mode"])
    if not any(tok in ("-s", "--session") for tok in fwd_argv):
        cmd.extend(["-s", args.session])
    cmd.extend(fwd_argv)
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    raise SystemExit(main())
