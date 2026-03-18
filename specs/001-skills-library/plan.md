# Implementation Plan: Skills Library — Hackathon III

**Branch**: `001-skills-library` | **Date**: 2026-03-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-skills-library/spec.md`

---

## Summary

Build seven production-grade, AAIF-standard Skills under `.claude/skills/` that teach Claude Code
and Goose to autonomously deploy cloud-native infrastructure and scaffold microservices. Each Skill
follows the MCP Code Execution pattern: a minimal `SKILL.md` (≤150 tokens) that triggers script
execution, with all heavy logic in `scripts/` (never loaded into context). Skills are the primary
deliverable for Hackathon III — the LearnFlow application is built *using* these skills.

---

## Technical Context

**Language/Version**: Bash 5.x + Python 3.11 (scripts); Markdown (SKILL.md, REFERENCE.md)
**Primary Dependencies**: Helm 3.12+, kubectl 1.28+, Docker 24+, Minikube 1.32+,
  `bitnami/kafka` chart 32.4.3 (Kafka 3.x), `bitnami/postgresql` chart 18.5.1 (PostgreSQL 16),
  `dapr/dapr` chart 1.17, `mcp` Python package 1.26.0 (Python 3.10+)
**Storage**: File-based only — SKILL.md, REFERENCE.md, scripts/ — no runtime database
**Testing**: Manual invocation via `claude` CLI and `goose` CLI; exit-code + stdout assertion
**Target Platform**: Linux/WSL (Bash + Python 3.11); Minikube on Docker driver
**Project Type**: Single library repository (no `src/` — canonical path is `.claude/skills/`)
**Performance Goals**: Each SKILL.md ≤150 tokens; deployment scripts complete ≤10 min on
  4-CPU/8GB Minikube; all scripts return ≤5 lines stdout
**Constraints**: Scripts MUST be idempotent; no hardcoded secrets; cross-compatible with
  Claude Code and Goose; POSIX bash only (no zsh/fish-specific syntax in .sh files)
**Scale/Scope**: 7 skills, ~30 scripts (mix of .sh and .py), 7 SKILL.md files, 7 REFERENCE.md files

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Check | Status |
|---|---|---|
| I. Skills-First | This IS the skills library — every capability is a Skill file | ✅ PASS |
| II. Token Efficiency | All SKILL.md ≤150 tokens; scripts return ≤5 lines; MCP wrapped in mcp_client.py | ✅ PASS |
| III. Agentic Autonomy | Each SKILL.md has `## When to Use` triggers + `## Validation` checklist | ✅ PASS |
| IV. Cross-Agent Portability | `.claude/skills/` path; Goose reads this natively; no agent-specific constructs | ✅ PASS |
| V. Cloud-Native Architecture | Deployment skills enforce K8s/Helm/stateless; resource limits in manifests | ✅ PASS |
| VI. Spec-Driven | spec.md exists (P1 gate), plan.md being written (P2 gate) | ✅ PASS |
| VII. Security & Sandbox | No secrets in scripts; env var injection via K8s Secrets; non-root containers | ✅ PASS |
| VIII. Observability & GitOps | `docusaurus-deploy` delivers docs; `verify.py` scripts provide operational checks | ✅ PASS |

**Gate Result: ALL PASS — proceed to implementation.**

No complexity violations requiring justification.

---

## Project Structure

### Documentation (this feature)

```text
specs/001-skills-library/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output — Skill entity structure
├── quickstart.md        # Phase 1 output — how to use/develop skills
├── contracts/           # Phase 1 output — script I/O contracts per skill
│   ├── agents-md-gen.md
│   ├── kafka-k8s-setup.md
│   ├── postgres-k8s-setup.md
│   ├── fastapi-dapr-agent.md
│   ├── mcp-code-execution.md
│   ├── nextjs-k8s-deploy.md
│   └── docusaurus-deploy.md
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (skills-library repository root)

```text
skills-library/
├── README.md
├── docs/
│   └── skill-development-guide.md
└── .claude/
    └── skills/
        ├── agents-md-gen/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       └── generate.py
        ├── kafka-k8s-setup/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       ├── deploy.sh
        │       └── verify.py
        ├── postgres-k8s-setup/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       ├── deploy.sh
        │       ├── migrate.py
        │       └── verify.py
        ├── fastapi-dapr-agent/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       ├── scaffold.py
        │       └── verify.py
        ├── mcp-code-execution/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       ├── mcp_client.py
        │       └── verify.py
        ├── nextjs-k8s-deploy/
        │   ├── SKILL.md
        │   ├── REFERENCE.md
        │   └── scripts/
        │       ├── build.sh
        │       ├── deploy.sh
        │       └── verify.py
        └── docusaurus-deploy/
            ├── SKILL.md
            ├── REFERENCE.md
            └── scripts/
                ├── build.sh
                ├── deploy.sh
                └── verify.py
