# Feature Specification: Skills Library — Hackathon III

**Feature Branch**: `001-skills-library`
**Created**: 2026-03-08
**Status**: Draft

---

## Overview

The Skills Library is a repository (`skills-library/`) containing seven reusable, self-contained
AI agent Skills built with the MCP Code Execution pattern. Each Skill teaches Claude Code and
Goose how to perform a specific cloud-native engineering task autonomously: from generating
project documentation to deploying Kubernetes infrastructure and scaffolding microservices.

The Skills are the primary deliverable for Hackathon III. The LearnFlow application is built
*using* these Skills — judges will test Skills directly against both Claude Code and Goose.

---

## User Scenarios & Testing

### User Story 1 — Agent Deploys Kafka from a Single Prompt (Priority: P1)

A developer working on LearnFlow tells Claude Code or Goose: "Set up Kafka on Kubernetes."
The agent automatically loads the `kafka-k8s-setup` skill, runs the deployment and verification
scripts without any manual guidance, and returns a single confirmation line. The developer never
touches Helm or kubectl directly.

**Why this priority**: Kafka is the backbone of LearnFlow's event-driven architecture. Without it
no other service can communicate asynchronously. This skill is also the clearest demonstration
of the Skills-over-MCP-Bloat value proposition and carries direct hackathon scoring weight.

**Independent Test**: Wipe the Kafka namespace, issue one prompt to a fresh agent session with the
skills-library loaded, and confirm Kafka pods are Running within 5 minutes — zero additional prompts.

**Acceptance Scenarios**:

1. **Given** Minikube is running with no Kafka installation, **When** an agent receives the prompt
   "deploy Kafka on Kubernetes", **Then** the agent invokes `deploy.sh`, all Kafka pods reach
   Running state, and the agent outputs "✓ Kafka deployed — N pods running".
2. **Given** Kafka is already deployed, **When** an agent runs the skill again, **Then** the script
   completes idempotently (no duplicate installation error) and the agent confirms existing state.
3. **Given** insufficient cluster resources, **When** the deploy script runs, **Then** `verify.py`
   exits non-zero with a clear message ("✗ 0/3 pods running — check resources") and the agent
   surfaces the error without crashing.

---

### User Story 2 — Agent Generates AGENTS.md for Any Repo (Priority: P1)

A developer says "generate AGENTS.md for this repository." The `agents-md-gen` skill runs
`generate.py`, which inspects the repository structure and produces a complete `AGENTS.md`
file describing conventions, directory layout, and agent onboarding instructions.
The developer reviews and commits without editing.

**Why this priority**: `AGENTS.md` is required in both `skills-library` and `learnflow-app`
before any agent can work effectively. It enables all subsequent agentic work and is evaluated
under the Spec-Kit Plus usage criterion.

**Independent Test**: Run in a repository with no `AGENTS.md`. Issue one prompt. Confirm a valid,
non-placeholder `AGENTS.md` exists at repository root within 60 seconds.

**Acceptance Scenarios**:

1. **Given** a repository with source files and README, **When** an agent receives "create
   AGENTS.md", **Then** `generate.py` produces `AGENTS.md` with sections: Repository Purpose,
   Directory Structure, Key Conventions, Skills Available, and Getting Started.
2. **Given** an existing `AGENTS.md`, **When** the skill is re-invoked, **Then** the script
   updates rather than overwrites, preserving existing manual edits in a protected section.

---

### User Story 3 — Agent Deploys PostgreSQL and Runs Migrations (Priority: P2)

A developer prompts "set up PostgreSQL on Kubernetes with the LearnFlow schema."
The `postgres-k8s-setup` skill deploys the database, waits for it to be ready, runs all
schema migration files in order, and confirms the schema is correct — all from one prompt.

**Why this priority**: PostgreSQL stores user progress, code submissions, and quiz results.
It must be ready before any backend service can be deployed. Migration automation prevents
schema drift between environments.

