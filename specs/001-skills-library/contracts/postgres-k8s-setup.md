# Contract: postgres-k8s-setup

## scripts/deploy.sh

**Purpose**: Deploy PostgreSQL 16 to Kubernetes using Bitnami Helm chart 18.5.1.

**Inputs**: None

**Environment Variables**:
- `POSTGRES_PASSWORD` (REQUIRED) — password for the `postgres` superuser

**Helm Command**:
```bash
helm upgrade --install postgres \
  oci://registry-1.docker.io/bitnamicharts/postgresql \
  --version 18.5.1 \
  --namespace postgres --create-namespace \
  --set auth.postgresPassword=$POSTGRES_PASSWORD
```

**Side Effects**:
- Creates namespace `postgres` if not exists
- Installs/upgrades Helm release `postgres` in namespace `postgres`

**Stdout (success)**: `✓ PostgreSQL deployed to namespace 'postgres'`
**Stdout (failure)**: `✗ Helm install failed: <reason>`
**Exit Code**: `0` success, `1` failure
**Log File**: `/tmp/postgres-deploy.log`

---

## scripts/migrate.py

**Purpose**: Apply numbered SQL migration files in order; skip already-applied migrations.

**Inputs**:
- `[migrations-dir]` positional (optional, default: `./migrations` relative to cwd)

**Environment Variables**:
- `POSTGRES_CONNECTION_STRING` (REQUIRED) — e.g., `postgresql://postgres:password@localhost:5432/learnflow`
- Connection obtained via `kubectl port-forward` (handled inside script)

**Migration File Naming**: `NNN_description.sql` where NNN is zero-padded number (e.g., `001_create_users.sql`)

**Algorithm**:
1. Create `schema_migrations` table if not exists
2. List all `*.sql` files sorted by filename
3. For each file: skip if filename in `schema_migrations`; else apply; record in table

**Stdout (success)**: `✓ Migrations complete — 6 applied, 0 skipped`
**Stdout (skipped)**: `✓ Migrations complete — 0 applied, 6 skipped (already up to date)`
**Stdout (failure)**: `✗ Migration failed: 004_create_progress.sql — <SQL error>`
**Exit Code**: `0` success, `1` failure

---

## scripts/verify.py

**Purpose**: Confirm PostgreSQL pod is Running and expected tables exist.

**Inputs**: None

**Environment Variables**:
- `POSTGRES_PASSWORD` (REQUIRED) — for connecting via kubectl exec

**Expected Tables**: `users`, `progress`, `submissions`, `exercises`, `struggles`, `schema_migrations`

**Stdout (success)**: `✓ PostgreSQL ready — 6 tables verified`
**Stdout (failure)**: `✗ Missing tables: submissions, exercises`
**Exit Code**: `0` all tables present, `1` missing tables or pod not ready
