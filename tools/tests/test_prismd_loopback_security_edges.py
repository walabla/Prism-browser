# Copyright (c) 2026 Prism Browser Contributors.
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Adversarial loopback Host, CSRF, and Content-Length edge-case tests for prismd."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PRISMD = ROOT / "daemon" / ("prismd.exe" if sys.platform == "win32" else "prismd")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_ready(port: int, timeout: float = 5.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError(f"prismd did not open port {port} within {timeout}s")


def _raw_http(port: int, request_bytes: bytes) -> tuple[int, str]:
    with socket.create_connection(("127.0.0.1", port), timeout=3.0) as s:
        s.sendall(request_bytes)
        chunks: list[bytes] = []
        while True:
            data = s.recv(4096)
            if not data:
                break
            chunks.append(data)
    raw = b"".join(chunks).decode("utf-8", errors="replace")
    status_line = raw.split("\r\n", 1)[0]
    parts = status_line.split(" ", 2)
    code = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 0
    return code, raw


class TestPrismdLoopbackSecurityEdges(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not PRISMD.is_file():
            raise unittest.SkipTest("daemon/prismd binary not built")
        cls._tmpdir = tempfile.TemporaryDirectory(prefix="prismd_sec_edge_")
        cls._port = _free_port()
        env = os.environ.copy()
        env["PRISM_DATA_DIR"] = cls._tmpdir.name
        cls._proc = subprocess.Popen(
            [str(PRISMD), "--port", str(cls._port), "--data-dir", cls._tmpdir.name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
        )
        _wait_ready(cls._port)

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "_proc") and cls._proc is not None:
            cls._proc.terminate()
            try:
                cls._proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                cls._proc.kill()
        if hasattr(cls, "_tmpdir"):
            cls._tmpdir.cleanup()

    def test_valid_loopback_hosts_including_ipv6_port(self) -> None:
        for host in (f"127.0.0.1:{self._port}", f"localhost:{self._port}", f"[::1]:{self._port}", "[::1]"):
            req = f"GET /api/v1/health HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode()
            code, raw = _raw_http(self._port, req)
            self.assertEqual(code, 200, f"Expected 200 for {host}, got {code}: {raw}")

    def test_malformed_and_rebinding_hosts_blocked(self) -> None:
        bad_hosts = (
            "127.0.0.1:abc",
            "localhost:evil.com",
            "127.0.0.1:99999",
            "127.0.0.1:",
            "[::1]:abc",
            "[::1:17777",
            "evil.example:17777",
        )
        for host in bad_hosts:
            req = f"GET /api/v1/health HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode()
            code, raw = _raw_http(self._port, req)
            self.assertEqual(code, 403, f"Expected 403 for {host}, got {code}: {raw}")

    def test_cross_site_csrf_blocked(self) -> None:
        req = (
            f"GET /api/v1/health HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{self._port}\r\n"
            f"Sec-Fetch-Site: cross-site\r\n"
            f"Connection: close\r\n\r\n"
        ).encode()
        code, raw = _raw_http(self._port, req)
        self.assertEqual(code, 403, f"Expected 403 for cross-site, got {code}: {raw}")

    def test_content_length_overflow_and_invalid_rejected(self) -> None:
        req_max = (
            f"POST /api/v1/profiles HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{self._port}\r\n"
            f"Content-Length: 18446744073709551615\r\n"
            f"Connection: close\r\n\r\n"
        ).encode()
        code_max, raw_max = _raw_http(self._port, req_max)
        self.assertEqual(code_max, 413, f"Expected 413 for uint64 max Content-Length, got {code_max}: {raw_max}")

        for bad_cl in ("-5", "abc", ""):
            req_bad = (
                f"POST /api/v1/profiles HTTP/1.1\r\n"
                f"Host: 127.0.0.1:{self._port}\r\n"
                f"Content-Length: {bad_cl}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode()
            code_bad, raw_bad = _raw_http(self._port, req_bad)
            self.assertEqual(code_bad, 400, f"Expected 400 for Content-Length '{bad_cl}', got {code_bad}: {raw_bad}")


if __name__ == "__main__":
    unittest.main()
