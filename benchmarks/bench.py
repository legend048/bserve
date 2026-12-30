#!/usr/bin/env python3
"""Reproducible static HTTP server benchmark comparing bserve, Python, and Node.js.

Uses persistent HTTP/1.1 keep-alive connections (one connection per worker thread,
reconnecting on EOF/close) to reflect real browser and load-tester behavior.
"""

import concurrent.futures
import http.client
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_ready(port: int, timeout_s: float = 5.0) -> float:
    t0 = time.perf_counter()
    deadline = t0 + timeout_s
    while time.perf_counter() < deadline:
        try:
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=0.5)
            conn.request("GET", "/index.html")
            resp = conn.getresponse()
            resp.read()
            conn.close()
            if resp.status == 200:
                return (time.perf_counter() - t0) * 1000.0
        except OSError:
            time.sleep(0.01)
    raise RuntimeError(f"Server on port {port} did not become ready within {timeout_s}s")


def get_rss_kb(pid: int) -> int:
    status_path = Path(f"/proc/{pid}/status")
    if not status_path.exists():
        return 0
    for line in status_path.read_text().splitlines():
        if line.startswith("VmRSS:"):
            parts = line.split()
            if len(parts) >= 2:
                return int(parts[1])
    return 0


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round((pct / 100.0) * (len(s) - 1)))))
    return s[idx]


def run_load(port: int, path: str, total_requests: int, concurrency: int) -> dict:
    latencies_ms: list[float] = []
    errors = 0
    lock = threading.Lock()
    counter = 0

    def worker() -> None:
        nonlocal counter, errors
        local_lats: list[float] = []
        local_errs = 0
        conn: http.client.HTTPConnection | None = None
        try:
            while True:
                with lock:
                    if counter >= total_requests:
                        break
                    counter += 1
                t0 = time.perf_counter()
                ok = False
                for attempt in range(2):
                    try:
                        if conn is None:
                            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5.0)
                        conn.request("GET", path, headers={"Connection": "keep-alive"})
                        resp = conn.getresponse()
                        resp.read()
                        if resp.status == 200:
                            ok = True
                        if resp.will_close:
                            conn.close()
                            conn = None
                        break
                    except (OSError, http.client.HTTPException):
                        if conn is not None:
                            try:
                                conn.close()
                            except OSError:
                                pass
                            conn = None
                        if attempt == 1:
                            ok = False
                if not ok:
                    local_errs += 1
                local_lats.append((time.perf_counter() - t0) * 1000.0)
        finally:
            if conn is not None:
                try:
                    conn.close()
                except OSError:
                    pass
        with lock:
            latencies_ms.extend(local_lats)
            errors += local_errs

    t_start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = [ex.submit(worker) for _ in range(concurrency)]
        for f in futs:
            f.result()
    elapsed_s = max(1e-9, time.perf_counter() - t_start)

    avg_ms = sum(latencies_ms) / len(latencies_ms) if latencies_ms else 0.0
    return {
        "requests": total_requests,
        "concurrency": concurrency,
        "errors": errors,
        "rps": round(total_requests / elapsed_s, 1),
        "avg_ms": round(avg_ms, 3),
        "p50_ms": round(percentile(latencies_ms, 50), 3),
        "p95_ms": round(percentile(latencies_ms, 95), 3),
        "p99_ms": round(percentile(latencies_ms, 99), 3),
    }


def make_fixture(root: Path) -> None:
    (root / "index.html").write_text(
        "<!doctype html><html><head><title>Bench</title></head><body><h1>Hello bserve</h1></body></html>\n",
        encoding="utf-8",
    )
    (root / "asset.bin").write_bytes(os.urandom(64 * 1024))


def bench_server(name: str, cmd: list[str], port: int, cwd: Path, binary_path: str | None) -> dict:
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        startup_ms = wait_ready(port)
        # Warm-up
        run_load(port, "/index.html", 100, 4)
        c1 = run_load(port, "/index.html", 500, 1)
        c16 = run_load(port, "/index.html", 2000, 16)
        c64 = run_load(port, "/index.html", 4000, 64)
        rss_kb = get_rss_kb(proc.pid)
        size_bytes = os.path.getsize(binary_path) if binary_path and os.path.exists(binary_path) else 0
        return {
            "name": name,
            "startup_ms": round(startup_ms, 2),
            "rss_mb": round(rss_kb / 1024.0, 2),
            "binary_mb": round(size_bytes / (1024.0 * 1024.0), 2) if size_bytes else None,
            "c1": c1,
            "c16": c16,
            "c64": c64,
        }
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)


NODE_SERVER_JS = r"""
const http = require("http");
const fs = require("fs");
const path = require("path");
const root = process.argv[2];
const port = Number(process.argv[3]);
const server = http.createServer((req, res) => {
  const rel = req.url === "/" ? "/index.html" : req.url.split("?")[0];
  const file = path.join(root, path.normalize(rel));
  if (!file.startsWith(root)) { res.writeHead(404); return res.end("Not Found"); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end("Not Found"); }
    res.writeHead(200, { "Content-Type": file.endsWith(".html") ? "text/html; charset=utf-8" : "application/octet-stream", "Content-Length": data.length });
    res.end(data);
  });
});
server.listen(port, "127.0.0.1");
"""


def main() -> int:
    bserve_bin = sys.argv[1] if len(sys.argv) > 1 else "./target/bserve"
    bserve_abs = os.path.abspath(bserve_bin)
    if not os.path.exists(bserve_abs):
        print(f"error: bserve binary not found at {bserve_abs}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="bserve-bench-") as td:
        root = Path(td)
        make_fixture(root)
        results = []

        p_b = free_port()
        results.append(
            bench_server(
                "bserve (release)",
                [bserve_abs, str(root), "--host", "127.0.0.1", "--port", str(p_b), "--quiet", "--no-color"],
                p_b,
                root,
                bserve_abs,
            )
        )

        if shutil.which("python3"):
            p_py = free_port()
            results.append(
                bench_server(
                    "python3 -m http.server",
                    ["python3", "-m", "http.server", str(p_py), "--bind", "127.0.0.1", "--directory", str(root)],
                    p_py,
                    root,
                    None,
                )
            )

        if shutil.which("node"):
            js_file = root / "_node_bench.js"
            js_file.write_text(NODE_SERVER_JS, encoding="utf-8")
            p_node = free_port()
            results.append(
                bench_server(
                    "node http.createServer",
                    ["node", str(js_file), str(root), str(p_node)],
                    p_node,
                    root,
                    None,
                )
            )

        payload = {
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "results": results,
        }
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