```

**Structure Decision**: Non-standard repository — no `src/` directory. The `.claude/skills/`
directory IS the source. This is correct per AAIF standards and both Claude Code and Goose
natively discover skills at this path. Each skill is self-contained: its SKILL.md, scripts,
and REFERENCE.md are co-located under the skill's directory.

---

## Skill Blueprints

### Skill 1: agents-md-gen

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: agents-md-gen
description: >
  Generate or update AGENTS.md for any repository. Inspects directory structure,
  README, and .claude/skills/ to produce complete agent onboarding documentation.
  Use when: "create AGENTS.md", "generate AGENTS.md", "update agent onboarding",
  "generate agent context file", "create AGENTS file"
allowed-tools: Bash, Read, Write
---

# AGENTS.md Generator

## When to Use
- Starting a new repository agents will work in
- Updating agent context after adding new skills or services

## Instructions
1. Run: `python .claude/skills/agents-md-gen/scripts/generate.py`
2. Review the generated `AGENTS.md` at repository root
3. Confirm output: "✓ AGENTS.md generated"

## Validation Checklist
- [ ] AGENTS.md exists at repository root
- [ ] Contains sections: Repository Purpose, Directory Structure, Key Conventions, Skills Available
- [ ] No placeholder text remains

See [REFERENCE.md](./REFERENCE.md) for section customization options.
```

**Token budget**: ~105 tokens

**scripts/generate.py contract**:
- Input: current working directory (auto-detected)
- Reads: README.md, directory tree (2 levels), .claude/skills/ listing
- Output stdout: `✓ AGENTS.md generated — N sections` (success) or `✗ Error: <message>` (fail)
- Exit code: 0 (success), 1 (failure)
- Side effect: writes `AGENTS.md` at cwd root; updates if exists, preserving `<!-- CUSTOM -->` blocks

**REFERENCE.md sections**: Overview, Section Reference, Customization, Protected Sections,
  Idempotency Behavior, Examples

---

### Skill 2: kafka-k8s-setup

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: kafka-k8s-setup
description: >
  Deploy Apache Kafka on Kubernetes using Bitnami Helm chart (chart 32.4.3, Kafka 3.x).
  Creates namespace, installs chart, verifies all pods running. Idempotent.
  Use when: "deploy Kafka", "install Kafka", "set up Kafka on Kubernetes",
  "configure event streaming", "set up message broker", "set up pub/sub infrastructure"
allowed-tools: Bash
---

# Kafka Kubernetes Setup

## When to Use
- Setting up event-driven microservices infrastructure
- User says "deploy Kafka", "install Kafka", "set up Kafka on K8s"

## Instructions
1. Deploy: `bash .claude/skills/kafka-k8s-setup/scripts/deploy.sh`
2. Verify: `python .claude/skills/kafka-k8s-setup/scripts/verify.py`
3. Report output to user

## Validation Checklist
- [ ] All Kafka pods in Running state
- [ ] Namespace `kafka` exists
- [ ] Broker responds to list-topics command

See [REFERENCE.md](./REFERENCE.md) for topic creation and configuration options.
```

**Token budget**: ~110 tokens

**scripts/deploy.sh contract**:
- Input: none (uses pinned chart version 32.4.3 with replicaCount=1)
- Helm command: `helm upgrade --install kafka oci://registry-1.docker.io/bitnamicharts/kafka --version 32.4.3 --namespace kafka --create-namespace --set replicaCount=1 --set controller.replicaCount=1`
- Output stdout: `✓ Kafka deployed to namespace 'kafka'` or `✗ Helm install failed: <reason>`
- Redirects: all helm/kubectl verbose output to `/tmp/kafka-deploy.log`

**scripts/verify.py contract**:
- Polls `kubectl get pods -n kafka -o json` until all phases == "Running"
- Timeout: 300 seconds (configurable via KAFKA_WAIT_TIMEOUT env var)
- Output stdout: `✓ Kafka ready — N/N pods running` or `✗ Timeout: N/M pods running`
- Exit code: 0 (all running), 1 (timeout/error)

**REFERENCE.md sections**: Chart Version Matrix, Topic Creation Commands, Configuration Options,
  Kraft vs ZooKeeper Mode, Minikube Resource Requirements, Troubleshooting

---

