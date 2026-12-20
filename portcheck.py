#!/usr/bin/env python3
"""portcheck - Lightweight TCP and HTTP endpoint checker with zero dependencies."""

import argparse
import json
import socket
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict


def check_tcp(host: str, port: int, timeout: float) -> Dict[str, Any]:
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "target": f"{host}:{port}",
                "type": "tcp",
                "status": "up",
                "latency_ms": latency_ms,
            }
    except OSError as exc:
        return {
            "target": f"{host}:{port}",
            "type": "tcp",
            "status": "down",
            "error": str(exc),
        }


def check_http(url: str, timeout: float) -> Dict[str, Any]:
    start = time.perf_counter()
    request = urllib.request.Request(url, headers={"User-Agent": "portcheck/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "target": url,
                "type": "http",
                "status": "up",
                "http_code": response.status,
                "latency_ms": latency_ms,
            }
    except urllib.error.HTTPError as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            "target": url,
            "type": "http",
            "status": "down",
            "http_code": exc.code,
            "latency_ms": latency_ms,
        }
    except (urllib.error.URLError, OSError) as exc:
        return {
            "target": url,
            "type": "http",
            "status": "down",
            "error": str(exc),
        }


def parse_target(target: str, timeout: float) -> Dict[str, Any]:
    if target.startswith(("http://", "https://")):
        return check_http(target, timeout)
    if ":" not in target:
        return {
            "target": target,
            "type": "unknown",
            "status": "error",
            "error": "Use host:port for TCP or http(s)://url for HTTP.",
        }
    host, port_str = target.rsplit(":", 1)
    host = host.strip("[]")
    try:
        port = int(port_str)
    except ValueError:
        return {
            "target": target,
            "type": "tcp",
            "status": "error",
            "error": f"Invalid port: {port_str}",
        }
    return check_tcp(host, port, timeout)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check TCP ports and HTTP(S) endpoints from the terminal."
    )
    parser.add_argument(
        "targets",
        nargs="+",
        help="Targets in host:port or http(s)://url format.",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=3.0,
        help="Connection timeout in seconds (default: 3.0).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output results as JSON.",
    )
    args = parser.parse_args()

    results = [parse_target(target, args.timeout) for target in args.targets]
    all_up = all(item["status"] == "up" for item in results)

    if args.as_json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            if item["status"] == "up":
                extra = f" (HTTP {item['http_code']})" if "http_code" in item else ""
                print(f"[UP]   {item['target']}{extra} - {item['latency_ms']} ms")
            else:
                reason = item.get("error") or f"HTTP {item.get('http_code')}"
                print(f"[DOWN] {item['target']} - {reason}")

    return 0 if all_up else 1


if __name__ == "__main__":
    sys.exit(main())
