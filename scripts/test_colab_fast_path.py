"""Local integration tests for colab_xfer & colab_monitor observability/fast-path (0 CCU)."""

from __future__ import annotations

import base64
import contextlib
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
from typing import Any
from urllib.parse import unquote, urlparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import colab_monitor  # noqa: E402
import colab_xfer  # noqa: E402


def _make_server(
    root_dir: str,
    *,
    allow_files_stream: bool = True,
    stall_files_sec: float = 0.0,
) -> tuple[ThreadingHTTPServer, str]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

        def _local(self, rel_url_path: str) -> str:
            rel = unquote(rel_url_path).strip("/")
            return os.path.join(root_dir, *rel.split("/")) if rel else root_dir

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path.startswith("/files/"):
                if not allow_files_stream:
                    self.send_error(404)
                    return
                lp = self._local(parsed.path[len("/files/"):])
                if not os.path.isfile(lp):
                    self.send_error(404)
                    return
                data = open(lp, "rb").read()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                if stall_files_sec > 0:
                    half = min(len(data), 512 * 1024)
                    self.wfile.write(data[:half])
                    self.wfile.flush()
                    time.sleep(stall_files_sec)
                    try:
                        self.wfile.write(data[half:])
                        self.wfile.flush()
                    except OSError:
                        pass
                    return
                self.wfile.write(data)
                return

            if parsed.path.startswith("/api/contents/"):
                lp = self._local(parsed.path[len("/api/contents/"):])
                if os.path.isdir(lp):
                    body = json.dumps({"type": "directory", "name": os.path.basename(lp)}).encode("utf-8")
                elif os.path.isfile(lp):
                    raw = open(lp, "rb").read()
                    include_content = "content=1" in parsed.query
                    obj: dict[str, Any] = {"type": "file", "name": os.path.basename(lp), "size": len(raw)}
                    if include_content:
                        obj["format"] = "base64"
                        obj["content"] = base64.b64encode(raw).decode("ascii")
                    body = json.dumps(obj).encode("utf-8")
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            self.send_error(404)

        def do_PUT(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if not parsed.path.startswith("/api/contents/"):
                self.send_error(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            req = json.loads(self.rfile.read(length).decode("utf-8"))
            lp = self._local(parsed.path[len("/api/contents/"):])
            if req.get("type") == "directory":
                os.makedirs(lp, exist_ok=True)
                body = json.dumps({"type": "directory", "name": os.path.basename(lp)}).encode("utf-8")
            else:
                os.makedirs(os.path.dirname(lp), exist_ok=True)
                raw = base64.b64decode(req["content"])
                with open(lp, "wb") as fh:
                    fh.write(raw)
                body = json.dumps({"type": "file", "name": os.path.basename(lp), "size": len(raw)}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_DELETE(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/contents/"):
                lp = self._local(parsed.path[len("/api/contents/"):])
                if os.path.isdir(lp):
                    shutil.rmtree(lp, ignore_errors=True)
                elif os.path.isfile(lp):
                    os.remove(lp)
                self.send_response(204)
                self.end_headers()
                return
            self.send_error(404)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def _sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def run_tests() -> int:
    with tempfile.TemporaryDirectory() as td:
        remote_root = os.path.join(td, "remote")
        os.makedirs(remote_root, exist_ok=True)
        srv, base_url = _make_server(remote_root, allow_files_stream=True)
        state = SimpleNamespace(url=base_url, token="tok-local")
        exec_calls: list[str] = []

        def fake_exec(session: str, code: str, *, timeout: int = 30, capture: bool = False) -> subprocess.CompletedProcess[str]:
            exec_calls.append(code)
            ns: dict[str, Any] = {"__name__": "__main__"}
            patched = code.replace("/content/", remote_root.replace("\\", "/") + "/content/")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(patched, "<fake_exec>", "exec"), ns)
            return subprocess.CompletedProcess(["fake"], 0, stdout=buf.getvalue(), stderr="")

        with colab_xfer._ContentsPool("gpu", workers=4, session_state=state) as pool:
            # Test 1: upload_file <= 2MB uses 0 exec calls
            src_small = os.path.join(td, "small.bin")
            open(src_small, "wb").write(os.urandom(512 * 1024))
            rc = colab_xfer.upload_file("gpu", src_small, "/content/work/small.bin", workers=4, pool=pool, exec_fn=fake_exec)
            assert rc == 0 and len(exec_calls) == 0
            assert _sha(src_small) == _sha(os.path.join(remote_root, "content", "work", "small.bin"))
            print("[PASS] Test 1: 512KB upload -> 0 WebSocket calls")

            # Test 2: download_file <= 2MB uses 0 exec calls
            dl_small = os.path.join(td, "dl_small.bin")
            open(os.path.join(remote_root, "content", "work", "tiny.bin"), "wb").write(os.urandom(128 * 1024))
            rc = colab_xfer.download_file("gpu", "/content/work/tiny.bin", dl_small, workers=4, pool=pool, exec_fn=fake_exec)
            assert rc == 0 and len(exec_calls) == 0
            assert _sha(dl_small) == _sha(os.path.join(remote_root, "content", "work", "tiny.bin"))
            print("[PASS] Test 2: 128KB download -> 0 WebSocket calls")

            # Test 3: download_file > 2MB via /files/ stream uses 0 exec calls
            big_remote = os.path.join(remote_root, "content", "work", "big.mp4")
            open(big_remote, "wb").write(os.urandom(4500 * 1024))
            dl_big = os.path.join(td, "dl_big.mp4")
            rc = colab_xfer.download_file("gpu", "/content/work/big.mp4", dl_big, workers=4, pool=pool, exec_fn=fake_exec)
            assert rc == 0 and len(exec_calls) == 0
            assert _sha(dl_big) == _sha(big_remote)
            print("[PASS] Test 3: 4.5MB /files/ binary stream download -> 0 WebSocket calls")

            # Test 6: Live upload & download transfer telemetry callbacks
            ul_events: list[dict[str, Any]] = []
            dl_events: list[dict[str, Any]] = []
            src_big = os.path.join(td, "src_big.mp4")
            open(src_big, "wb").write(os.urandom(4500 * 1024))
            rc = colab_xfer.upload_file(
                "gpu",
                src_big,
                "/content/work/up_big.mp4",
                workers=4,
                pool=pool,
                exec_fn=fake_exec,
                progress_cb=ul_events.append,
            )
            assert rc == 0 and len(ul_events) >= 3 and ul_events[-1]["percent"] == 100.0
            assert ul_events[-1]["chunks_done"] == ul_events[-1]["chunks_total"] == 3
            dl_big2 = os.path.join(td, "dl_big2.mp4")
            rc = colab_xfer.download_file(
                "gpu",
                "/content/work/up_big.mp4",
                dl_big2,
                workers=4,
                pool=pool,
                exec_fn=fake_exec,
                progress_cb=dl_events.append,
            )
            assert rc == 0 and len(dl_events) >= 2 and dl_events[-1]["percent"] == 100.0 and dl_events[-1]["speed_mbps"] > 0
            print(f"[PASS] Test 6: Live transfer telemetry (UL events={len(ul_events)}, DL events={len(dl_events)}, {dl_events[-1]['speed_mbps']} MB/s)")

        srv.shutdown()

        # Test 4: fallback when /files/ returns 404 still downloads 4.5MB cleanly via chunks
        srv404, base404 = _make_server(remote_root, allow_files_stream=False)
        state404 = SimpleNamespace(url=base404, token="tok-local")
        exec_calls.clear()
        with colab_xfer._ContentsPool("gpu", workers=4, session_state=state404) as pool404:
            dl_fb = os.path.join(td, "dl_fb.mp4")
            rc = colab_xfer.download_file("gpu", "/content/work/big.mp4", dl_fb, workers=4, pool=pool404, exec_fn=fake_exec)
            assert rc == 0 and len(exec_calls) >= 2
            assert _sha(dl_fb) == _sha(os.path.join(remote_root, "content", "work", "big.mp4"))
            print(f"[PASS] Test 4: 4.5MB 404 fallback chunk download succeeded ({len(exec_calls)} fast exec calls)")
        srv404.shutdown()

        # Test 7: Stalled /files/ stream triggers STREAM_STALLED anomaly & automatic chunked fallback
        srv_stall, base_stall = _make_server(remote_root, allow_files_stream=True, stall_files_sec=2.2)
        state_stall = SimpleNamespace(url=base_stall, token="tok-local")
        anomalies: list[tuple[str, str]] = []
        exec_calls.clear()
        with colab_xfer._ContentsPool("gpu", workers=4, session_state=state_stall) as pool_stall:
            dl_stall = os.path.join(td, "dl_stall.mp4")
            t0 = time.monotonic()
            rc = colab_xfer.download_file(
                "gpu",
                "/content/work/big.mp4",
                dl_stall,
                workers=4,
                pool=pool_stall,
                exec_fn=fake_exec,
                anomaly_cb=lambda c, d: anomalies.append((c, d)),
                stream_stall_sec=0.7,
            )
            dt = time.monotonic() - t0
            assert rc == 0 and any(c == "STREAM_STALLED" for c, _ in anomalies), f"Test 7 failed rc={rc} anomalies={anomalies}"
            assert _sha(dl_stall) == _sha(os.path.join(remote_root, "content", "work", "big.mp4"))
            print(f"[PASS] Test 7: Stalled /files/ stream triggered STREAM_STALLED -> auto chunked recovery in {dt:.2f}s")
        srv_stall.shutdown()

        # Test 8: Remote PID liveness probe distinguishes ALIVE vs DEAD (silent OOM detection)
        def fake_pid_exec(session: str, code: str, *, timeout: int = 12, capture: bool = False) -> subprocess.CompletedProcess[str]:
            out = "PID_ALIVE\n" if "10014" in code else "PID_DEAD\n"
            return subprocess.CompletedProcess(["fake"], 0, stdout=out, stderr="")

        alive_flag, alive_note = colab_monitor._probe_remote_pid_alive("gpu", 10014, exec_fn=fake_pid_exec)
        dead_flag, dead_note = colab_monitor._probe_remote_pid_alive("gpu", 99999, exec_fn=fake_pid_exec)
        assert alive_flag is True and alive_note == "PID_ALIVE"
        assert dead_flag is False and dead_note == "PID_DEAD"
        print("[PASS] Test 8: Remote PID liveness probe accurately detected PID_ALIVE vs PID_DEAD")

        # Test 5: _run_retry OS timeout watchdog aborts sleeping command promptly
        t0 = time.monotonic()
        res = colab_xfer._run_retry(
            [sys.executable, "-c", "import time; time.sleep(20)"],
            os_timeout=1,
        )
        elapsed = time.monotonic() - t0
        assert res.returncode == 124 and elapsed < 15.0, f"Test 5 failed rc={res.returncode} elapsed={elapsed:.1f}s"
        print(f"[PASS] Test 5: _run_retry OS timeout aborted sleeping process across retries in {elapsed:.1f}s")

    print("ALL 8 TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_tests())