### Skill 3: postgres-k8s-setup

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: postgres-k8s-setup
description: >
  Deploy PostgreSQL on Kubernetes (Bitnami chart 18.5.1, PostgreSQL 16) and run
  numbered schema migrations. Idempotent — skips applied migrations.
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
- [ ] Tables exist: users, progress, submissions, schema_migrations

See [REFERENCE.md](./REFERENCE.md) for migration file format and schema details.
```

**Token budget**: ~115 tokens

**scripts/deploy.sh contract**:
- Helm: `helm upgrade --install postgres oci://registry-1.docker.io/bitnamicharts/postgresql --version 18.5.1 --namespace postgres --create-namespace --set auth.postgresPassword=$POSTGRES_PASSWORD`
- POSTGRES_PASSWORD from env var (must be set before calling)
- Output: `✓ PostgreSQL deployed to namespace 'postgres'` or error

**scripts/migrate.py contract**:
- Reads `./migrations/*.sql` files in numeric order (e.g., `001_create_users.sql`)
- Connects via `POSTGRES_CONNECTION_STRING` env var
- Creates `schema_migrations` table on first run
- Skips already-applied migrations (idempotent)
- Output: `✓ Migrations complete — N applied, M skipped` or `✗ Migration failed: <filename>: <error>`

**scripts/verify.py contract**:
- Confirms pod Running + tables exist via `kubectl exec` + `psql -c "\dt"`
- Output: `✓ PostgreSQL ready — N tables verified` or `✗ Missing tables: <list>`

**REFERENCE.md sections**: Migration File Naming Convention, Schema Reference (LearnFlow tables),
  Connection String Format, Backup & Restore, Upgrade Path, Troubleshooting

---

### Skill 4: fastapi-dapr-agent

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: fastapi-dapr-agent
description: >
  Scaffold a FastAPI microservice with Dapr sidecar configuration, Dockerfile, and
  Kubernetes deployment manifest. Pass --name <service-name> to customize all files.
  Use when: "scaffold service", "create FastAPI service", "new microservice",
  "scaffold [name]-service", "create agent service with Dapr", "set up triage service"
allowed-tools: Bash, Write
---

# FastAPI + Dapr Service Scaffold

## When to Use
- Creating a new backend microservice for LearnFlow
- User says "scaffold [name]-service", "create FastAPI service with Dapr"

## Instructions
1. Scaffold: `python .claude/skills/fastapi-dapr-agent/scripts/scaffold.py --name <service-name>`
2. Verify: `python .claude/skills/fastapi-dapr-agent/scripts/verify.py --name <service-name>`
3. Confirm "✓ [name]-service scaffold complete — N files created"

## Validation Checklist
- [ ] main.py, requirements.txt, Dockerfile exist in services/<name>/
- [ ] dapr/ directory with pubsub.yaml component exists
- [ ] k8s/deployment.yaml with Dapr annotations and resource limits exists
- [ ] App starts: `cd services/<name> && python -c "import main"` succeeds

See [REFERENCE.md](./REFERENCE.md) for Dapr component configuration and agent patterns.
```

**Token budget**: ~125 tokens

**scripts/scaffold.py contract**:
- Input: `--name <service-name>` (required arg)
- Generates at `services/<name>/`: `main.py`, `requirements.txt`, `Dockerfile`,
  `dapr/pubsub.yaml`, `k8s/deployment.yaml`, `k8s/service.yaml`
- All files substitute `<service-name>` throughout (app name, Docker image tag, K8s labels)
- Dapr annotations in deployment.yaml: `dapr.io/enabled: "true"`, `dapr.io/app-id: <name>`,
  `dapr.io/app-port: "8000"`
- Resource limits: `requests: {cpu: 100m, memory: 128Mi}`, `limits: {cpu: 500m, memory: 512Mi}`
- Output: `✓ <name>-service scaffold complete — 6 files created` or `✗ Error: <reason>`

**scripts/verify.py contract**:
- Input: `--name <service-name>` (required arg)
- Checks all 6 expected files exist; runs `python -c "import main"` in service dir
- Output: `✓ <name>-service scaffold verified` or `✗ Missing: <file-list>`

**REFERENCE.md sections**: Dapr Component Reference, Agent Service Pattern (FastAPI + OpenAI SDK),
  Available Dapr Components (pubsub, state, binding), Kafka Integration via Dapr,
  Kubernetes Resource Sizing, Scaffold File Reference

---

### Skill 5: mcp-code-execution

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: mcp-code-execution
description: >
  Generate a Python MCP client script that wraps MCP server calls for token-efficient
  execution. Filters results in-script; returns ≤5-line summary to agent context.
  Use when: "wrap MCP calls", "implement MCP code execution pattern", "optimize MCP token usage",
  "create MCP client script", "reduce MCP context bloat", "MCP code execution pattern"
allowed-tools: Bash, Write
---

# MCP Code Execution Pattern

## When to Use
- Wrapping any MCP server tool call in a script
- User says "wrap MCP calls", "MCP code execution", "create MCP client for <server>"

## Instructions
1. Generate: `python .claude/skills/mcp-code-execution/scripts/mcp_client.py --server <name> --op <operation> --output <output-path>`
2. Verify: `python .claude/skills/mcp-code-execution/scripts/verify.py --script <output-path>`
3. Confirm "✓ MCP client script generated and verified"

## Validation Checklist
- [ ] Generated script exists at specified output path
- [ ] Script is executable and calls MCP server programmatically
- [ ] Output filtered to ≤5 lines (token-efficient)
- [ ] Verified: script returns minimal result, not raw tool output

See [REFERENCE.md](./REFERENCE.md) for MCP server integration patterns and token math.
```

