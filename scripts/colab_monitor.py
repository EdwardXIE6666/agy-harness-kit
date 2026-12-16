"""Full-lifecycle Colab monitor: live transfer + compute telemetry, 2-tier watchdog & dashboard."""

from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import posixpath
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Callable, Optional

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from colab_offload import _pack_upload_dir  # noqa: E402
from colab_xfer import _ContentsPool, download_file, upload_file  # noqa: E402

PROGRESS_REMOTE = "/content/work/live_progress.json"
LOG_REMOTE = "/content/work/live_job.log"
JOB_REMOTE = "/content/work/_live_job.py"

DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AGY Colab Live Monitor</title>
<style>
  :root { --bg:#06070A; --card:#111420; --border:#283046; --text:#F8FAFC; --muted:#94A3B8; --cyan:#38BDF8; --indigo:#818CF8; --ok:#10B981; --err:#F43F5E; --warn:#F59E0B; }
  * { box-sizing:border-box; }
  body { margin:0; padding:28px 22px; background:radial-gradient(ellipse 80% 50% at 20% 0%, rgba(56,189,248,0.14), transparent), var(--bg); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif; }
  .wrap { max-width:1000px; margin:0 auto; }
  .top { display:flex; justify-content:space-between; align-items:center; gap:16px; margin-bottom:16px; flex-wrap:wrap; }
  .title { font-size:24px; font-weight:800; letter-spacing:-0.02em; }
  .sub { color:var(--muted); font-family:ui-monospace,Consolas,monospace; font-size:13px; margin-top:4px; }
  .pill { padding:7px 14px; border-radius:999px; font-family:ui-monospace,Consolas,monospace; font-size:13px; font-weight:800; border:1px solid var(--border); background:#0F172A; color:var(--cyan); }
  .pill.done { color:#34D399; border-color:var(--ok); background:rgba(16,185,129,0.14); }
  .pill.warning,.pill.retrying { color:#FBBF24; border-color:var(--warn); background:rgba(245,158,11,0.14); }
  .pill.failed,.pill.stalled,.pill.anomaly,.pill.dead { color:#FB7185; border-color:var(--err); background:rgba(244,63,94,0.14); }
  .steps { display:grid; grid-template-columns:repeat(5,1fr); gap:8px; margin-bottom:16px; }
  .step { padding:10px 12px; border-radius:10px; border:1px solid var(--border); background:#0B0E17; font-family:ui-monospace,Consolas,monospace; font-size:12px; font-weight:700; color:var(--muted); text-align:center; }
  .step.active { border-color:var(--cyan); color:var(--cyan); background:rgba(56,189,248,0.12); box-shadow:0 0 18px rgba(56,189,248,0.16); }
  .step.passed { border-color:rgba(16,185,129,0.5); color:#34D399; background:rgba(16,185,129,0.08); }
  .banner { display:none; padding:12px 16px; border-radius:12px; margin-bottom:16px; font-family:ui-monospace,Consolas,monospace; font-size:13px; border:1px solid var(--warn); background:rgba(245,158,11,0.10); color:#FDE68A; }
  .banner.err { border-color:var(--err); background:rgba(244,63,94,0.12); color:#FECDD3; }
  .card { background:linear-gradient(180deg, rgba(22,27,43,0.94), rgba(11,14,24,0.97)); border:1px solid var(--border); border-radius:18px; padding:22px; box-shadow:0 24px 60px rgba(0,0,0,0.55); margin-bottom:16px; }
  .pctRow { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; }
  .pct { font-size:44px; font-weight:900; font-family:ui-monospace,Consolas,monospace; color:var(--cyan); }
  .stage { font-size:16px; font-weight:600; color:var(--text); }
  .barBg { height:14px; border-radius:999px; background:rgba(148,163,184,0.12); overflow:hidden; }
  .barFill { height:100%; width:0%; border-radius:999px; background:linear-gradient(90deg,#0284C7,#38BDF8,#818CF8); transition:width 0.25s ease; }
  .xferFill { height:100%; width:0%; border-radius:999px; background:linear-gradient(90deg,#10B981,#38BDF8); transition:width 0.2s ease; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin-bottom:16px; }
  .stat { background:rgba(15,20,34,0.88); border:1px solid var(--border); border-radius:14px; padding:14px; }
  .k { color:var(--muted); font-size:11px; font-family:ui-monospace,Consolas,monospace; text-transform:uppercase; }
  .v { color:var(--text); font-size:20px; font-weight:800; font-family:ui-monospace,Consolas,monospace; margin-top:5px; }
  .log { background:#090A0F; border:1px solid var(--border); border-radius:14px; padding:14px; font-family:ui-monospace,Consolas,monospace; font-size:12px; line-height:1.55; color:#CBD5E1; height:290px; overflow:auto; white-space:pre-wrap; }
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <div class="title" id="jobTitle">Colab Live Monitor</div>
      <div class="sub" id="sessionInfo">Connecting...</div>
    </div>
    <div class="pill" id="statusPill">STARTING</div>
  </div>
  <div class="steps" id="stepper">
    <div class="step" data-p="upload">1. UPLOAD</div>
    <div class="step" data-p="launch">2. LAUNCH</div>
    <div class="step" data-p="compute">3. COMPUTE</div>
    <div class="step" data-p="download">4. DOWNLOAD</div>
    <div class="step" data-p="done">5. DONE</div>
  </div>
  <div class="banner" id="anomalyBanner"></div>
  <div class="card">
    <div class="pctRow">
      <div class="stage" id="stageText">Initializing...</div>
      <div class="pct" id="pctText">0.0%</div>
    </div>
    <div class="barBg"><div class="barFill" id="barFill"></div></div>
  </div>
  <div class="card" id="xferCard">
    <div class="pctRow" style="margin-bottom:8px;">
      <div class="stage" id="xferTitle" style="font-size:14px;">Data Transfer: idle</div>
      <div class="sub" id="xferStats">--</div>
    </div>
    <div class="barBg" style="height:10px;"><div class="xferFill" id="xferFill"></div></div>
  </div>
  <div class="grid">
    <div class="stat"><div class="k">Frames</div><div class="v" id="framesText">--</div></div>
    <div class="stat"><div class="k">GPU / Util</div><div class="v" id="gpuText">--</div></div>
    <div class="stat"><div class="k">VRAM</div><div class="v" id="vramText">--</div></div>
    <div class="stat"><div class="k">Elapsed / ETA</div><div class="v" id="timeText">0s / --</div></div>
  </div>
  <div class="log" id="logBox">Waiting for live telemetry...</div>
</div>
<script>
const ORDER = ['upload','launch','compute','download','done'];
const fmt = s => s == null ? '--' : (s < 60 ? `${Math.round(s)}s` : `${Math.floor(s/60)}m ${Math.round(s%60)}s`);
const mb = b => (Number(b || 0) / (1024 * 1024)).toFixed(2);
async function tick() {
  try {
    const r = await fetch('/api/status', {cache: 'no-store'});
    const d = await r.json();
    document.getElementById('jobTitle').textContent = `AGY Colab Live · ${d.job || 'job'}`;
    document.getElementById('sessionInfo').textContent = `Session: ${d.session} | PID: ${d.pid ?? '--'} | Health: ${(d.health || 'healthy').toUpperCase()} | Heartbeat: ${d.heartbeat_age_sec ?? 0}s`;
    const pill = document.getElementById('statusPill');
    pill.textContent = `${(d.status || 'starting').toUpperCase()} (${(d.health || 'healthy').toUpperCase()})`;
    pill.className = 'pill ' + (d.health && d.health !== 'healthy' ? d.health : (d.status || ''));

    const curIdx = ORDER.indexOf(d.phase || 'upload');
    document.querySelectorAll('#stepper .step').forEach((el, idx) => {
      el.className = 'step' + (d.phase === 'done' || idx < curIdx ? ' passed' : (idx === curIdx ? ' active' : ''));
    });

    const pct = Math.max(0, Math.min(100, Number(d.percent || 0)));
    document.getElementById('pctText').textContent = `${pct.toFixed(1)}%`;
    document.getElementById('barFill').style.width = `${pct}%`;
    document.getElementById('stageText').textContent = d.stage || d.status || '';

    const xf = d.transfer || {};
    if (xf.file) {
      const dir = xf.direction === 'upload' ? 'UL' : 'DL';
      document.getElementById('xferTitle').textContent = `${dir}: ${xf.file} (chunks ${xf.chunks_done ?? 0}/${xf.chunks_total ?? 1})`;
      document.getElementById('xferStats').textContent = `${mb(xf.bytes_done)} / ${mb(xf.bytes_total)} MB (${Number(xf.percent || 0).toFixed(1)}%) · ${Number(xf.speed_mbps || 0).toFixed(2)} MB/s · ETA ${fmt(xf.eta_sec)}`;
      document.getElementById('xferFill').style.width = `${Math.max(0, Math.min(100, Number(xf.percent || 0)))}%`;
    }

    const banner = document.getElementById('anomalyBanner');
    const anoms = Array.isArray(d.anomalies) ? d.anomalies : [];
    if (d.error || anoms.length) {
      const last = anoms[anoms.length - 1];
      banner.style.display = 'block';
      banner.className = 'banner' + (d.status === 'failed' || d.status === 'stalled' ? ' err' : '');
      banner.textContent = d.error ? `[ALERT] ${d.error}` : `[${last.code}] ${last.detail} -> Action: ${last.action}`;
    } else {
      banner.style.display = 'none';
    }

    document.getElementById('framesText').textContent = d.total_frames ? `${d.frame ?? 0} / ${d.total_frames}` : '--';
    document.getElementById('gpuText').textContent = d.gpu ? `${d.gpu}${d.gpu_util_pct != null ? ' · ' + d.gpu_util_pct + '%' : ''}` : '--';
    document.getElementById('vramText').textContent = d.vram_total_mb ? `${d.vram_used_mb ?? 0} / ${d.vram_total_mb} MB` : '--';
    document.getElementById('timeText').textContent = `${fmt(d.local_elapsed_sec)} / ${fmt(d.eta_sec)}`;

    const box = document.getElementById('logBox');
    const lines = Array.isArray(d.tail) ? [...d.tail] : [];
    if (d.error) lines.push('[ERROR] ' + d.error);
    if (lines.length) { box.textContent = lines.join('\\n'); box.scrollTop = box.scrollHeight; }
  } catch (e) {}
}
tick();
setInterval(tick, 1000);
</script>
</body>
</html>
"""


def _exec_timeout(
    session: str,
    code: str,
    *,
    exec_sec: int = 20,
    os_sec: int = 28,
    retries: int = 3,
    anomaly_cb: Optional[Callable[[str, str], None]] = None,
) -> tuple[int, str]:
    last_rc, last_out = 1, ""
    for attempt in range(1, retries + 1):
        try:
            proc = subprocess.run(
                ["colab", "exec", "-s", session, "--timeout", str(exec_sec)],
                input=code,
                text=True,
                capture_output=True,
                errors="replace",
                timeout=os_sec,
            )
            last_rc = proc.returncode
            last_out = (proc.stdout or "") + (proc.stderr or "")
            if last_rc == 0:
                return last_rc, last_out
        except subprocess.TimeoutExpired:
            last_rc = 124
            last_out = f"colab exec OS timeout after {os_sec}s"
        if attempt < retries:
            msg = f"colab exec attempt {attempt}/{retries} failed (rc={last_rc}); retrying"
            print(f"[COLAB_ANOMALY] code=CONTROL_RPC_RETRY detail={msg} action=RETRY", flush=True)
            if anomaly_cb:
                anomaly_cb("CONTROL_RPC_RETRY", msg)
            time.sleep(1.0 * attempt)
    return last_rc, last_out


def _probe_remote_pid_alive(
    session: str,
    pid: int,
    *,
    exec_fn: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> tuple[bool, str]:
    """Check whether a detached remote PID is still alive (detects silent OOM/SIGKILL)."""
    code = (
        "import os\n"
        f"pid = {int(pid)}\n"
        "if os.path.isdir('/proc'):\n"
        "    print('PID_ALIVE' if os.path.exists(f'/proc/{pid}') else 'PID_DEAD', flush=True)\n"
        "else:\n"
        "    try:\n"
        "        os.kill(pid, 0)\n"
        "        print('PID_ALIVE', flush=True)\n"
        "    except PermissionError:\n"
        "        print('PID_ALIVE', flush=True)\n"
        "    except (ProcessLookupError, OSError):\n"
        "        print('PID_DEAD', flush=True)\n"
    )
    if exec_fn is not None:
        res = exec_fn(session, code, timeout=12, capture=True)
        rc, out = res.returncode, (res.stdout or "") + (res.stderr or "")
    else:
        rc, out = _exec_timeout(session, code, exec_sec=10, os_sec=16, retries=2)
    if rc != 0:
        return True, f"probe_inconclusive ({out.strip()[:80]})"
    if "PID_DEAD" in out:
        return False, "PID_DEAD"
    if "PID_ALIVE" in out:
        return True, "PID_ALIVE"
    return True, "probe_unknown"


def _write_status_file(path: Optional[str], data: dict[str, Any]) -> None:
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=True)
    os.replace(tmp, path)


def _start_dashboard(port: int, state: dict[str, Any], lock: threading.Lock, started_at: float) -> tuple[ThreadingHTTPServer, int]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def do_GET(self) -> None:  # noqa: N802
            if self.path.startswith("/api/status"):
                with lock:
                    snap = dict(state)
                snap["local_elapsed_sec"] = round(time.monotonic() - started_at, 1)
                if snap.get("last_remote_wall"):
                    snap["heartbeat_age_sec"] = round(time.monotonic() - snap["last_remote_wall"], 1)
                payload = json.dumps(snap, ensure_ascii=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            body = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    try:
        srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    actual_port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, actual_port


def _upload_dirs_and_script(
    session: str,
    pool: _ContentsPool,
    uploads: list[str],
    script_path: str,
    progress_cb: Callable[[dict[str, Any]], None],
    anomaly_cb: Callable[[str, str], None],
) -> list[tuple[str, str, str]]:
    pool.ensure_dir("/content/work")
    pending_unzips: list[tuple[str, str, str]] = []

    for item in uploads:
        abs_path = os.path.abspath(item)
        base = os.path.basename(abs_path.rstrip("\\/"))
        if os.path.isfile(abs_path):
            rc = upload_file(
                session,
                abs_path,
                f"/content/work/{base}",
                workers=4,
                pool=pool,
                progress_cb=progress_cb,
                anomaly_cb=anomaly_cb,
            )
            if rc != 0:
                raise RuntimeError(f"Upload failed for {abs_path}")
            continue

        with tempfile.TemporaryDirectory() as td:
            zip_path = os.path.join(td, f"{base}.zip")
            meta = _pack_upload_dir(abs_path, zip_path, dry_run=False)
            marker = f"/content/work/.{meta['hash']}_{base}.ok"
            cache_hit = False
            try:
                if pool.get_bytes(marker).strip() == b"ok":
                    cache_hit = True
            except Exception:
                cache_hit = False

            if cache_hit:
                print(f"[COLAB_EVENT] phase=upload status=cache_hit hash={meta['hash']} target={base}", flush=True)
                continue

            remote_zip = f"/content/work/{base}.zip"
            rc = upload_file(
                session,
                zip_path,
                remote_zip,
                workers=4,
                pool=pool,
                progress_cb=progress_cb,
                anomaly_cb=anomaly_cb,
            )
            if rc != 0:
                raise RuntimeError(f"Zip upload failed for {base}")
            pending_unzips.append((remote_zip, f"/content/work/{base}", marker))

    with open(script_path, "rb") as fh:
        pool.put_bytes(JOB_REMOTE, fh.read())
    return pending_unzips


def main() -> int:
    ap = argparse.ArgumentParser(description="Live-monitored detached Colab job runner with active watchdog.")
    ap.add_argument("-s", "--session", default="gpu")
    ap.add_argument("--upload", action="append", default=[])
    ap.add_argument("--script", required=True)
    ap.add_argument("--download", action="append", default=[])
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--poll", type=float, default=1.5)
    ap.add_argument("--warn-after", type=int, default=35)
    ap.add_argument("--stall-timeout", type=int, default=120)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--stop-on-done", action="store_true")
    ap.add_argument("--status-file", default=None)
    args = ap.parse_args()

    started = time.monotonic()
    lock = threading.Lock()
    state: dict[str, Any] = {
        "job": os.path.basename(args.script),
        "session": args.session,
        "phase": "upload",
        "status": "uploading",
        "health": "healthy",
        "stage": "Uploading workspace & job script",
        "percent": 1.0,
        "frame": None,
        "total_frames": None,
        "gpu": None,
        "gpu_util_pct": None,
        "vram_used_mb": None,
        "vram_total_mb": None,
        "eta_sec": None,
        "pid": None,
        "transfer": {"active": False, "direction": None, "file": None, "bytes_done": 0, "bytes_total": 0, "percent": 0.0, "speed_mbps": 0.0, "eta_sec": None, "chunks_done": 0, "chunks_total": 0},
        "anomalies": [],
        "tail": [],
        "error": None,
        "last_remote_wall": started,
    }
    srv, actual_port = _start_dashboard(args.port, state, lock, started)
    dash_url = f"http://127.0.0.1:{actual_port}"
    print(f"[colab-monitor] LIVE DASHBOARD: {dash_url}", flush=True)

    last_xfer_emit = 0.0

    def record_anomaly(code: str, detail: str, action: str = "AUTO_RECOVER") -> None:
        entry = {"ts": round(time.time(), 1), "code": code, "detail": detail, "action": action}
        with lock:
            state["health"] = "anomaly" if code in ("REMOTE_PID_DEAD", "HARD_STALL") else "retrying"
            anoms = list(state.get("anomalies") or [])
            anoms.append(entry)
            state["anomalies"] = anoms[-10:]
            snap = dict(state)
        print(f"[COLAB_ANOMALY] code={code} action={action} detail={detail}", flush=True)
        _write_status_file(args.status_file, snap)

    def on_transfer_progress(info: dict[str, Any]) -> None:
        nonlocal last_xfer_emit
        now = time.monotonic()
        done_flag = info["percent"] >= 100.0
        with lock:
            state["transfer"] = {"active": not done_flag, "direction": info["phase"], **{k: info[k] for k in ("file", "bytes_done", "bytes_total", "percent", "speed_mbps", "eta_sec", "chunks_done", "chunks_total")}}
            state["stage"] = f"{'Uploading' if info['phase'] == 'upload' else 'Downloading'} {info['file']} ({info['speed_mbps']:.2f} MB/s)"
            if info["phase"] == "upload":
                state["percent"] = round(1.0 + 0.02 * info["percent"], 1)
            else:
                state["percent"] = round(99.0 + 0.01 * info["percent"], 1)
            state["last_remote_wall"] = now
            snap = dict(state)
        if done_flag or (now - last_xfer_emit) >= 1.0:
            last_xfer_emit = now
            mb_done = info["bytes_done"] / (1024 * 1024)
            mb_tot = info["bytes_total"] / (1024 * 1024)
            print(
                f"[COLAB_EVENT] phase={info['phase']} file={info['file']} pct={info['percent']:.1f}% "
                f"mb={mb_done:.2f}/{mb_tot:.2f} speed={info['speed_mbps']:.2f}MB/s chunks={info['chunks_done']}/{info['chunks_total']}",
                flush=True,
            )
            _write_status_file(args.status_file, snap)

    pool = _ContentsPool(args.session, workers=4, anomaly_cb=lambda c, d: record_anomaly(c, d, "RETRY_HTTPS"))
    try:
        pending_unzips = _upload_dirs_and_script(
            args.session,
            pool,
            args.upload,
            args.script,
            on_transfer_progress,
            lambda c, d: record_anomaly(c, d, "AUTO_RETRY"),
        )
        seed = {
            "job": os.path.basename(args.script),
            "status": "starting",
            "stage": "Launching detached remote process",
            "percent": 3.0,
            "updated_at": time.time(),
            "tail": [],
        }
        pool.put_bytes(PROGRESS_REMOTE, json.dumps(seed).encode("utf-8"))

        with lock:
            state["phase"] = "launch"
            state["status"] = "launching"
            state["stage"] = "Starting detached worker"
            state["percent"] = 3.0
            state["last_remote_wall"] = time.monotonic()

        launch_code = (
            "import os, pathlib, subprocess, zipfile\n"
            f"for rzip, ddir, mrk in {pending_unzips!r}:\n"
            "    if not os.path.exists(mrk):\n"
            "        os.makedirs(ddir, exist_ok=True)\n"
            "        with zipfile.ZipFile(rzip) as zf:\n"
            "            zf.extractall(ddir)\n"
            "        pathlib.Path(mrk).write_text('ok', encoding='utf-8')\n"
            "logf = open('/content/work/live_job.log', 'wb')\n"
            "p = subprocess.Popen(['python3', '-u', '/content/work/_live_job.py'], "
            "stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)\n"
            "print(f'LAUNCHED_PID={p.pid}', flush=True)\n"
        )
        rc, out = _exec_timeout(
            args.session,
            launch_code,
            exec_sec=25,
            os_sec=35,
            retries=3,
            anomaly_cb=lambda c, d: record_anomaly(c, d, "RETRY_LAUNCH"),
        )
        if rc != 0 or "LAUNCHED_PID=" not in out:
            raise RuntimeError(f"Detached launch failed ({rc}): {out.strip()}")
        pid_str = out.split("LAUNCHED_PID=", 1)[1].splitlines()[0].strip()
        pid_val = int(pid_str) if pid_str.isdigit() else None
        print(f"[COLAB_EVENT] phase=compute pid={pid_val} poll={args.poll}s warn={args.warn_after}s stall={args.stall_timeout}s", flush=True)

        with lock:
            state["pid"] = pid_val
            state["phase"] = "compute"
            state["status"] = "running"
            state["health"] = "healthy"
            state["last_remote_wall"] = time.monotonic()

        last_sig = ""
        last_print_wall = 0.0
        last_remote_ts = seed["updated_at"]
        last_progress_wall = time.monotonic()
        last_warn_probe_wall = 0.0

        while True:
            time.sleep(args.poll)
            now = time.monotonic()
            if args.timeout > 0 and (now - started) > args.timeout:
                record_anomaly("JOB_TIMEOUT", f"Exceeded {args.timeout}s", "ABORT")
                raise TimeoutError(f"Overall job timeout exceeded {args.timeout}s")

            try:
                raw = pool.get_bytes(PROGRESS_REMOTE).decode("utf-8", errors="replace")
                prog = json.loads(raw)
            except Exception:
                prog = None

            if isinstance(prog, dict):
                remote_ts = float(prog.get("updated_at") or 0.0)
                sig = f"{prog.get('status')}|{prog.get('stage')}|{prog.get('percent')}|{prog.get('frame')}"
                if remote_ts > last_remote_ts or sig != last_sig:
                    last_remote_ts = max(last_remote_ts, remote_ts)
                    last_progress_wall = now

                with lock:
                    for k in ("status", "stage", "percent", "frame", "total_frames", "gpu", "gpu_util_pct", "vram_used_mb", "vram_total_mb", "eta_sec", "tail", "error"):
                        if k in prog:
                            state[k] = prog[k]
                    state["health"] = "healthy"
                    state["last_remote_wall"] = last_progress_wall

                if sig != last_sig or (now - last_print_wall) >= 10.0:
                    last_sig = sig
                    last_print_wall = now
                    pct = float(prog.get("percent") or 0.0)
                    f_str = f"{prog.get('frame')}/{prog.get('total_frames')}f" if prog.get("total_frames") else "--"
                    g_str = f"GPU {prog.get('gpu_util_pct')}%" if prog.get("gpu_util_pct") is not None else (prog.get("gpu") or "GPU")
                    eta = f"{int(round(prog['eta_sec']))}s" if prog.get("eta_sec") is not None else "--"
                    print(f"[colab-monitor] {pct:5.1f}% | {f_str} | {g_str} | ETA {eta} | {prog.get('stage', '')}", flush=True)
                    _write_status_file(args.status_file, dict(state))

                st = prog.get("status")
                if st == "done":
                    break
                if st == "failed":
                    err = prog.get("error") or "\n".join(prog.get("tail") or [])
                    record_anomaly("REMOTE_JOB_ERROR", str(err)[:180], "FAIL_FAST")
                    raise RuntimeError(f"Remote job failed:\n{err}")

            stale_sec = now - last_progress_wall
            if stale_sec >= args.warn_after and (now - last_warn_probe_wall) >= 30.0:
                last_warn_probe_wall = now
                refreshed_tail: list[str] = []
                try:
                    log_txt = pool.get_bytes(LOG_REMOTE).decode("utf-8", errors="replace")
                    refreshed_tail = [ln for ln in log_txt.splitlines()[-25:] if ln.strip()]
                except Exception:
                    pass
                with lock:
                    if refreshed_tail:
                        state["tail"] = refreshed_tail
                    state["health"] = "warning"
                print(f"[COLAB_WARN] stale_sec={int(stale_sec)} action=REFRESHED_HTTPS_LOG", flush=True)
                if pid_val is not None:
                    alive, probe_note = _probe_remote_pid_alive(args.session, pid_val)
                    if not alive:
                        record_anomaly("REMOTE_PID_DEAD", f"PID {pid_val} died silently (possible OOM/SIGKILL)", "ABORT_EARLY")
                        with lock:
                            state["status"] = "failed"
                            state["health"] = "dead"
                            state["error"] = f"Remote PID {pid_val} died silently ({probe_note}). Tail: " + " | ".join(refreshed_tail[-5:])
                            snap = dict(state)
                        _write_status_file(args.status_file, snap)
                        return 137

            if stale_sec > args.stall_timeout:
                tail_err = ""
                try:
                    log_txt = pool.get_bytes(LOG_REMOTE).decode("utf-8", errors="replace")
                    tail_err = "\n".join(log_txt.splitlines()[-25:])
                except Exception:
                    pass
                if pid_val is not None:
                    _exec_timeout(
                        args.session,
                        f"import os, signal\ntry:\n    os.killpg({pid_val}, signal.SIGKILL)\nexcept Exception:\n    pass\n",
                        exec_sec=10,
                        os_sec=15,
                        retries=1,
                    )
                record_anomaly("HARD_STALL", f"No heartbeat > {args.stall_timeout}s", "KILL_WEDGED_PID")
                with lock:
                    state["phase"] = "stalled"
                    state["status"] = "stalled"
                    state["health"] = "dead"
                    state["error"] = f"No remote telemetry update for {args.stall_timeout}s"
                    snap = dict(state)
                _write_status_file(args.status_file, snap)
                print(f"[colab-monitor] STALL WATCHDOG TRIGGERED ({args.stall_timeout}s). Remote log tail:\n{tail_err}", file=sys.stderr, flush=True)
                return 124

        if args.download:
            os.makedirs(args.out_dir, exist_ok=True)
            with lock:
                state["phase"] = "download"
                state["status"] = "downloading"
                state["health"] = "healthy"
                state["stage"] = "Downloading outputs via colab-xfer"
                state["percent"] = 99.0
            for idx, r_src in enumerate(args.download):
                fname = posixpath.basename(r_src.rstrip("/")) or f"artifact_{idx}"
                l_dst = os.path.join(args.out_dir, fname)
                print(f"[COLAB_EVENT] phase=download action=start src={r_src} dst={l_dst}", flush=True)
                dl_rc = download_file(
                    args.session,
                    r_src,
                    l_dst,
                    workers=4,
                    pool=pool,
                    progress_cb=on_transfer_progress,
                    anomaly_cb=lambda c, d: record_anomaly(c, d, "FALLBACK_CHUNKED"),
                )
                if dl_rc != 0:
                    raise RuntimeError(f"Download failed for {r_src}")

        with lock:
            state["phase"] = "done"
            state["status"] = "done"
            state["health"] = "healthy"
            state["stage"] = "Completed"
            state["percent"] = 100.0
            state["eta_sec"] = 0.0
            state["transfer"]["active"] = False
            snap = dict(state)
        _write_status_file(args.status_file, snap)
        print(f"[COLAB_EVENT] phase=done elapsed={round(time.monotonic() - started, 1)}s", flush=True)
        time.sleep(1.5)
        return 0
    except Exception as exc:
        with lock:
            if state["status"] not in ("failed", "stalled"):
                state["status"] = "failed"
            state["phase"] = "failed"
            state["health"] = "dead"
            state["error"] = str(exc)
            snap = dict(state)
        _write_status_file(args.status_file, snap)
        print(f"[colab-monitor] ERROR: {exc}", file=sys.stderr, flush=True)
        time.sleep(1.5)
        return 1
    finally:
        if args.stop_on_done:
            subprocess.run(["colab", "stop", "-s", args.session], check=False)
        pool.close()
        srv.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
