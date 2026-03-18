# Reference: postgres-k8s-setup

## Migration File Naming Convention

Files must be named: `NNN_description.sql` where NNN is zero-padded number.

```
migrations/
├── 001_create_schema_migrations.sql
├── 002_create_users.sql
├── 003_create_modules.sql
├── 004_create_progress.sql
├── 005_create_submissions.sql
├── 006_create_exercises.sql
└── 007_create_struggles.sql
```

Rules:
- Always use `CREATE TABLE IF NOT EXISTS`
- Always use `CREATE INDEX IF NOT EXISTS`
- Never drop tables in migrations (use separate rollback files)

## LearnFlow Schema Reference

| Table | Purpose | Key Columns |
|---|---|---|
| users | User accounts | id, email, role (student/teacher), created_at |
| modules | Curriculum modules | id, title, order_num, topics (jsonb) |
| progress | Student mastery | user_id, module_id, mastery_score (0-100), updated_at |
| submissions | Code submissions | id, user_id, code, result (jsonb), submitted_at |
| exercises | Practice exercises | id, module_id, difficulty, prompt, solution |
| struggles | Struggle detection | id, user_id, type, count, detected_at |
| schema_migrations | Migration tracking | filename, applied_at, checksum |

## Connection String Format

```bash
export POSTGRES_PASSWORD=mysecretpassword
export POSTGRES_CONNECTION_STRING="postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/postgres"
```

## Port-Forward for Local Access

```bash
kubectl port-forward -n postgres svc/postgres-postgresql 5432:5432 &
psql -h localhost -U postgres -d postgres
```

## Backup and Restore

```bash
# Backup
kubectl exec -n postgres $(kubectl get pods -n postgres -l app.kubernetes.io/name=postgresql -o jsonpath='{.items[0].metadata.name}') \
  -- pg_dump -U postgres > backup.sql

# Restore
cat backup.sql | kubectl exec -i -n postgres ... -- psql -U postgres
```

## Idempotency Guarantees

- `deploy.sh`: `helm upgrade --install` — safe to run multiple times
- `migrate.py`: Tracks applied migrations in `schema_migrations` table — skips already-applied
- `verify.py`: Read-only — always safe to run

## Troubleshooting

```bash
kubectl describe pod -n postgres <pod-name>   # check events
kubectl logs -n postgres <pod-name>           # check logs
cat /tmp/postgres-deploy.log                  # helm output
```