**Token budget**: ~120 tokens

**scripts/mcp_client.py contract**:
- Input: `--server <name>`, `--op <operation>`, `--output <path>` flags
- Uses `mcp` Python package v1.26.0 (`from mcp import ClientSession; from mcp.client.stdio import stdio_client`)
- Generates a self-contained Python script at `<output>` that: (a) creates MCP session, (b) calls the operation, (c) filters/aggregates locally, (d) prints ≤5 lines
- Output: `✓ MCP client generated at <path> — estimated N tokens vs M tokens direct` or error

**scripts/verify.py contract**:
- Input: `--script <path>` pointing to the generated client script
- Runs the generated script in dry-run mode; checks line count of stdout ≤ 5
- Output: `✓ MCP client verified — N lines output (token-efficient)` or `✗ Output too verbose: N lines`

**REFERENCE.md sections**: Token Math (before/after comparison table), MCP SDK Reference,
  Pattern Walkthrough (gdrive example), Supported MCP Server Types, Error Handling in Scripts,
  Advanced: Aggregation Patterns

---

### Skill 6: nextjs-k8s-deploy

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: nextjs-k8s-deploy
description: >
  Build a Next.js application Docker image and deploy it to Kubernetes on Minikube.
  Uses minikube image load (no external registry needed). Idempotent rolling updates.
  Use when: "deploy frontend", "deploy Next.js", "containerize Next.js app",
  "deploy learnflow frontend", "push frontend to Kubernetes", "update frontend deployment"
allowed-tools: Bash
---

# Next.js Kubernetes Deploy

## When to Use
- Deploying or updating the LearnFlow Next.js frontend
- User says "deploy frontend", "deploy Next.js app to K8s"

## Instructions
1. Build image: `bash .claude/skills/nextjs-k8s-deploy/scripts/build.sh <image-name> <app-dir>`
2. Deploy: `bash .claude/skills/nextjs-k8s-deploy/scripts/deploy.sh <image-name> <namespace>`
3. Verify: `python .claude/skills/nextjs-k8s-deploy/scripts/verify.py <namespace>`

## Validation Checklist
- [ ] Docker image built and loaded into Minikube
- [ ] Pod in Running state in target namespace
- [ ] /health endpoint returns HTTP 200

See [REFERENCE.md](./REFERENCE.md) for Ingress, NodePort, and Monaco Editor configuration.
```

**Token budget**: ~115 tokens

**scripts/build.sh contract**:
- Input: `$1=<image-name>`, `$2=<app-dir>` (path to Next.js project)
- Runs `docker build -t <image-name> <app-dir>`; then `minikube image load <image-name>`
- imagePullPolicy in generated manifests: `Never` (Minikube local images)
- Output: `✓ Image <image-name> built and loaded into Minikube` or error message
- Redirects: Docker build output to `/tmp/nextjs-build.log`

**scripts/deploy.sh contract**:
- Input: `$1=<image-name>`, `$2=<namespace>` (default: `frontend`)
- Applies `k8s/frontend-deployment.yaml` and `k8s/frontend-service.yaml` (templates embedded in skill)
- Uses `kubectl apply` for idempotent updates; rolling update strategy
- Output: `✓ Frontend deployed to namespace '<namespace>'` or error

**scripts/verify.py contract**:
- Input: `<namespace>` positional arg (default: `frontend`)
- Checks pod Running; runs `curl -s -o /dev/null -w "%{http_code}" $(minikube service frontend --url)/health`
- Output: `✓ Frontend running — HTTP 200 at <url>` or `✗ Frontend not ready: <reason>`

**REFERENCE.md sections**: Dockerfile Template, K8s Manifest Templates, Ingress vs NodePort,
  Monaco Editor Configuration, Environment Variables, Rolling Update Strategy, Troubleshooting

---

### Skill 7: docusaurus-deploy

**SKILL.md** (complete, copy-paste ready):

```markdown
---
name: docusaurus-deploy
description: >
  Build and deploy a Docusaurus documentation site to Kubernetes. Runs npm build,
  creates Docker image, deploys to K8s, confirms docs accessible at local URL.
  Use when: "deploy docs", "build documentation site", "deploy Docusaurus",
  "publish documentation", "update docs site", "deploy LearnFlow documentation"
