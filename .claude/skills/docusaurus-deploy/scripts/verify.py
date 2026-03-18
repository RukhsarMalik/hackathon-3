#!/usr/bin/env python3
import sys
import os
import subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../common'))
from python_checks import wait_for_pods, print_success, print_failure

running, total = wait_for_pods("docs", timeout=120)

if total == 0:
    print_failure("No pods found in namespace 'docs' — run deploy.sh first")
if running < total:
    print_failure(f"Docusaurus pod not ready: {running}/{total} running")

url_result = subprocess.run(
    ["minikube", "service", "docusaurus", "--url", "-n", "docs"],
    capture_output=True, text=True
)
url = url_result.stdout.strip().split("\n")[0]

if not url:
    print_failure("Cannot get docs service URL")

health_result = subprocess.run(
    ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", url],
    capture_output=True, text=True, timeout=10
)
status = health_result.stdout.strip()

if status == "200":
    print_success(f"Docs live at {url} — HTTP 200")
else:
    print_failure(f"Docs returned HTTP {status} at {url}")
