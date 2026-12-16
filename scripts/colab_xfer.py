"""Keep-Alive 2MB parallel chunked file transfer tool for colab-cli with SHA-256 checks."""

from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import posixpath
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Callable, Optional
from urllib.parse import quote
import uuid

CHUNK_SIZE = 2 * 1024 * 1024  # 2 MiB (~2.67 MB base64 JSON PUT/GET)
DEFAULT_WORKERS = 2
MAX_WORKERS = 4
MAX_RETRIES = 5
CONNECT_TIMEOUT = 45.0
READ_TIMEOUT = 300.0
LARGE_ASSET_WARN_BYTES = 50 * 1024 * 1024

_TOKEN_RE = re.compile(r"(colab-runtime-proxy-token=)[^&\s'\"\\)]+")


def _redact_tokens(text: str) -> str:
    return _TOKEN_RE.sub(r"\1REDACTED", text)


def _clamp_workers(workers: int) -> int:
    return max(1, min(MAX_WORKERS, int(workers)))


def _connect_timeout() -> float:
    raw = os.getenv("COLAB_XFER_CONNECT_TIMEOUT", "").strip()
    if raw:
        try:
            val = float(raw)
            if val > 0:
                return val
        except ValueError:
            pass
    return CONNECT_TIMEOUT


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env["COLAB_CLI_REQUEST_TIMEOUT"] = "120"
    return env