allowed-tools: Bash
---

# Docusaurus Deploy

## When to Use
- Building and deploying the LearnFlow documentation site
- User says "deploy docs", "build Docusaurus", "publish documentation"

## Instructions
1. Build: `bash .claude/skills/docusaurus-deploy/scripts/build.sh <docs-dir>`
2. Deploy: `bash .claude/skills/docusaurus-deploy/scripts/deploy.sh`
3. Verify: `python .claude/skills/docusaurus-deploy/scripts/verify.py`

## Validation Checklist
- [ ] npm build succeeded (check /tmp/docusaurus-build.log)
- [ ] Docker image built and loaded into Minikube
- [ ] Pod in Running state in namespace `docs`
- [ ] Documentation site accessible at local URL (HTTP 200)

See [REFERENCE.md](./REFERENCE.md) for navigation, search config, and custom pages.
```

**Token budget**: ~115 tokens

**scripts/build.sh contract**:
- Input: `$1=<docs-dir>` (path to Docusaurus project; default `./docs`)
- Runs `npm run build` in docs dir (output to `/tmp/docusaurus-build.log`)
- Builds Docker image `docusaurus-site:latest`; loads into Minikube
- Output: `✓ Docusaurus built and image loaded` or `✗ Build failed — see /tmp/docusaurus-build.log`

**scripts/deploy.sh contract**:
- Applies embedded K8s manifest: Deployment + Service in namespace `docs`
- imagePullPolicy: Never; resource limits set
- Output: `✓ Docs deployed to namespace 'docs'`

**scripts/verify.py contract**:
- Polls pod status; fetches docs URL via `minikube service docusaurus --url`
- Output: `✓ Docs live at <url> — HTTP 200` or `✗ Docs not accessible: <reason>`

**REFERENCE.md sections**: docusaurus.config.js Reference, Navigation Structure, Search
  Configuration, K8s Manifest Templates, Custom Dockerfile, SSL/TLS Options

---

## Architecture Decisions

### Decision 1: Bitnami OCI Registry vs Helm Repo
- **Chosen**: `oci://registry-1.docker.io/bitnamicharts/` (OCI-based, no `helm repo add` needed)
- **Kafka chart**: 32.4.3 (pinned) — Kafka 3.x, KRaft mode
- **PostgreSQL chart**: 18.5.1 (pinned) — PostgreSQL 16
- **Rationale**: OCI registries are Helm 3.8+ native; no mutable `helm repo update` step needed;
  pinned versions ensure reproducible deployments across sessions

### Decision 2: Script Output Capture Strategy
- **Chosen**: Redirect verbose output to `/tmp/<skill>-<action>.log`; print 1-line summary to stdout
- **Rationale**: Satisfies token efficiency principle (≤5 lines to agent context); logs available
  for debugging via `cat /tmp/kafka-deploy.log` if needed

### Decision 3: Idempotency Pattern
- **Chosen**: `helm upgrade --install` for Helm deployments; `kubectl apply` for manifests;
  `IF NOT EXISTS` for SQL migrations tracked in `schema_migrations` table
- **Rationale**: Idempotency is a constitution principle (Principle III); these patterns are
  industry standard and work without pre-checking existing state

### Decision 4: Python MCP Client Library
- **Chosen**: `mcp` v1.26.0 from PyPI (`pip install mcp`)
- **Rationale**: Official Anthropic MCP SDK; supports both stdio and HTTP transports;
  Python 3.10+ compatible; actively maintained

### Decision 5: Minikube Image Strategy
- **Chosen**: `minikube image load <name>` + `imagePullPolicy: Never` in all K8s manifests
- **Rationale**: No external registry required for local development; `minikube image load`
  is the official Minikube pattern for using local images

---

## Constitution Check (Post-Design Re-evaluation)

All 8 principles continue to pass after Phase 1 design. No new violations introduced.

📋 Architectural decision detected: Bitnami OCI registry with pinned chart versions vs
helm repo with floating versions — Document reasoning and tradeoffs? Run `/sp.adr bitnami-chart-versioning`
