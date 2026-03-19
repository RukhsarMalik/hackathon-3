#!/usr/bin/env python3
import sys
import os
import subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../common'))
from python_checks import wait_for_pods, print_success, print_failure

namespace = sys.argv[1] if len(sys.argv) > 1 else "frontend"

running, total = wait_for_pods(namespace, timeout=120)

if total == 0:
    print_failure(f"No pods found in namespace '{namespace}' — run deploy.sh first")
if running < total:
    print_failure(f"Frontend pod not ready: {running}/{total} running")

# Get NodePort URL
url_result = subprocess.run(
    ["minikube", "service", "frontend", "--url", "-n", namespace],
    capture_output=True, text=True
)
url = url_result.stdout.strip().split("\n")[0]

if not url:
    print_failure("Cannot get service URL — check: kubectl get svc -n " + namespace)

# Check /health
health_result = subprocess.run(
    ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"{url}/health"],
    capture_output=True, text=True, timeout=10
)
status = health_result.stdout.strip()

if status == "200":
    print_success(f"Frontend running — HTTP 200 at {url}")
else:
    print_failure(f"/health returned {status} at {url} — check pod logs")