**Independent Test**: Delete the PostgreSQL namespace. Issue one prompt. Confirm the `users`,
`progress`, and `submissions` tables exist in the database within 5 minutes.

**Acceptance Scenarios**:

1. **Given** no PostgreSQL in the cluster, **When** an agent receives "deploy PostgreSQL with
   migrations", **Then** `deploy.sh` installs the database, `migrate.py` applies all SQL files
   in numbered order, and `verify.py` confirms all expected tables exist.
2. **Given** migrations have already run, **When** `migrate.py` runs again, **Then** it skips
   already-applied migrations and confirms "✓ Schema up to date — N migrations applied".
3. **Given** a failing migration file, **When** `migrate.py` encounters the error, **Then** it
   rolls back the failed migration, outputs the error with the file name, and exits non-zero.

---

### User Story 4 — Agent Scaffolds a FastAPI Microservice with Dapr (Priority: P2)

A developer says "scaffold the triage-service as a FastAPI app with Dapr."
The `fastapi-dapr-agent` skill generates a complete service directory with FastAPI application
code, Dapr component YAML files, Dockerfile, Kubernetes deployment manifest, and requirements.
The agent confirms the scaffold is ready to customize.

**Why this priority**: LearnFlow has six AI agent microservices. Scaffolding each from scratch
manually would violate the hackathon's "no manual code" rule. This skill is the multiplier that
makes all backend services buildable via a single prompt each.

**Independent Test**: Run in an empty directory with a service name argument. Confirm a runnable
FastAPI app with Dapr sidecar configuration exists within 30 seconds.

**Acceptance Scenarios**:

1. **Given** a service name (e.g., "triage-service"), **When** an agent runs the skill,
   **Then** `scaffold.py` creates: `main.py`, `requirements.txt`, `Dockerfile`, `dapr/`
   component directory, and `k8s/deployment.yaml` — all with correct service name substituted.
2. **Given** the scaffold exists, **When** an agent runs `verify.py`, **Then** it confirms
   all required files are present and the app starts without import errors.

---

### User Story 5 — Agent Wraps Any MCP Call in Code-Execution Pattern (Priority: P2)

A developer says "wrap the Kubernetes MCP server calls in a code-execution script."
The `mcp-code-execution` skill generates a `mcp_client.py` wrapper that calls the MCP server
programmatically, filters results inside the script, and returns only the minimal output to
the agent — demonstrating the 80–98% token reduction pattern.

**Why this priority**: This skill embodies the core hackathon thesis: MCP calls wrapped in
scripts vs. direct tool invocation. It carries 10% evaluation weight (MCP Integration criterion)
and provides the pattern template that all other skills follow.

**Independent Test**: Point the skill at a sample MCP server. Confirm the generated script
returns only a 1–2 line result instead of the full MCP tool output.

**Acceptance Scenarios**:

1. **Given** an MCP server endpoint and operation name, **When** an agent invokes the skill,
   **Then** `mcp_client.py` is generated that calls the server, processes results locally, and
   returns a filtered summary (≤5 lines).
2. **Given** the generated `mcp_client.py`, **When** `verify.py` runs it against a live MCP
   server, **Then** it outputs "✓ MCP client working — returned N bytes (filtered to M lines)".

---

### User Story 6 — Agent Containerizes and Deploys Next.js Frontend (Priority: P3)

A developer says "deploy the LearnFlow frontend to Kubernetes." The `nextjs-k8s-deploy` skill
builds a Docker image of the Next.js app, pushes it to the local Minikube registry, applies
Kubernetes manifests, and confirms the frontend is accessible via a NodePort or Ingress URL.

**Why this priority**: The frontend depends on all backend services being ready. It is developed
after core infrastructure but is essential for the final LearnFlow demo.

**Independent Test**: Start with a `frontend/` directory containing a Next.js app. Issue one
prompt. Confirm the app is accessible at a local URL within 10 minutes.

**Acceptance Scenarios**:

1. **Given** a Next.js project directory, **When** an agent runs the skill, **Then** `build.sh`
   builds and tags the Docker image, `deploy.sh` applies K8s manifests, and `verify.py`
   confirms the pod is Running and the `/health` route returns HTTP 200.
2. **Given** the deployment exists, **When** the skill is re-run with updated code,
   **Then** `deploy.sh` performs a rolling update without downtime.

---

### User Story 7 — Agent Builds and Deploys Documentation Site (Priority: P3)

A developer says "deploy the Docusaurus documentation site." The `docusaurus-deploy` skill
builds the static Docusaurus site, packages it as a container, deploys it to Kubernetes,
and confirms the docs are accessible. All documentation is generated from the skill itself.

**Why this priority**: Documentation carries 10% evaluation weight. The Docusaurus site must
be live and comprehensive as part of the submission.

**Independent Test**: Run in a repository with a `docs/` directory. Issue one prompt. Confirm
the documentation site is accessible at a local URL within 10 minutes.

**Acceptance Scenarios**:

1. **Given** a `docs/docusaurus.config.js` file, **When** an agent runs the skill, **Then**
   `build.sh` produces static assets, `deploy.sh` deploys to K8s, and `verify.py` confirms
   HTTP 200 at the docs URL.

---

### Edge Cases

