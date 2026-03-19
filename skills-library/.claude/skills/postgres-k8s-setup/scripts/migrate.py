#!/usr/bin/env python3
"""Apply numbered SQL migrations to PostgreSQL. Idempotent — skips already-applied files."""
import os
import sys
import hashlib
import subprocess
import time
from pathlib import Path

MIGRATIONS_DIR = Path(os.path.dirname(__file__)).parent / "migrations"


def wait_for_postgres(timeout=120):
    """Wait for PostgreSQL pod to be Running."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        result = subprocess.run(
            ["kubectl", "get", "pods", "-n", "postgres", "-l", "app.kubernetes.io/name=postgresql",
             "-o", "jsonpath={.items[0].status.phase}"],
            capture_output=True, text=True
        )
        if result.stdout.strip() == "Running":
            return True
        time.sleep(5)
    return False


def get_pg_pod():
    result = subprocess.run(
        ["kubectl", "get", "pods", "-n", "postgres", "-l", "app.kubernetes.io/name=postgresql",
         "-o", "jsonpath={.items[0].metadata.name}"],
        capture_output=True, text=True
    )
    pod = result.stdout.strip()
    if not pod:
        print("✗ No PostgreSQL pod found — run deploy.sh first")
        sys.exit(1)
    return pod


def psql(pod, sql, db="postgres"):
    """Run SQL via kubectl exec."""
    result = subprocess.run(
        ["kubectl", "exec", "-n", "postgres", pod, "--",
         "psql", "-U", "postgres", "-d", db, "-c", sql],
        capture_output=True, text=True,
        env={**os.environ, "PGPASSWORD": os.environ.get("POSTGRES_PASSWORD", "")}
    )
    return result.returncode, result.stdout, result.stderr


def ensure_migrations_table(pod):
    sql = """CREATE TABLE IF NOT EXISTS schema_migrations (
        id SERIAL PRIMARY KEY,
        filename VARCHAR(255) UNIQUE NOT NULL,
        applied_at TIMESTAMP DEFAULT NOW(),
        checksum VARCHAR(64) NOT NULL
    );"""
    rc, _, err = psql(pod, sql)
    if rc != 0:
        print(f"✗ Failed to create schema_migrations table: {err.strip()}")
        sys.exit(1)


def get_applied(pod):
    rc, out, _ = psql(pod, "SELECT filename FROM schema_migrations ORDER BY filename;")
    if rc != 0:
        return set()
    return {line.strip() for line in out.splitlines() if line.strip() and line.strip() != "filename" and "---" not in line and "row" not in line}


def apply_migration(pod, filepath):
    sql_content = filepath.read_text()
    checksum = hashlib.sha256(sql_content.encode()).hexdigest()[:16]

    # Apply the SQL file
    result = subprocess.run(
        ["kubectl", "exec", "-n", "postgres", "-i", pod, "--",
         "psql", "-U", "postgres", "-d", "postgres"],
        input=sql_content, capture_output=True, text=True,
        env={**os.environ, "PGPASSWORD": os.environ.get("POSTGRES_PASSWORD", "")}
    )
    if result.returncode != 0:
        print(f"✗ Migration failed: {filepath.name}: {result.stderr.strip()[:100]}")
        sys.exit(1)

    # Record it
    record_sql = f"INSERT INTO schema_migrations (filename, checksum) VALUES ('{filepath.name}', '{checksum}') ON CONFLICT (filename) DO NOTHING;"
    psql(pod, record_sql)


def main():
    migrations_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else MIGRATIONS_DIR

    if not migrations_dir.exists():
        print(f"✗ Migrations directory not found: {migrations_dir}")
        sys.exit(1)

    if not wait_for_postgres():
        print("✗ PostgreSQL pod not Running — run deploy.sh and wait for pod")
        sys.exit(1)

    pod = get_pg_pod()
    ensure_migrations_table(pod)
    applied = get_applied(pod)

    migration_files = sorted(migrations_dir.glob("*.sql"))
    if not migration_files:
        print("✗ No .sql migration files found in", migrations_dir)
        sys.exit(1)

    apply_count = 0
    skip_count = 0
    for f in migration_files:
        if f.name in applied:
            skip_count += 1
        else:
            apply_migration(pod, f)
            apply_count += 1

    print(f"✓ Migrations complete — {apply_count} applied, {skip_count} skipped")


if __name__ == "__main__":
    main()
