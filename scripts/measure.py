"""Measure response time and memory of a real server on this computer. Takes about a minute.

    python -m scripts.measure             sessions in memory
    python -m scripts.measure sqlite      sessions in a temporary SQLite file

The server runs on a free local port with a high request limit, and is stopped at the end.
"""

import ctypes
import http.client
import json
import os
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
NORMAL = "my father has chest pain and is sweating"
LONG = ("I fell from my bike yesterday and my hand hurts a little, kal se dard hai. " * 40)[:2000]
CLIENTS = (1, 10, 50)  # people who write at the same time
MEMORY_STEPS = (6_000, 10_000, 14_000)  # the session store is full after 10,000


class Caller:
    """One client that keeps its connection open."""

    def __init__(self, port: int) -> None:
        self._connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)

    def chat(self, message: str, session_id: str | None = None) -> tuple[float, dict[str, object]]:
        body = json.dumps({"message": message, "session_id": session_id})
        start = time.perf_counter()
        self._connection.request("POST", "/v1/chat", body, {"Content-Type": "application/json"})
        response = self._connection.getresponse()
        content = response.read()
        taken = (time.perf_counter() - start) * 1000
        if response.status != 200:
            raise RuntimeError(f"status {response.status}")
        return taken, json.loads(content)


def _show(name: str, times: list[float]) -> None:
    times = sorted(times)
    slow = times[int(len(times) * 0.95)]
    print(f"| {name} | {len(times)} | {statistics.median(times):.1f} | {slow:.1f} | {times[-1]:.1f} |")


def _memory_mb(pid: int) -> float:
    """Private memory of a process, in MB. Windows only."""

    class Counters(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [
            (name, ctypes.c_size_t)
            for name in ("peak_set", "set", "peak_paged", "paged", "peak_nonpaged", "nonpaged", "pagefile", "peak", "private")
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    counters = Counters(size=ctypes.sizeof(Counters))
    handle = kernel.OpenProcess(0x1000, False, pid)
    try:
        if not kernel.K32GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.size):
            raise OSError("cannot read the memory of the server")
    finally:
        kernel.CloseHandle(handle)
    return counters.private / 1024 / 1024


def _free_port() -> int:
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        return int(free.getsockname()[1])


def _wait_until_ready(port: int) -> None:
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("the server did not start")


def _many(port: int, clients: int, requests_each: int) -> list[float]:
    def one_client(_: int) -> list[float]:
        caller = Caller(port)
        times, session = [], None
        for _ in range(requests_each):
            taken, answer = caller.chat(NORMAL, session)
            session = str(answer["session_id"])
            times.append(taken)
        return times

    with ThreadPoolExecutor(clients) as pool:
        return [taken for times in pool.map(one_client, range(clients)) for taken in times]


def measure(port: int, pid: int) -> None:
    caller = Caller(port)
    for _ in range(50):
        caller.chat(NORMAL)
    print("| What | Requests | Middle ms | 95% under ms | Slowest ms |\n| --- | --- | --- | --- | --- |")
    _show("normal message", [caller.chat(NORMAL)[0] for _ in range(500)])
    _show("2000 characters", [caller.chat(LONG)[0] for _ in range(60)])
    speeds = []
    for clients in CLIENTS:
        start = time.perf_counter()
        times = _many(port, clients, 1000 // clients)
        speeds.append(f"{clients}: {len(times) / (time.perf_counter() - start):.0f}")
        _show(f"{clients} at once", times)
    print(f"\nRequests per second, by people at once: {', '.join(speeds)}")
    if sys.platform != "win32":
        print("Memory is only measured on Windows.")
        return
    print(f"Memory after these requests: {_memory_mb(pid):.1f} MB")
    caller = Caller(port)  # the server has closed the old connection, because it was not used for a while
    done = 0
    for step in MEMORY_STEPS:  # growth after the store is full would be a leak
        for _ in range(step - done):
            caller.chat(NORMAL)
        done = step
        print(f"Memory after {step} more requests: {_memory_mb(pid):.1f} MB", flush=True)


def main(kind: str) -> None:
    port = _free_port()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        env = {**os.environ, "REQUESTS_PER_MINUTE": "100000", "SESSION_DB": ""}
        if kind == "sqlite":
            env["SESSION_DB"] = str(Path(folder) / "sessions.db")
        code = f"import os, uvicorn; print(os.getpid(), flush=True); uvicorn.run('app.main:app', port={port}, log_level='error')"
        server = subprocess.Popen(
            [sys.executable, "-c", code], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        try:
            assert server.stdout is not None
            pid = int(server.stdout.readline())  # in a venv the real process is a child
            _wait_until_ready(port)
            measure(port, pid)
        finally:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)], capture_output=True)
            server.kill()
            server.wait()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "memory")
