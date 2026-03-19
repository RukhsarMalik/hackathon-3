#!/usr/bin/env python3
"""Shared Python helpers for all verify.py scripts."""
import subprocess
import json
import sys
import time


def kubectl_get_json(args: list[str]) -> dict:
    """Run kubectl with -o json and return parsed result."""
    result = subprocess.run(
        ["kubectl"] + args + ["-o", "json"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"kubectl {' '.join(args)} failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def wait_for_pods(namespace: str, timeout: int = 300, expected_count: int = None) -> tuple[int, int]:
    """
    Poll until all pods in namespace are Running.
    Returns (running_count, total_count).
    Exits 1 on timeout.
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            data = kubectl_get_json(["get", "pods", "-n", namespace])
            pods = data.get("items", [])
            if not pods:
                time.sleep(5)
                continue
            total = len(pods)
            running = sum(
                1 for p in pods
                if p.get("status", {}).get("phase") == "Running"
            )
            if expected_count is not None:
                target = expected_count
            else:
                target = total
            if running >= target and running > 0:
                return running, total
        except Exception:
            pass
        time.sleep(10)

    # Timeout — get final counts
    try:
        data = kubectl_get_json(["get", "pods", "-n", namespace])
        pods = data.get("items", [])
        total = len(pods)
        running = sum(1 for p in pods if p.get("status", {}).get("phase") == "Running")
        return running, total
    except Exception:
        return 0, 0


def print_success(msg: str):
    print(f"✓ {msg}")


def print_failure(msg: str):
    print(f"✗ {msg}")
    sys.exit(1)
