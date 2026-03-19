---
name: postgres-k8s-setup
description: >
  Deploy PostgreSQL on Kubernetes (Bitnami chart 18.5.1, PostgreSQL 16) and run
  numbered schema migrations. Idempotent — skips already-applied migrations.
  Use when: "deploy PostgreSQL", "set up database", "install Postgres on Kubernetes",
  "run migrations", "set up LearnFlow schema", "initialize database"
allowed-tools: Bash
---

# PostgreSQL Kubernetes Setup

## When to Use
- Deploying the database for the first time
- Running schema migrations after database changes
- User says "deploy PostgreSQL", "set up Postgres", "run migrations"

## Instructions
1. Deploy: `bash .claude/skills/postgres-k8s-setup/scripts/deploy.sh`
2. Migrate: `python .claude/skills/postgres-k8s-setup/scripts/migrate.py`
3. Verify: `python .claude/skills/postgres-k8s-setup/scripts/verify.py`

## Validation Checklist
- [ ] PostgreSQL pod in Running state
- [ ] All migrations applied (verify output shows count)
- [ ] Tables exist: users, progress, submissions, exercises, struggles, schema_migrations

See [REFERENCE.md](./REFERENCE.md) for migration file format and schema details.