- What happens when Minikube is not running when a deployment skill is invoked? Scripts must
  detect cluster unavailability and exit with actionable error ("✗ kubectl: connection refused —
  run `minikube start`"), not a cryptic stack trace.
- What happens when a Helm chart version is not available? `deploy.sh` must pin specific chart
  versions (no `latest`), and `verify.py` must confirm the expected version is installed.
- What happens when a skill is invoked with a missing required argument (e.g., service name
  for `fastapi-dapr-agent`)? The script must exit non-zero with usage instructions.
- What happens when `generate.py` (agents-md-gen) runs on a repository with no source files?
  It must produce a valid minimal `AGENTS.md` with appropriate placeholder sections.
- What happens when Docker daemon is not accessible during `nextjs-k8s-deploy`? `build.sh`
  must detect the error and output a clear remediation step.

---

## Requirements

### Functional Requirements

**Repository Structure**

- **FR-001**: The `skills-library` repository MUST contain exactly `.claude/skills/<skill-name>/`
  directories as the canonical location for all skills — no other skills locations.
- **FR-002**: Every skill directory MUST contain `SKILL.md` (required), `scripts/` directory
  (required), and optionally `REFERENCE.md`.
- **FR-003**: `SKILL.md` MUST include YAML frontmatter with `name`, `description`, and
  `allowed-tools` fields, followed by `## When to Use`, `## Instructions`, and
  `## Validation Checklist` sections.
- **FR-004**: All scripts in `scripts/` MUST be executable (`chmod +x`) and runnable without
  manual configuration beyond environment prerequisites (Minikube running, Helm installed, etc.).

**Token Efficiency**

- **FR-005**: Each `SKILL.md` MUST contain ≤150 tokens of instruction content
  (YAML frontmatter + markdown body).
- **FR-006**: Scripts MUST return ≤5 lines of output to the agent context on success;
  verbose logs MUST be redirected to a file or suppressed.
- **FR-007**: `REFERENCE.md` files MUST NOT be loaded automatically; they MUST only be
  referenced by name in `SKILL.md` for on-demand consultation.

**Skill-Specific Requirements**

- **FR-008**: `agents-md-gen/scripts/generate.py` MUST auto-detect directory structure,
  existing README content, and existing `.claude/skills/` to populate `AGENTS.md` sections.
- **FR-009**: `kafka-k8s-setup/scripts/deploy.sh` MUST use a pinned Bitnami Helm chart version
  and create the `kafka` namespace idempotently.
- **FR-010**: `kafka-k8s-setup/scripts/verify.py` MUST poll until all pods are Running
  (with configurable timeout, default 300 seconds) before reporting success.
- **FR-011**: `postgres-k8s-setup/scripts/migrate.py` MUST apply migration files in numeric
  order, track applied migrations in a `schema_migrations` table, and skip already-applied ones.
- **FR-012**: `fastapi-dapr-agent/scripts/scaffold.py` MUST accept a `--name <service-name>`
  argument and substitute it throughout all generated files.
- **FR-013**: `mcp-code-execution/scripts/mcp_client.py` MUST demonstrate the pattern:
  call MCP server → filter/aggregate locally → return ≤5-line summary.
- **FR-014**: `nextjs-k8s-deploy/scripts/build.sh` MUST use `minikube image load` to avoid
  external registry requirements during local development.
- **FR-015**: `docusaurus-deploy/scripts/build.sh` MUST run `npm run build` and capture
  output in a log file, reporting only success/failure to the agent.

**Cross-Agent Compatibility**

- **FR-016**: All skills MUST be verified to work on both Claude Code and Goose using the
  same `.claude/skills/` directory path without modification.
- **FR-017**: `SKILL.md` `description` field MUST include trigger phrases specific enough
  for both agents to auto-select the correct skill without disambiguation prompts.

**Idempotency**

- **FR-018**: All deployment scripts (`deploy.sh`) MUST be idempotent — running twice on
  an already-deployed resource MUST complete without error and confirm existing state.

### Key Entities

- **Skill**: A directory under `.claude/skills/<name>/` containing `SKILL.md`, `scripts/`,
  and optionally `REFERENCE.md`. Has a name, description, trigger phrases, allowed tools,
  instructions, and validation checklist.
- **Script**: An executable file (`*.sh` or `*.py`) inside a skill's `scripts/` directory.
  Has a defined input contract (arguments/env vars) and output contract (exit code + ≤5 lines stdout).
- **REFERENCE.md**: Optional deep-documentation file within a skill directory, containing
  configuration options, troubleshooting guides, and advanced usage. Never auto-loaded.
- **skills-library repository**: The top-level git repository housing all skills, with a
  `README.md` and optional `docs/skill-development-guide.md`.

---

## Success Criteria

### Measurable Outcomes

- **SC-001**: Each of the 7 required skills, when triggered by a single plain-language prompt,
  completes its task end-to-end without any additional prompts or manual steps (zero-intervention
  autonomy confirmed for each skill).
- **SC-002**: SKILL.md files each return ≤150 tokens in context when triggered; verified by
  token counting the SKILL.md content before submission.
- **SC-003**: All 7 skills execute successfully on both Claude Code and Goose using identical
  prompts and the same `.claude/skills/` directory — cross-agent compatibility confirmed.
- **SC-004**: Deployment skills (`kafka-k8s-setup`, `postgres-k8s-setup`, `nextjs-k8s-deploy`,
  `docusaurus-deploy`) complete from cold start to verified-running state in under 10 minutes
  on a 4-CPU/8GB Minikube cluster.
- **SC-005**: Migration skill (`postgres-k8s-setup`) is idempotent — running twice produces
  identical database state with no errors on the second run.
- **SC-006**: The skills-library `README.md` and `docs/skill-development-guide.md` are
  complete enough that a new developer can add a new skill without consulting the author.
- **SC-007**: The full hackathon evaluation rubric scoring: Skills Autonomy (15%) + Token
  Efficiency (10%) + Cross-Agent Compatibility (5%) = 30% of total score is achievable
  through this library alone.

### Assumptions

- Minikube is running with `--cpus=4 --memory=8192` on the developer's machine before any
  deployment skill is invoked. Skills will document this as a prerequisite but will not
  start Minikube automatically.
- Docker daemon is accessible and the developer has run `eval $(minikube docker-env)` or
  equivalent before running image-build scripts.
- Helm 3.x and kubectl are installed and configured to point at the Minikube cluster.
- Python 3.9+ is available in PATH for all Python scripts.
- All skills target Minikube (local) as the primary deployment environment; cloud deployment
  is handled in a separate phase.
- The `REFERENCE.md` for each skill will be produced as part of implementation but its
  content is not constrained by this spec — it is a living document.