def _run_retry(
    cmd: list[str],
    *,
    stdin_text: Optional[str] = None,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    run_env = _env()
    last: Optional[subprocess.CompletedProcess[str]] = None
    for attempt in range(MAX_RETRIES):
        last = subprocess.run(
            cmd,
            env=run_env,
            input=stdin_text,
            text=True,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE,
            errors="replace",
        )
        if last.returncode == 0:
            return last
        if last.stderr:
            print(_redact_tokens(last.stderr.rstrip()), file=sys.stderr)
        if attempt < MAX_RETRIES - 1:
            delay = min(20.0, 2.0 * (2**attempt)) + random.uniform(0.0, 0.5)
            time.sleep(delay)
    assert last is not None
    return last


def _exec_python(session: str, code: str, *, timeout: int = 120, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return _run_retry(
        ["colab", "exec", "-s", session, "--timeout", str(timeout)],
        stdin_text=code,
        capture=capture,
    )


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            buf = fh.read(1024 * 1024)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


class _ContentsPool:
    """Thread-safe Keep-Alive HTTP pool for Colab Jupyter /api/contents/."""

    def __init__(
        self,
        session_name: str,
        *,
        workers: int = DEFAULT_WORKERS,
        session_state: Optional[Any] = None,
        refresh_fn: Optional[Callable[[], Any]] = None,
    ) -> None:
        self.session_name = session_name
        self.workers = _clamp_workers(workers)
        self._lock = threading.Lock()
        self._refresh_fn = refresh_fn

        if session_state is None:
            from colab_cli.common import state

            session_state = state.get_session(session_name)
            if self._refresh_fn is None:
                self._refresh_fn = lambda: state.get_session(session_name)

        self.base_url = session_state.url.rstrip("/")
        self.token = session_state.token
        self.timeout = (_connect_timeout(), READ_TIMEOUT)

        import requests
        from requests.adapters import HTTPAdapter

        self._requests = requests
        self._http = requests.Session()
        adapter = HTTPAdapter(
            pool_connections=self.workers,
            pool_maxsize=max(4, self.workers * 2),
        )
        self._http.mount("https://", adapter)
        self._http.mount("http://", adapter)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "_ContentsPool":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _refresh_credentials(self, failed_token: str) -> bool:
        if self._refresh_fn is None:
            return False
        with self._lock:
            if self.token != failed_token:
                return True
            refreshed = self._refresh_fn()
            if refreshed is None:
                return False
            self.base_url = refreshed.url.rstrip("/")
            self.token = refreshed.token
            return True

    def _request_with_retry(
        self,
        method: str,
        remote_path: str,
        *,
        params: Optional[dict[str, str]] = None,
        json_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        quoted_path = quote(remote_path.strip("/"), safe="/")
        last_err = "unknown error"

        for attempt in range(MAX_RETRIES):
            with self._lock:
                base_url = self.base_url
                token = self.token

            url = f"{base_url}/api/contents/{quoted_path}"
            req_params = {"authuser": "0", "colab-runtime-proxy-token": token}
            if params:
                req_params.update(params)

            try:
                resp = self._http.request(
                    method,
                    url,
                    params=req_params,
                    json=json_data,
                    timeout=self.timeout,
                )
                status = resp.status_code
                if status in (401, 403):
                    last_err = f"HTTP {status} on {method} {remote_path}"
                    if attempt < MAX_RETRIES - 1 and self._refresh_credentials(token):
                        print(
                            f"[colab-xfer] Refreshed runtime proxy token after HTTP {status}; retrying...",
                            file=sys.stderr,
                        )
                        continue
                    resp.raise_for_status()
                if status == 429 or status >= 500:
                    last_err = f"HTTP {status} on {method} {remote_path}"
                    resp.raise_for_status()
                if status == 404:
                    raise FileNotFoundError(f"Remote file not found: {remote_path}")
                resp.raise_for_status()
                if method == "DELETE":
                    return {}
                return resp.json()
            except FileNotFoundError:
                raise
            except (self._requests.RequestException, TimeoutError, OSError) as exc:
                last_err = _redact_tokens(str(exc))
                if attempt < MAX_RETRIES - 1:
                    delay = min(20.0, 2.0 * (2**attempt)) + random.uniform(0.0, 0.5)
                    print(
                        f"[colab-xfer] {method} {remote_path} retry {attempt + 1}/{MAX_RETRIES - 1}: {last_err}",
                        file=sys.stderr,
                    )
                    time.sleep(delay)
                    continue
                break

        raise RuntimeError(f"[colab-xfer] {method} {remote_path} failed after {MAX_RETRIES} attempts: {last_err}")

    def put_bytes(self, remote_path: str, data: bytes) -> dict[str, Any]:
        filename = posixpath.basename(remote_path.rstrip("/")) or "file"
        payload = {
            "name": filename,
            "path": remote_path,
            "type": "file",
            "format": "base64",
            "content": base64.b64encode(data).decode("ascii"),
            "chunk": 1,
        }
        return self._request_with_retry("PUT", remote_path, json_data=payload)

    def get_bytes(self, remote_path: str) -> bytes:
        data = self._request_with_retry("GET", remote_path, params={"content": "1"})
        if data.get("type") == "directory":
            raise IsADirectoryError(f"Cannot download a directory: {remote_path}")
        content = data.get("content", "")
        fmt = data.get("format")
        if fmt == "base64":
            return base64.b64decode(content)
        if fmt == "json":
            return json.dumps(content, indent=2).encode("utf-8")
        return str(content).encode("utf-8")


def _warn_if_large(size: int) -> None:
    if size > LARGE_ASSET_WARN_BYTES:
        print(
            "[colab-xfer] Tip: >50 MB asset; for reusable weights/plates/checkpoints "
            "consider Google Drive (_colab_hub).",
            file=sys.stderr,
        )


def upload_file(
    session: str,
    local_file: str,
    remote_dst: str,
    workers: int = DEFAULT_WORKERS,
    *,
    pool: Optional[_ContentsPool] = None,
    exec_fn: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> int:
    if not os.path.isfile(local_file):
        print(f"[colab-xfer] Local file not found: {local_file}", file=sys.stderr)
        return 2

    run_exec = exec_fn or _exec_python
    size = os.path.getsize(local_file)
    _warn_if_large(size)
    digest = _sha256(local_file)
    parent_dir = posixpath.dirname(remote_dst) or "/content/work"
    worker_count = _clamp_workers(workers)
    owns_pool = pool is None
    active_pool = pool or _ContentsPool(session, workers=worker_count)

    try:
        if size <= CHUNK_SIZE:
            prep = f"import os\nos.makedirs({parent_dir!r}, exist_ok=True)\n"
            if run_exec(session, prep, timeout=60).returncode != 0:
                return 1
            with open(local_file, "rb") as fh:
                data = fh.read()
            active_pool.put_bytes(remote_dst, data)
            verify = (
                "import hashlib\n"
                "h = hashlib.sha256()\n"
                f"with open({remote_dst!r}, 'rb') as fh:\n"
                "    for b in iter(lambda: fh.read(1024 * 1024), b''):\n"
                "        h.update(b)\n"
                f"assert h.hexdigest() == {digest!r}, f'SHA mismatch: {{h.hexdigest()}}'\n"
                f"print('XFER_UPLOAD_OK:', {size})\n"
            )
            return run_exec(session, verify, timeout=60).returncode

        tag = uuid.uuid4().hex[:8]
        remote_dir = f"/content/work/.xfer_up_{tag}"
        prep = (
            "import os\n"
            f"os.makedirs({remote_dir!r}, exist_ok=True)\n"
            f"os.makedirs({parent_dir!r}, exist_ok=True)\n"
        )
        if run_exec(session, prep, timeout=60).returncode != 0:
            return 1

        try:
            chunks: list[tuple[int, int, str]] = []
            offset = 0
            idx = 0
            while offset < size:
                length = min(CHUNK_SIZE, size - offset)
                chunks.append((offset, length, f"{remote_dir}/part_{idx:04d}"))
                offset += length
                idx += 1

            print(
                f"[colab-xfer] Uploading {os.path.basename(local_file)} "
                f"({size / (1024 * 1024):.2f} MB) in {len(chunks)} x 2MB chunks "
                f"(workers={worker_count}, keep-alive)...",
                flush=True,
            )

            def _send_slice(off: int, length: int, rp: str) -> None:
                with open(local_file, "rb") as fh:
                    fh.seek(off)
                    chunk_bytes = fh.read(length)
                active_pool.put_bytes(rp, chunk_bytes)

            with ThreadPoolExecutor(max_workers=worker_count) as executor:
                futs = [executor.submit(_send_slice, off, length, rp) for off, length, rp in chunks]
                for fut in as_completed(futs):
                    fut.result()

            assemble = (
                "import glob, hashlib, os, shutil\n"
                f"parts = sorted(glob.glob({remote_dir!r} + '/part_*'))\n"
                f"with open({remote_dst!r}, 'wb') as out:\n"
                "    for p in parts:\n"
                "        with open(p, 'rb') as fh:\n"
                "            shutil.copyfileobj(fh, out, 1024 * 1024)\n"
                "h = hashlib.sha256()\n"
                f"with open({remote_dst!r}, 'rb') as fh:\n"
                "    for b in iter(lambda: fh.read(1024 * 1024), b''):\n"
                "        h.update(b)\n"
                f"assert h.hexdigest() == {digest!r}, f'SHA mismatch: {{h.hexdigest()}}'\n"
                f"shutil.rmtree({remote_dir!r}, ignore_errors=True)\n"
                f"print('XFER_UPLOAD_OK:', os.path.getsize({remote_dst!r}))\n"
            )
            return run_exec(session, assemble, timeout=120).returncode
        except Exception as exc:
            cleanup = f"import shutil\nshutil.rmtree({remote_dir!r}, ignore_errors=True)\n"
            run_exec(session, cleanup, timeout=30)
            print(f"[colab-xfer] Upload error: {_redact_tokens(str(exc))}", file=sys.stderr)
            return 1
    except Exception as exc:
        print(f"[colab-xfer] Upload error: {_redact_tokens(str(exc))}", file=sys.stderr)
        return 1
    finally:
        if owns_pool:
            active_pool.close()


def download_file(
    session: str,
    remote_src: str,
    local_dst: str,
    workers: int = DEFAULT_WORKERS,
    *,
    pool: Optional[_ContentsPool] = None,
    exec_fn: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> int:
    os.makedirs(os.path.dirname(os.path.abspath(local_dst)), exist_ok=True)
    run_exec = exec_fn or _exec_python
    worker_count = _clamp_workers(workers)
    owns_pool = pool is None
    active_pool = pool or _ContentsPool(session, workers=worker_count)

    try:
        probe_code = (
            "import hashlib, json, os\n"
            f"p = {remote_src!r}\n"
            "h = hashlib.sha256()\n"
            "with open(p, 'rb') as fh:\n"
            "    for b in iter(lambda: fh.read(1024 * 1024), b''):\n"
            "        h.update(b)\n"
            "print('__XFER_META__' + json.dumps({'size': os.path.getsize(p), 'sha256': h.hexdigest()}))\n"
        )
        probe = run_exec(session, probe_code, timeout=120, capture=True)
        if probe.returncode != 0:
            return probe.returncode

        meta = None
        for line in (probe.stdout or "").splitlines():
            if "__XFER_META__" in line:
                meta = json.loads(line.split("__XFER_META__", 1)[1])
                break
        if not meta:
            print(f"[colab-xfer] Could not stat remote file: {remote_src}", file=sys.stderr)
            return 1

        size = int(meta["size"])
        expected_sha = str(meta["sha256"])
        _warn_if_large(size)

        if size <= CHUNK_SIZE:
            data = active_pool.get_bytes(remote_src)
            with open(local_dst, "wb") as out:
                out.write(data)
            if _sha256(local_dst) != expected_sha:
                print(f"[colab-xfer] SHA-256 mismatch on {local_dst}", file=sys.stderr)
                return 1
            print(f"XFER_DOWNLOAD_OK: {size}", flush=True)
            return 0

        tag = uuid.uuid4().hex[:8]
        remote_dir = f"/content/work/.xfer_dl_{tag}"
        split_code = (
            "import json, os\n"
            f"os.makedirs({remote_dir!r}, exist_ok=True)\n"
            "names = []\n"
            f"with open({remote_src!r}, 'rb') as src:\n"
            "    idx = 0\n"
            "    while True:\n"
            f"        buf = src.read({CHUNK_SIZE})\n"
            "        if not buf:\n"
            "            break\n"
            "        name = f'part_{idx:04d}'\n"
            f"        with open(os.path.join({remote_dir!r}, name), 'wb') as out:\n"
            "            out.write(buf)\n"
            "        names.append(name)\n"
            "        idx += 1\n"
            "print('__XFER_PARTS__' + json.dumps(names))\n"
        )
        sp = run_exec(session, split_code, timeout=120, capture=True)
        if sp.returncode != 0:
            return sp.returncode

        part_names: list[str] = []
        for line in (sp.stdout or "").splitlines():
            if "__XFER_PARTS__" in line:
                part_names = json.loads(line.split("__XFER_PARTS__", 1)[1])
                break
        if not part_names:
            return 1

        print(
            f"[colab-xfer] Downloading {posixpath.basename(remote_src)} "
            f"({size / (1024 * 1024):.2f} MB) in {len(part_names)} x 2MB chunks "
            f"(workers={worker_count}, keep-alive)...",
            flush=True,
        )
        try:
            with tempfile.TemporaryDirectory() as td:
                tasks = [(f"{remote_dir}/{n}", os.path.join(td, n)) for n in part_names]

                def _fetch_part(rp: str, lp: str) -> None:
                    chunk_bytes = active_pool.get_bytes(rp)
                    with open(lp, "wb") as out:
                        out.write(chunk_bytes)

                with ThreadPoolExecutor(max_workers=worker_count) as executor:
                    futs = [executor.submit(_fetch_part, rp, lp) for rp, lp in tasks]
                    for fut in as_completed(futs):
                        fut.result()

                with open(local_dst, "wb") as out:
                    for _, lp in tasks:
                        with open(lp, "rb") as fh:
                            shutil.copyfileobj(fh, out, 1024 * 1024)
        finally:
            cleanup = f"import shutil\nshutil.rmtree({remote_dir!r}, ignore_errors=True)\n"
            run_exec(session, cleanup, timeout=30)

        if _sha256(local_dst) != expected_sha:
            print(f"[colab-xfer] SHA-256 mismatch on {local_dst}", file=sys.stderr)
            return 1
        print(f"XFER_DOWNLOAD_OK: {size}", flush=True)
        return 0
    except Exception as exc:
        print(f"[colab-xfer] Download error: {_redact_tokens(str(exc))}", file=sys.stderr)
        return 1
    finally:
        if owns_pool:
            active_pool.close()


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="colab-xfer",
        description="Keep-Alive 2MB chunked Colab transfer tool.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    up = sub.add_parser("upload", help="Upload local file to Colab session")
    up.add_argument("-s", "--session", required=True, help="Colab session name")
    up.add_argument(
        "-w",
        "--workers",
        type=int,
        default=DEFAULT_WORKERS,
        help="Parallel Keep-Alive workers (1..4, default: 2)",
    )
    up.add_argument("local_file", help="Local file path")
    up.add_argument("remote_path", help="Remote path on Colab")

    dl = sub.add_parser("download", help="Download remote file from Colab session")
    dl.add_argument("-s", "--session", required=True, help="Colab session name")
    dl.add_argument(
        "-w",
        "--workers",
        type=int,
        default=DEFAULT_WORKERS,
        help="Parallel Keep-Alive workers (1..4, default: 2)",
    )
    dl.add_argument("remote_path", help="Remote file path on Colab")
    dl.add_argument("local_file", help="Local destination file path")

    args = parser.parse_args(argv)
    if args.cmd == "upload":
        return upload_file(args.session, args.local_file, args.remote_path, workers=args.workers)
    return download_file(args.session, args.remote_path, args.local_file, workers=args.workers)


if __name__ == "__main__":
    raise SystemExit(main())
