"""Unified Colab workload offload runner with AST auto-routing, failover, and zero-leak receipts."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import posixpath
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
import zipfile
from typing import Any, Optional

HIGH_TIER_GPUS = frozenset({"L4", "G4", "A100", "H100"})
SUPPORTED_GPUS = ("CPU", "T4", "L4", "G4", "A100", "H100")
XFER_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "colab_xfer.py")

GPU_IMPORT_MARKERS = frozenset(
    {
        "torch",
        "torchvision",
        "torchaudio",
        "transformers",
        "diffusers",
        "accelerate",
        "peft",
        "bitsandbytes",
        "vllm",
        "unsloth",
        "jax",
        "flax",
        "faster_whisper",
        "whisper",
        "comfy",
        "bpy",
        "realesrgan",
        "xformers",
        "triton",
        "cupy",
        "tensorflow",
    }
)
GPU_TEXT_RE = re.compile(
    r"(?:^|\b)(?:" + "|".join(sorted(GPU_IMPORT_MARKERS)) + r"|torch\.cuda|cuda:0)(?:\b|$)"
)
BF16_TEXT_RE = re.compile(r"\b(?:bfloat16|bf16|unsloth|diffusers|FluxPipeline)\b", re.IGNORECASE)

EXCLUDE_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        ".mypy_cache",
        ".pytest_cache",
        "dist",
        "build",
        ".ruff_cache",
    }
)
SENSITIVE_SAFE_EXAMPLES = frozenset({".env.example", ".env.sample", ".env.template"})
SENSITIVE_NAMES = frozenset(
    {
        ".env",
        ".npmrc",
        ".pypirc",
        "id_rsa",
        "id_ed25519",
        "id_ecdsa",
        "credentials.json",
        "token.json",
        "secrets.json",
    }
)
SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".keystore")
SENSITIVE_SUBSTRINGS = ("secret", "credential")


def _is_sensitive_file(filename: str) -> bool:
    low = filename.lower()
    if low in SENSITIVE_SAFE_EXAMPLES:
        return False
    if low in SENSITIVE_NAMES or low.startswith(".env."):
        return True
    if low.endswith(SENSITIVE_SUFFIXES):
        return True
    return any(sub in low for sub in SENSITIVE_SUBSTRINGS)


def _parse_gpu_chain(spec: Optional[str]) -> list[str]:
    if not spec:
        return ["L4", "A100"]
    seen: set[str] = set()
    chain: list[str] = []
    for raw in spec.split(","):
        tier = raw.strip().upper()
        if not tier:
            continue
        if tier not in SUPPORTED_GPUS:
            raise ValueError(
                f"Unsupported GPU/CPU tier '{tier}'. Choose from: {', '.join(SUPPORTED_GPUS)}"
            )
        if tier not in seen:
            seen.add(tier)
            chain.append(tier)
    if not chain:
        raise ValueError("GPU tier chain cannot be empty.")
    return chain


def _detect_workload_route(script_path: str) -> tuple[str, list[str]]:
    """Classify local fast-loop vs Colab GPU workload using AST/regex preflight."""
    try:
        with open(script_path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()
    except OSError:
        return "local", []

    matched: set[str] = set()
    if script_path.lower().endswith(".py"):
        try:
            tree = ast.parse(source, filename=script_path)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top in GPU_IMPORT_MARKERS:
                            matched.add(top)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    if top in GPU_IMPORT_MARKERS:
                        matched.add(top)
                elif isinstance(node, ast.Attribute):
                    if node.attr == "cuda" and isinstance(node.value, ast.Name) and node.value.id == "torch":
                        matched.add("torch.cuda")
            return ("colab" if matched else "local"), sorted(matched)
        except SyntaxError:
            pass

    hits = sorted(set(GPU_TEXT_RE.findall(source)))
    return ("colab" if hits else "local"), hits


def _script_uses_bf16(script_path: str) -> bool:
    try:
        with open(script_path, encoding="utf-8", errors="replace") as fh:
            return bool(BF16_TEXT_RE.search(fh.read()))
    except OSError:
        return False


def _run(
    cmd: list[str],
    *,
    env: Optional[dict[str, str]] = None,
    stdin_text: Optional[str] = None,
    dry_run: bool = False,
    capture: bool = False,
    timeout: Optional[int] = None,
) -> tuple[int, str]:
    if dry_run:
        suffix = " (with stdin)" if stdin_text else ""
        print("[dry-run] " + " ".join(cmd) + suffix)
        return 0, ""
    try:
        if capture:
            proc = subprocess.run(
                cmd,
                env=env,
                input=stdin_text,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            if proc.stdout:
                sys.stdout.write(proc.stdout)
                sys.stdout.flush()
            return proc.returncode, proc.stdout or ""
        proc = subprocess.run(cmd, env=env, input=stdin_text, text=True, timeout=timeout)
        return proc.returncode, ""
    except subprocess.TimeoutExpired:
        print(f"[colab-offload] Command timed out after {timeout}s.", file=sys.stderr, flush=True)
        return 124, ""


def _pack_upload_dir(
    abs_dir: str, zip_path: str, *, dry_run: bool
) -> dict[str, Any]:
    """Deterministically hash & pack directory while pruning caches and secrets."""
    hasher = hashlib.sha256()
    file_count = 0
    total_bytes = 0
    skipped_sensitive = 0
    entries: list[tuple[str, str]] = []

    for root, dirs, files in os.walk(abs_dir):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
        for fname in sorted(files):
            if fname.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(root, fname)
            rel = os.path.relpath(full, abs_dir).replace("\\", "/")
            if _is_sensitive_file(fname):
                skipped_sensitive += 1
                print(
                    f"[colab-offload] Privacy gate skipped sensitive file: {rel}",
                    file=sys.stderr,
                )
                continue
            entries.append((full, rel))

    for full, rel in entries:
        hasher.update(rel.encode("utf-8", errors="replace"))
        hasher.update(b"\x00")
        try:
            with open(full, "rb") as fh:
                while True:
                    chunk = fh.read(65536)
                    if not chunk:
                        break
                    hasher.update(chunk)
                    total_bytes += len(chunk)
            file_count += 1
        except OSError:
            continue

    digest = f"ws_{hasher.hexdigest()[:12]}"
    if not dry_run:
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for full, rel in entries:
                zf.write(full, arcname=rel)

    return {
        "hash": digest,
        "files": file_count,
        "bytes": total_bytes,
        "skipped_sensitive": skipped_sensitive,
    }


def _check_remote_cache(
    session: str, marker_path: str, *, dry_run: bool
) -> bool:
    if dry_run:
        return False
    try:
        from colab_xfer import _ContentsPool

        with _ContentsPool(session) as pool:
            pool.stat_remote(marker_path)
            return True
    except FileNotFoundError:
        return False
    except Exception:
        pass
    code = f"import os\nprint('WS_CACHE_HIT' if os.path.exists({marker_path!r}) else 'WS_CACHE_MISS')\n"
    rc, out = _run(
        ["colab", "exec", "-s", session, "--timeout", "20"],
        stdin_text=code,
        capture=True,
        timeout=25,
    )
    return rc == 0 and "WS_CACHE_HIT" in out


def _upload_item(
    session: str,
    local_path: str,
    *,
    use_existing: bool,
    dry_run: bool,
) -> tuple[int, dict[str, Any]]:
    abs_path = os.path.abspath(local_path)
    base = os.path.basename(abs_path.rstrip("\\/"))

    if os.path.isfile(abs_path):
        if _is_sensitive_file(base):
            print(
                f"[colab-offload] Blocked uploading sensitive file: {local_path}",
                file=sys.stderr,
            )
            return 2, {"hash": None, "cache_hit": False, "bytes_uploaded": 0, "skipped_sensitive": 1}
        size = os.path.getsize(abs_path)
        with open(abs_path, "rb") as fh:
            digest = f"file_{hashlib.sha256(fh.read()).hexdigest()[:12]}"
        remote_dst = f"/content/work/{base}"
        rc, _ = _run(
            [sys.executable, XFER_SCRIPT, "upload", "-w", "4", "-s", session, abs_path, remote_dst],
            dry_run=dry_run,
        )
        return rc, {
            "hash": digest,
            "cache_hit": False,
            "bytes_uploaded": 0 if (dry_run or rc != 0) else size,
            "skipped_sensitive": 0,
        }

    with tempfile.TemporaryDirectory() as td:
        zip_path = os.path.join(td, f"{base}.zip")
        meta = _pack_upload_dir(abs_path, zip_path, dry_run=dry_run)
        marker_path = f"/content/work/.{meta['hash']}_{base}.ok"

        if use_existing and _check_remote_cache(session, marker_path, dry_run=dry_run):
            print(f"[colab-offload] Cache hit ({meta['hash']}) for {base}; skipped upload.")
            return 0, {
                "hash": meta["hash"],
                "cache_hit": True,
                "bytes_uploaded": 0,
                "skipped_sensitive": meta["skipped_sensitive"],
            }

        remote_zip = f"/content/work/{base}.zip"
        rc, _ = _run(
            [sys.executable, XFER_SCRIPT, "upload", "-w", "4", "-s", session, zip_path, remote_zip],
            dry_run=dry_run,
        )
        if rc != 0:
            return rc, {
                "hash": meta["hash"],
                "cache_hit": False,
                "bytes_uploaded": 0,
                "skipped_sensitive": meta["skipped_sensitive"],
            }
        unzip_code = (
            "import os, pathlib, zipfile\n"
            f"os.makedirs('/content/work/{base}', exist_ok=True)\n"
            f"with zipfile.ZipFile({remote_zip!r}) as zf:\n"
            f"    zf.extractall('/content/work/{base}')\n"
            f"pathlib.Path({marker_path!r}).write_text('ok', encoding='utf-8')\n"
        )
        rc, _ = _run(
            ["colab", "exec", "-s", session, "--timeout", "60"],
            stdin_text=unzip_code,
            dry_run=dry_run,
            timeout=75,
        )
        uploaded = 0 if (dry_run or rc != 0) else os.path.getsize(zip_path)
        return rc, {
            "hash": meta["hash"],
            "cache_hit": False,
            "bytes_uploaded": uploaded,
            "skipped_sensitive": meta["skipped_sensitive"],
        }


def _probe_remote_hardware(session: str, *, dry_run: bool) -> dict[str, Any]:
    if dry_run:
        return {"gpu": "dry-run", "vram_mb": None}
    probe_code = (
        "import subprocess\n"
        "try:\n"
        "    out = subprocess.check_output("
        "['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits'], "
        "text=True).strip().splitlines()[0]\n"
        "    print('COLAB_HW=' + out)\n"
        "except Exception:\n"
        "    print('COLAB_HW=CPU,0')\n"
    )
    rc, out = _run(
        ["colab", "exec", "-s", session, "--timeout", "15"],
        stdin_text=probe_code,
        capture=True,
        timeout=25,
    )
    if rc == 0:
        for line in out.splitlines():
            if line.startswith("COLAB_HW="):
                raw = line.split("=", 1)[1].strip()
                parts = [p.strip() for p in raw.split(",", 1)]
                vram = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
                return {"gpu": parts[0] or "unknown", "vram_mb": vram}
    return {"gpu": "unknown", "vram_mb": None}


def _provision_session(
    args: argparse.Namespace,
    session: str,
    gpu_chain: list[str],
    *,
    dry_run: bool,
) -> tuple[int, bool, str, Optional[str]]:
    if args.use_existing:
        return 0, False, "colab-existing", None

    if args.attach:
        attach_bin = shutil.which("colab-attach")
        if attach_bin:
            cmd = [attach_bin, "-s", session, "--wait", str(args.wait)]
        else:
            attach_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "colab_attach.py")
            cmd = [sys.executable, attach_py, "-s", session, "--wait", str(args.wait)]
        if args.attach_gpu:
            cmd.extend(["--gpu", args.attach_gpu])
        rc, _ = _run(cmd, dry_run=dry_run)
        return rc, (rc == 0 and not dry_run), "colab-attach", args.attach_gpu or "attached"

    last_rc = 1
    saw_high_tier_fail = False
    for idx, gpu in enumerate(gpu_chain):
        cmd = ["colab", "new", "-s", session]
        env = os.environ.copy()
        if gpu != "CPU":
            cmd.extend(["--gpu", gpu])
        if gpu in HIGH_TIER_GPUS:
            env["COLAB_CLI_ASSIGN_RETRIES"] = "0"
        rc, _ = _run(cmd, env=env, dry_run=dry_run)
        if rc == 0:
            return 0, (not dry_run), "colab-cli", gpu
        last_rc = rc
        if gpu in HIGH_TIER_GPUS:
            saw_high_tier_fail = True
        if idx + 1 < len(gpu_chain):
            print(
                f"[colab-offload] Tier {gpu} failed (rc={rc}); failing over to {gpu_chain[idx + 1]}...",
                file=sys.stderr,
            )

    if saw_high_tier_fail:
        print(
            "[colab-offload] Tip: if backend returned HTTP 503 (#292), connect GPU in Colab Web UI "
            "and re-run with: --attach -s gpu --wait 60",
            file=sys.stderr,
        )
    return last_rc, False, "colab-cli", gpu_chain[-1]


def _resolve_route(args: argparse.Namespace) -> tuple[str, list[str]]:
    detected_route, markers = _detect_workload_route(args.script)
    if args.route in ("local", "colab"):
        return args.route, markers
    if args.attach or args.use_existing or args.gpu_raw:
        return "colab", markers
    return detected_route, markers


def _emit_receipt(receipt: dict[str, Any], receipt_path: Optional[str]) -> None:
    if receipt_path:
        parent = os.path.dirname(os.path.abspath(receipt_path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(receipt_path, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=2, ensure_ascii=True)
            fh.write("\n")
    print("COLAB_RECEIPT_JSON=" + json.dumps(receipt, ensure_ascii=True, separators=(",", ":")))


def _run_local(
    args: argparse.Namespace,
    job_id: str,
    markers: list[str],
    started: float,
) -> int:
    env = os.environ.copy()
    for kv in args.env:
        if "=" in kv:
            k, v = kv.split("=", 1)
            env[k] = v
    cmd = [sys.executable, args.script]
    timeout = args.timeout if args.timeout > 0 else None
    rc, _ = _run(cmd, env=env, dry_run=args.dry_run, timeout=timeout)
    receipt = {
        "schema": "colab-offload/v2",
        "job_id": job_id,
        "route": "local",
        "detected_markers": markers,
        "requested_tiers": [],
        "backend": "local-python",
        "hardware": {"gpu": "local", "vram_mb": None},
        "sync": {"hashes": [], "cache_hits": 0, "bytes_uploaded": 0, "skipped_sensitive": 0},
        "execution": {
            "exit_code": rc,
            "duration_sec": round(time.monotonic() - started, 2),
            "timed_out": rc == 124,
            "dry_run": args.dry_run,
        },
        "artifacts": [],
        "teardown": {"stopped": False, "zero_leak": True, "orphan_sessions": 0},
    }
    _emit_receipt(receipt, args.receipt)
    return rc


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="colab-offload",
        description="Unified SOTA Colab compute offload runner with AST routing, failover, and zero-leak JSON receipts.",
    )
    parser.add_argument("script", help="Local .py or .ipynb script to run")
    parser.add_argument(
        "--route",
        choices=("auto", "local", "colab"),
        default=None,
        help="Execution route: auto (AST preflight), local, or colab",
    )
    parser.add_argument(
        "--gpu",
        dest="gpu_raw",
        default=None,
        help="GPU/CPU tier or comma-separated failover chain (default: L4,A100; pass T4 explicitly for FP16/audio fallback)",
    )
    parser.add_argument(
        "--allow-t4-bf16",
        action="store_true",
        help="Override the hard block preventing BF16/modern model scripts on T4",
    )
    parser.add_argument(
        "--self-unassign",
        action="store_true",
        help="Wrap remote execution with try/finally runtime.unassign() (incompatible with --download/--keep)",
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
        "--timeout",
        type=int,
        default=1800,
        help="Execution timeout watchdog in seconds (default: 1800; 0 disables)",
    )
    parser.add_argument(
        "--upload",
        action="append",
        default=[],
        help="Local file or directory to upload to /content/work/ (repeatable; secret-safe)",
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
        help="Environment variable KEY=VALUE for execution (repeatable)",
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
        "--receipt",
        default=None,
        help="Optional path to write structured JSON execution receipt",
    )
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep the Colab VM alive after finishing instead of auto-stopping",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned commands and receipt without allocating or touching a VM",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    started = time.monotonic()
    args = _build_parser().parse_args(argv)
    if args.attach and args.use_existing:
        print("[colab-offload] Cannot combine --attach and --use-existing.", file=sys.stderr)
        return 2
    if args.self_unassign and (args.download or args.keep):
        print(
            "[colab-offload] BLOCKED: --self-unassign cannot be combined with --download or --keep "
            "(VM would terminate before downloading artifacts).",
            file=sys.stderr,
        )
        return 2

    if not os.path.isfile(args.script):
        print(f"[colab-offload] Script not found: {args.script}", file=sys.stderr)
        return 2
    for item in args.upload:
        if not os.path.exists(item):
            print(f"[colab-offload] Upload path not found: {item}", file=sys.stderr)
            return 2
        if os.path.isfile(item) and _is_sensitive_file(os.path.basename(os.path.abspath(item))):
            print(f"[colab-offload] Blocked uploading sensitive file: {item}", file=sys.stderr)
            return 2

    try:
        gpu_chain = _parse_gpu_chain(args.gpu_raw)
    except ValueError as exc:
        print(f"[colab-offload] {exc}", file=sys.stderr)
        return 2

    route, markers = _resolve_route(args)
    if (
        route == "colab"
        and not args.attach
        and not args.use_existing
        and "T4" in gpu_chain
        and _script_uses_bf16(args.script)
        and not args.allow_t4_bf16
    ):
        print(
            "[colab-offload] BLOCKED: BF16/modern model script targeting T4 "
            "(2.6 vs 65 TFLOPS on L4 = 25x slower). Use Edge + colab-attach -s gpu "
            "for L4/A100, or pass --allow-t4-bf16.",
            file=sys.stderr,
        )
        return 2
    job_id = f"job-{uuid.uuid4().hex[:8]}"

    if route == "local":
        return _run_local(args, job_id, markers, started)

    session = args.session or f"offload-{uuid.uuid4().hex[:6]}"
    prov_rc, created_or_attached, backend, assigned_tier = _provision_session(
        args, session, gpu_chain, dry_run=args.dry_run
    )
    if prov_rc != 0:
        receipt = {
            "schema": "colab-offload/v2",
            "job_id": job_id,
            "route": "colab",
            "detected_markers": markers,
            "requested_tiers": gpu_chain if not args.attach else [args.attach_gpu or "attached"],
            "backend": backend,
            "hardware": {"gpu": "unprovisioned", "vram_mb": None},
            "sync": {"hashes": [], "cache_hits": 0, "bytes_uploaded": 0, "skipped_sensitive": 0},
            "execution": {
                "exit_code": prov_rc,
                "duration_sec": round(time.monotonic() - started, 2),
                "timed_out": False,
                "dry_run": args.dry_run,
            },
            "artifacts": [],
            "teardown": {"stopped": False, "zero_leak": True, "orphan_sessions": 0},
        }
        _emit_receipt(receipt, args.receipt)
        return prov_rc

    run_rc = 0
    stop_rc = 0
    zero_leak = True
    orphan_sessions = 0
    hardware: dict[str, Any] = {"gpu": assigned_tier or "unknown", "vram_mb": None}
    downloaded_artifacts: list[str] = []
    sync_hashes: list[str] = []
    cache_hits = 0
    bytes_uploaded = 0
    skipped_sensitive = 0

    prev_sigint = signal.getsignal(signal.SIGINT)
    prev_sigterm = signal.getsignal(signal.SIGTERM) if hasattr(signal, "SIGTERM") else None

    def _handle_signal(_signum: int, _frame: Any) -> None:
        raise KeyboardInterrupt("Interrupted by signal")

    signal.signal(signal.SIGINT, _handle_signal)
    if prev_sigterm is not None:
        signal.signal(signal.SIGTERM, _handle_signal)

    try:
        if not args.dry_run:
            hardware = _probe_remote_hardware(session, dry_run=args.dry_run)
            if (
                "T4" in str(hardware.get("gpu") or "").upper()
                and _script_uses_bf16(args.script)
                and not args.allow_t4_bf16
            ):
                print(
                    "[colab-offload] BLOCKED: attached runtime is Tesla T4 while script uses BF16/modern models "
                    "(2.6 vs 65 TFLOPS on L4 = 25x slower). Switch Edge to L4/A100 or pass --allow-t4-bf16.",
                    file=sys.stderr,
                )
                run_rc = 2

        if run_rc == 0 and args.upload:
            mkdir_rc = 0
            if not args.dry_run:
                try:
                    from colab_xfer import _ContentsPool

                    with _ContentsPool(session) as pool:
                        pool.ensure_dir("/content/work")
                except Exception:
                    mkdir_rc, _ = _run(
                        ["colab", "exec", "-s", session, "--timeout", "20"],
                        stdin_text="import os\nos.makedirs('/content/work', exist_ok=True)\n",
                        dry_run=args.dry_run,
                        timeout=25,
                    )
            if mkdir_rc != 0:
                run_rc = mkdir_rc
            else:
                for item in args.upload:
                    up_rc, meta = _upload_item(
                        session,
                        item,
                        use_existing=args.use_existing,
                        dry_run=args.dry_run,
                    )
                    if meta.get("hash"):
                        sync_hashes.append(meta["hash"])
                    if meta.get("cache_hit"):
                        cache_hits += 1
                    bytes_uploaded += int(meta.get("bytes_uploaded", 0))
                    skipped_sensitive += int(meta.get("skipped_sensitive", 0))
                    if up_rc != 0:
                        run_rc = up_rc
                        break

        if run_rc == 0 and args.pip:
            pip_rc, _ = _run(["colab", "install", "-s", session, *args.pip], dry_run=args.dry_run)
            if pip_rc != 0:
                run_rc = pip_rc

        if run_rc == 0:
            exec_cmd = [
                "colab",
                "exec",
                "-s",
                session,
                "--timeout",
                str(args.timeout),
            ]
            stdin_payload: Optional[str] = None
            if args.self_unassign and args.script.lower().endswith(".py"):
                with open(args.script, encoding="utf-8", errors="replace") as fh:
                    src = fh.read()
                bname = os.path.basename(args.script)
                stdin_payload = (
                    "try:\n"
                    f"    exec(compile({src!r}, {bname!r}, 'exec'), {{'__name__': '__main__', '__file__': {bname!r}}})\n"
                    "finally:\n"
                    "    try:\n"
                    "        from google.colab import runtime\n"
                    "        runtime.unassign()\n"
                    "    except Exception:\n"
                    "        pass\n"
                )
            else:
                exec_cmd.extend(["-f", args.script])
            for kv in args.env:
                exec_cmd.extend(["--env", kv])
            exec_timeout = (args.timeout + 60) if args.timeout > 0 else None
            run_rc, _ = _run(exec_cmd, stdin_text=stdin_payload, dry_run=args.dry_run, timeout=exec_timeout)

        if run_rc == 0 and args.download:
            if not args.dry_run:
                os.makedirs(args.out_dir, exist_ok=True)
            for remote_src in args.download:
                name = posixpath.basename(remote_src.rstrip("/")) or "artifact"
                local_dst = os.path.join(args.out_dir, name)
                dl_rc, _ = _run(
                    [sys.executable, XFER_SCRIPT, "download", "-w", "4", "-s", session, remote_src, local_dst],
                    dry_run=args.dry_run,
                )
                if dl_rc != 0:
                    run_rc = dl_rc
                    break
                downloaded_artifacts.append(local_dst)
    except KeyboardInterrupt:
        print("[colab-offload] Interrupted; executing guaranteed zero-leak teardown...", file=sys.stderr)
        run_rc = 130
    finally:
        signal.signal(signal.SIGINT, prev_sigint)
        if prev_sigterm is not None:
            signal.signal(signal.SIGTERM, prev_sigterm)

        stopped = False
        if created_or_attached and not args.keep:
            stop_rc, _ = _run(["colab", "stop", "-s", session], dry_run=args.dry_run)
            stopped = stop_rc == 0
        if not args.dry_run:
            s_rc, s_out = _run(["colab", "sessions"], capture=True)
            _run(["colab", "usage"])
            if args.keep:
                zero_leak = False
            elif s_rc == 0:
                if "No active sessions" in s_out:
                    zero_leak = True
                    orphan_sessions = 0
                else:
                    lines = [ln for ln in s_out.splitlines() if ln.strip() and not ln.startswith("[colab]")]
                    orphan_sessions = len(lines)
                    zero_leak = orphan_sessions == 0
            else:
                zero_leak = False

    final_rc = run_rc if run_rc != 0 else stop_rc
    receipt = {
        "schema": "colab-offload/v2",
        "job_id": job_id,
        "route": "colab",
        "detected_markers": markers,
        "requested_tiers": gpu_chain if not args.attach else [args.attach_gpu or "attached"],
        "backend": backend,
        "hardware": hardware,
        "sync": {
            "hashes": sync_hashes,
            "cache_hits": cache_hits,
            "bytes_uploaded": bytes_uploaded,
            "skipped_sensitive": skipped_sensitive,
        },
        "execution": {
            "exit_code": final_rc,
            "duration_sec": round(time.monotonic() - started, 2),
            "timed_out": final_rc == 124,
            "dry_run": args.dry_run,
        },
        "artifacts": downloaded_artifacts,
        "teardown": {
            "stopped": stopped if not args.dry_run else False,
            "zero_leak": zero_leak,
            "orphan_sessions": orphan_sessions,
        },
    }
    _emit_receipt(receipt, args.receipt)
    return final_rc


if __name__ == "__main__":
    raise SystemExit(main())
