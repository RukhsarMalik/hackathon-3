# Data Model: Skills Library — Hackathon III

**Branch**: `001-skills-library` | **Date**: 2026-03-08 | **Phase**: 1

The skills-library has no runtime database. Its "data model" is the file-based entity structure
that defines how each Skill is composed on disk and what contracts govern script I/O.

---

## Core Entity: Skill

A **Skill** is a self-contained directory under `.claude/skills/<name>/` that teaches an AI
agent how to perform a specific task.

```
Skill
├── id: directory name (slug, lowercase, hyphens)
├── name: string from SKILL.md YAML frontmatter (max 64 chars)
├── description: string from SKILL.md YAML frontmatter (max 1024 chars)
├── allowed_tools: list[string] — tools agent may use during skill execution
├── trigger_phrases: list[string] — embedded in description for auto-invocation
├── instructions: markdown sections (When to Use, Instructions, Validation Checklist)
├── scripts: list[Script]
└── reference: Reference | null
```

**Validation rules**:
- `name` MUST match `^[a-z0-9-]{1,64}$`
- `description` MUST include trigger phrases so agents can self-select
- `instructions` MUST contain all three sections: When to Use, Instructions, Validation Checklist
- `scripts/` MUST contain at least one executable file
- Token count of SKILL.md content MUST be ≤ 150

---

## Sub-entity: Script

A **Script** is an executable file inside a skill's `scripts/` directory.

```
Script
├── filename: string (e.g., deploy.sh, verify.py, scaffold.py)
├── language: "bash" | "python3"
├── inputs: list[Input]
├── outputs: Output
└── side_effects: list[string]
```

```
Input
├── type: "positional" | "flag" | "env_var"
├── name: string
├── required: boolean
└── description: string
```

```
Output
├── stdout_lines: integer (max 5)
├── success_format: string (e.g., "✓ <description>")
├── failure_format: string (e.g., "✗ <reason>")
├── exit_code_success: 0
└── exit_code_failure: 1
└── log_file: string | null (path to verbose log, e.g., /tmp/kafka-deploy.log)
```

**Invariants**:
- `stdout_lines` MUST be ≤ 5 on both success and failure paths
- `exit_code_success` MUST be 0; `exit_code_failure` MUST be non-zero
- Scripts with verbose output MUST redirect to `log_file`; only summary to stdout
- All scripts MUST be idempotent

---

## Sub-entity: Reference

A **REFERENCE.md** file contains deep documentation for a skill, loaded only on demand.

```
Reference
├── filename: "REFERENCE.md"
├── sections: list[string] (section heading names)
├── auto_load: false (NEVER auto-loaded)
└── linked_from: "SKILL.md" (via "See REFERENCE.md for ...")
```

---

## Entity Map: All 7 Skills

| Skill ID | Scripts | Has Reference | Key Input | Key Output |
|---|---|---|---|---|
| `agents-md-gen` | `generate.py` | Yes | cwd (auto) | `AGENTS.md` at repo root |
| `kafka-k8s-setup` | `deploy.sh`, `verify.py` | Yes | none (pinned config) | K8s namespace + pods |
| `postgres-k8s-setup` | `deploy.sh`, `migrate.py`, `verify.py` | Yes | `POSTGRES_PASSWORD` env | K8s namespace + tables |
| `fastapi-dapr-agent` | `scaffold.py`, `verify.py` | Yes | `--name <service>` | service directory tree |
| `mcp-code-execution` | `mcp_client.py`, `verify.py` | Yes | `--server`, `--op`, `--output` | generated Python script |
| `nextjs-k8s-deploy` | `build.sh`, `deploy.sh`, `verify.py` | Yes | image-name, app-dir, namespace | K8s deployment + URL |
| `docusaurus-deploy` | `build.sh`, `deploy.sh`, `verify.py` | Yes | docs-dir (default `./docs`) | K8s deployment + URL |

---

## State Transitions: Deployment Skills

For deployment skills (`kafka-k8s-setup`, `postgres-k8s-setup`, `nextjs-k8s-deploy`,
`docusaurus-deploy`), the target Kubernetes resource follows this state model:

```
Not Installed
    │ deploy.sh runs
    ▼
Installing (pods: Pending → ContainerCreating)
    │ verify.py polls (timeout: 300s)
    ▼
Running ──── verify.py polls ────► Ready ✓
    │
    │ deploy.sh runs again (idempotent)
    ▼
Still Running (helm upgrade --install = no-op if same version)
```

**Failure transitions**:
- `Installing → Timeout`: verify.py exits 1; agent surfaces error
- `Running → CrashLoopBackOff`: verify.py exits 1 with pod status
- `deploy.sh → HelmError`: script exits 1 with helm error message

---

## Migration Entity (postgres-k8s-setup specific)

The `schema_migrations` table tracked by `migrate.py`:

```
Migration
├── id: serial (auto-increment)
├── filename: string (e.g., "001_create_users.sql")
├── applied_at: timestamp
└── checksum: string (SHA-256 of file content)
```

**Rules**:
- Migrations are applied in ascending filename order (numeric prefix required)
- Once applied, a migration is NEVER re-applied (idempotent by filename)
- Checksum stored for integrity verification (warning if file changed post-apply)

**LearnFlow migration files** (to be created in `postgres-k8s-setup/migrations/`):

| File | Purpose |
|---|---|
| `001_create_schema_migrations.sql` | Tracking table (auto-created by migrate.py) |
| `002_create_users.sql` | User accounts, roles (student/teacher) |
| `003_create_modules.sql` | Curriculum modules and topics |
| `004_create_progress.sql` | Student topic mastery scores |
| `005_create_submissions.sql` | Code submissions and quiz answers |
| `006_create_exercises.sql` | Teacher-generated exercises |
| `007_create_struggles.sql` | Struggle events for teacher alerts |
