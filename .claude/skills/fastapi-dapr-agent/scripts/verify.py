#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--name", required=True, help="Service name")
args = parser.parse_args()

name = args.name.replace("-service", "")
base = Path(f"services/{name}")

required_files = [
    base / "main.py",
    base / "requirements.txt",
    base / "Dockerfile",
    base / "dapr" / "pubsub.yaml",
    base / "k8s" / "deployment.yaml",
    base / "k8s" / "service.yaml",
]

missing = [str(f) for f in required_files if not f.exists()]
if missing:
    print(f"✗ Missing: {', '.join(missing)}")
    sys.exit(1)

# Check importability
result = subprocess.run(
    [sys.executable, "-c", f"import sys; sys.path.insert(0,'services/{name}'); import main"],
    capture_output=True, text=True
)
if result.returncode != 0:
    print(f"✗ Import check failed: {result.stderr.strip()[:80]}")
    sys.exit(1)

print(f"✓ {name}-service scaffold verified — all {len(required_files)} files present")
