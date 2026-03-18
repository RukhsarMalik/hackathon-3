#!/usr/bin/env python3
import sys
import os
import subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../common'))
from python_checks import wait_for_pods, print_success, print_failure

EXPECTED_TABLES = {"users", "progress", "submissions", "schema_migrations"}

running, total = wait_for_pods("postgres", timeout=120)

if total == 0:
    print_failure("No pods found in namespace 'postgres' — run deploy.sh first")
if running < total:
    print_failure(f"PostgreSQL pod not ready: {running}/{total} running")

# Get pod name
pod_result = subprocess.run(
    ["kubectl", "get", "pods", "-n", "postgres", "-l", "app.kubernetes.io/name=postgresql",
     "-o", "jsonpath={.items[0].metadata.name}"],
    capture_output=True, text=True
)
pod = pod_result.stdout.strip()
if not pod:
    print_failure("Cannot find PostgreSQL pod")

# List tables (pass PGPASSWORD inside container via env wrapper)
pg_password = os.environ.get("POSTGRES_PASSWORD", "learnflow123")
tables_result = subprocess.run(
    ["kubectl", "exec", "-n", "postgres", pod, "--",
     "env", f"PGPASSWORD={pg_password}",
     "psql", "-U", "postgres", "-c", r"\dt"],
    capture_output=True, text=True
)

found_tables = set()
for line in tables_result.stdout.splitlines():
    parts = [p.strip() for p in line.split("|")]
    if len(parts) >= 2:
        found_tables.add(parts[1])

missing = EXPECTED_TABLES - found_tables
if missing:
    print_failure(f"Missing tables: {', '.join(sorted(missing))}")
else:
    print_success(f"PostgreSQL ready — {len(EXPECTED_TABLES)} tables verified")
