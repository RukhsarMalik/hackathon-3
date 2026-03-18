---
description: "Task list for Skills Library — Hackathon III"
---

# Tasks: Skills Library — Hackathon III

**Input**: Design documents from `/specs/001-skills-library/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Organization**: Tasks grouped by user story (US1–US7) to enable independent implementation.
No tests generated (not requested in spec — validation via live script invocation).

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no shared dependencies)
- **[Story]**: US1=kafka-k8s-setup, US2=agents-md-gen, US3=postgres-k8s-setup,
  US4=fastapi-dapr-agent, US5=mcp-code-execution, US6=nextjs-k8s-deploy, US7=docusaurus-deploy

## Path Conventions

All source paths are relative to `skills-library/` repository root:
- Skills: `.claude/skills/<name>/`
- Docs: `docs/`
- Repo root: `./`

---

## Phase 1: Setup (Shared Repository Infrastructure)

**Purpose**: Initialize skills-library repository with correct structure and shared documentation.

- [x] T001 Create skills-library repository structure: mkdir -p .claude/skills/{agents-md-gen,kafka-k8s-setup,postgres-k8s-setup,fastapi-dapr-agent,mcp-code-execution,nextjs-k8s-deploy,docusaurus-deploy}/scripts and mkdir -p docs/
- [x] T002 [P] Write README.md at repository root with overview of all 7 skills, quick-start usage, prerequisites (Minikube/Helm/Docker/Python 3.11), and links to each skill's REFERENCE.md
- [x] T003 [P] Write docs/skill-development-guide.md explaining the SKILL.md + scripts/ + REFERENCE.md pattern, token budget rules, idempotency requirements, and cross-agent validation checklist
- [x] T004 [P] Create .gitignore at repository root ignoring: __pycache__/, *.pyc, .env, /tmp/, *.log, .DS_Store

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared utilities that ALL skills depend on — must be complete before any skill is written.

**⚠️ CRITICAL**: No skill work can begin until this phase is complete.

- [x] T005 Create .claude/skills/common/checks.sh with shared bash functions: check_kubectl() (exits 1 with "✗ kubectl not found — run minikube start"), check_helm(), check_docker(), check_minikube_running() — sourced by all deploy.sh scripts
- [x] T006 [P] Create .claude/skills/common/python_checks.py with shared Python helpers: wait_for_pods(namespace, timeout=300), kubectl_get_json(args), print_success(msg), print_failure(msg) — imported by all verify.py scripts
- [x] T007 [P] Create skills-library/requirements.txt listing: mcp==1.26.0 with comment "# Required for mcp-code-execution skill"
- [x] T008 [P] Verify tool availability script: write .claude/skills/common/preflight.sh that checks kubectl cluster-info, helm version, docker version, python3 --version, goose --version, claude --version — exits 0 if all pass, 1 with list of missing tools

**Checkpoint**: Shared utilities ready — all 7 skills can now be implemented in parallel.

---

## Phase 3: User Story 1 — kafka-k8s-setup (Priority: P1) 🎯 MVP

**Goal**: A single prompt "deploy Kafka on Kubernetes" causes an agent to deploy Kafka via Helm
chart 32.4.3, wait for pods to be Running, and report success — zero manual intervention.

**Independent Test**: `kubectl delete namespace kafka 2>/dev/null; claude` → "deploy Kafka on
Kubernetes" → confirm all pods Running within 5 minutes.

### Implementation for User Story 1

- [x] T009 [US1] Write .claude/skills/kafka-k8s-setup/SKILL.md using exact blueprint from plan.md (name: kafka-k8s-setup, description with trigger phrases, allowed-tools: Bash, When to Use / Instructions / Validation Checklist sections, reference to REFERENCE.md)
- [x] T010 [P] [US1] Write .claude/skills/kafka-k8s-setup/scripts/deploy.sh: source common/checks.sh, call check_kubectl and check_helm, run helm upgrade --install kafka oci://registry-1.docker.io/bitnamicharts/kafka --version 32.4.3 --namespace kafka --create-namespace --set replicaCount=1 --set controller.replicaCount=1 (redirect all output to /tmp/kafka-deploy.log), print "✓ Kafka deployed to namespace 'kafka'" on success
- [x] T011 [P] [US1] Write .claude/skills/kafka-k8s-setup/scripts/verify.py: import common python_checks, poll kubectl get pods -n kafka -o json every 10 seconds until all pods Running, timeout from KAFKA_WAIT_TIMEOUT env (default 300), print "✓ Kafka ready — N/N pods running" or "✗ Timeout: N/M pods running — check /tmp/kafka-deploy.log"
- [x] T012 [US1] Write .claude/skills/kafka-k8s-setup/REFERENCE.md with sections: Chart Version Matrix, KRaft Mode Configuration, Topic Creation Commands (kafka-topics.sh examples), Namespace Management, Minikube Resource Requirements (minimum 2GB RAM for Kafka), Troubleshooting (pod Pending → check resources, ImagePullBackOff → check registry)
- [x] T013 [US1] Make scripts executable: chmod +x .claude/skills/kafka-k8s-setup/scripts/deploy.sh .claude/skills/kafka-k8s-setup/scripts/verify.py
- [x] T014 [US1] Validate kafka-k8s-setup: (a) count tokens in SKILL.md (must be ≤150), (b) run deploy.sh once then again to confirm idempotency, (c) run verify.py and confirm "✓" output, (d) token count SKILL.md: wc -w .claude/skills/kafka-k8s-setup/SKILL.md

**Checkpoint**: kafka-k8s-setup skill is complete and independently testable. Kafka deploys from one prompt.

---

## Phase 4: User Story 2 — agents-md-gen (Priority: P1) 🎯 MVP

**Goal**: A single prompt "create AGENTS.md" causes an agent to inspect the repository and produce
a complete AGENTS.md file with 5 sections — no placeholders, no editing required.

**Independent Test**: `rm -f AGENTS.md; claude` → "create AGENTS.md for this repository" →
confirm AGENTS.md exists with all 5 sections within 60 seconds.

### Implementation for User Story 2

- [x] T015 [US2] Write .claude/skills/agents-md-gen/SKILL.md using exact blueprint from plan.md (name: agents-md-gen, description with trigger phrases, allowed-tools: Bash Read Write, When to Use / Instructions / Validation Checklist, reference to REFERENCE.md)
- [x] T016 [P] [US2] Write .claude/skills/agents-md-gen/scripts/generate.py: accept optional path arg (default cwd), read README.md first paragraph for Repository Purpose, run os.walk 2 levels for Directory Structure, detect conventions from .editorconfig/.eslintrc/pyproject.toml, list .claude/skills/ directories for Skills Available, write AGENTS.md with 5 sections, preserve content between <!-- CUSTOM START --> and <!-- CUSTOM END --> on update, print "✓ AGENTS.md generated — 5 sections"
- [x] T017 [US2] Write .claude/skills/agents-md-gen/REFERENCE.md with sections: AGENTS.md Section Reference, Protected Custom Blocks, Idempotency Behavior (update vs overwrite), Customization Guide, Examples (learnflow-app vs skills-library outputs)
- [x] T018 [US2] Make scripts executable: chmod +x .claude/skills/agents-md-gen/scripts/generate.py
- [x] T019 [US2] Validate agents-md-gen: (a) token count SKILL.md ≤150, (b) run generate.py from skills-library root, (c) confirm AGENTS.md has all 5 required sections, (d) run again and confirm existing content preserved
- [x] T020 [US2] Run agents-md-gen skill on the skills-library repository itself to produce ./AGENTS.md — commit the generated file as the canonical agent onboarding document

**Checkpoint**: agents-md-gen skill complete. AGENTS.md generated and committed to skills-library.

---

## Phase 5: User Story 3 — postgres-k8s-setup (Priority: P2)

**Goal**: A single prompt "deploy PostgreSQL with migrations" deploys the database, applies all
7 LearnFlow schema migration files in order, and confirms all expected tables exist.

**Independent Test**: `kubectl delete namespace postgres 2>/dev/null; claude` →
"deploy PostgreSQL with the LearnFlow schema" → confirm users/progress/submissions tables within 5 minutes.

### Implementation for User Story 3

- [x] T021 [US3] Write .claude/skills/postgres-k8s-setup/SKILL.md using exact blueprint from plan.md (name: postgres-k8s-setup, trigger phrases for deploy/migrate/schema, allowed-tools: Bash, 3-step Instructions for deploy+migrate+verify, Validation Checklist with tables list)
- [x] T022 [P] [US3] Write .claude/skills/postgres-k8s-setup/scripts/deploy.sh: source common/checks.sh, check POSTGRES_PASSWORD env var is set (exit 1 with usage if missing), run helm upgrade --install postgres oci://registry-1.docker.io/bitnamicharts/postgresql --version 18.5.1 --namespace postgres --create-namespace --set auth.postgresPassword=$POSTGRES_PASSWORD (redirect output to /tmp/postgres-deploy.log), print "✓ PostgreSQL deployed to namespace 'postgres'"
- [x] T023 [P] [US3] Write .claude/skills/postgres-k8s-setup/scripts/migrate.py: accept optional migrations-dir arg (default ./migrations), connect via POSTGRES_CONNECTION_STRING env or derive from kubectl port-forward, create schema_migrations table (IF NOT EXISTS), read all *.sql files sorted by filename, skip if filename already in schema_migrations, apply each and record (filename + timestamp + sha256 checksum), print "✓ Migrations complete — N applied, M skipped" or "✗ Migration failed: <filename>: <error>" on failure
- [x] T024 [P] [US3] Write .claude/skills/postgres-k8s-setup/scripts/verify.py: wait for pod Running (poll via common/python_checks.py wait_for_pods), connect and run \dt, check for presence of: users, progress, submissions, exercises, struggles, schema_migrations, print "✓ PostgreSQL ready — N tables verified" or "✗ Missing tables: <list>"
- [x] T025 [P] [US3] Write 7 migration SQL files in .claude/skills/postgres-k8s-setup/migrations/: 001_create_schema_migrations.sql (id serial, filename varchar, applied_at timestamp, checksum varchar), 002_create_users.sql (id, email, role enum student/teacher, created_at), 003_create_modules.sql (id, title, order_num, topics jsonb), 004_create_progress.sql (user_id fk, module_id fk, mastery_score numeric, updated_at), 005_create_submissions.sql (id, user_id fk, code text, result jsonb, submitted_at), 006_create_exercises.sql (id, module_id fk, difficulty, prompt text, solution text), 007_create_struggles.sql (id, user_id fk, type varchar, count int, detected_at)
- [x] T026 [US3] Write .claude/skills/postgres-k8s-setup/REFERENCE.md with sections: Migration File Naming Convention (NNN_description.sql), LearnFlow Schema Reference (table descriptions), Connection String Format, Port-Forward Instructions, Backup and Restore, Idempotency Guarantees, Troubleshooting
- [x] T027 [US3] Make scripts executable: chmod +x .claude/skills/postgres-k8s-setup/scripts/deploy.sh .claude/skills/postgres-k8s-setup/scripts/migrate.py .claude/skills/postgres-k8s-setup/scripts/verify.py
- [x] T028 [US3] Validate postgres-k8s-setup: (a) token count SKILL.md ≤150, (b) deploy + migrate end-to-end, (c) run migrate.py again to confirm idempotency ("0 applied, 7 skipped"), (d) verify.py confirms all 6 tables

**Checkpoint**: postgres-k8s-setup complete. Database deployed and schema seeded from one prompt.

---

## Phase 6: User Story 4 — fastapi-dapr-agent (Priority: P2)

**Goal**: A single prompt "scaffold the triage-service with Dapr" generates a complete service
directory (6 files) with correct service-name substitution, Dapr annotations, and resource limits.

**Independent Test**: `claude` → "scaffold triage-service as a FastAPI app with Dapr" →
confirm services/triage-service/ exists with all 6 files within 30 seconds.

### Implementation for User Story 4

- [x] T029 [US4] Write .claude/skills/fastapi-dapr-agent/SKILL.md using exact blueprint from plan.md (name: fastapi-dapr-agent, trigger phrases for scaffold/create/new microservice, allowed-tools: Bash Write, Instructions with --name arg, Validation Checklist with 4 file checks)
- [x] T030 [P] [US4] Write .claude/skills/fastapi-dapr-agent/scripts/scaffold.py: accept --name (required) and --output-dir (default ./services/<name>) args, generate 6 files substituting <service-name> throughout: (1) main.py with FastAPI app, /health endpoint, Dapr pub/sub subscriber handler, uvicorn start block; (2) requirements.txt with fastapi uvicorn dapr openai; (3) Dockerfile from python:3.11-slim, non-root user (useradd -m appuser), COPY requirements + pip install, COPY main.py, EXPOSE 8000, CMD uvicorn; (4) dapr/pubsub.yaml Dapr component type pubsub.kafka with brokers: kafka.kafka.svc.cluster.local:9092; (5) k8s/deployment.yaml with Dapr annotations (dapr.io/enabled: "true", dapr.io/app-id: <name>, dapr.io/app-port: "8000") and resource limits (requests: cpu 100m/memory 128Mi, limits: cpu 500m/memory 512Mi); (6) k8s/service.yaml ClusterIP on port 8000, print "✓ <name>-service scaffold complete — 6 files created"
- [x] T031 [P] [US4] Write .claude/skills/fastapi-dapr-agent/scripts/verify.py: accept --name arg, check all 6 expected files exist under services/<name>/, run python -c "import sys; sys.path.insert(0,'services/<name>'); import main" to confirm importable, print "✓ <name>-service scaffold verified — all 6 files present" or "✗ Missing: <file-list>"
- [x] T032 [US4] Write .claude/skills/fastapi-dapr-agent/REFERENCE.md with sections: Dapr Component Reference (pubsub/state/binding types), Agent Service Pattern (FastAPI + OpenAI Agents SDK integration), Available Dapr Components for LearnFlow, Kafka pub/sub topic wiring, Resource Sizing Guide, Scaffold File Reference (annotated content of each generated file)
- [x] T033 [US4] Make scripts executable: chmod +x .claude/skills/fastapi-dapr-agent/scripts/scaffold.py .claude/skills/fastapi-dapr-agent/scripts/verify.py
- [x] T034 [US4] Validate fastapi-dapr-agent: (a) token count SKILL.md ≤150, (b) run scaffold.py --name triage-service, (c) run verify.py --name triage-service confirms all 6 files, (d) check Dockerfile has USER appuser (non-root), (e) confirm scaffold is idempotent (run twice, second run overwrites cleanly)

**Checkpoint**: fastapi-dapr-agent complete. Any LearnFlow microservice can be scaffolded from one prompt.

---

## Phase 7: User Story 5 — mcp-code-execution (Priority: P2)

**Goal**: A single prompt "wrap the kubernetes MCP server calls in a script" generates a Python
MCP client that calls the server programmatically and returns ≤5 lines — demonstrating 80–98%
token reduction vs direct MCP invocation.

**Independent Test**: `claude` → "wrap MCP server calls for kubernetes list-pods in a script" →
confirm generated script exists and returns ≤5 lines stdout when run.

### Implementation for User Story 5

- [x] T035 [US5] Write .claude/skills/mcp-code-execution/SKILL.md using exact blueprint from plan.md (name: mcp-code-execution, trigger phrases for wrap/implement/optimize/create MCP client, allowed-tools: Bash Write, Instructions with --server --op --output args, Validation Checklist with 4 checks)
- [x] T036 [P] [US5] Write .claude/skills/mcp-code-execution/scripts/mcp_client.py: accept --server, --op, --output args (all required), generate self-contained Python script at <output> path that uses mcp v1.26.0 (from mcp import ClientSession; from mcp.client.stdio import stdio_client for stdio, or streamable_http_client for HTTP), wraps the call in async run() function, processes result locally inside script (never returns raw data), prints ≤5 line summary, includes "# ---- Filter/aggregate here ----" comment marker for compliance checking, print "✓ MCP client generated at <path> — est. N tokens vs M tokens direct"
- [x] T037 [P] [US5] Write .claude/skills/mcp-code-execution/scripts/verify.py: accept --script <path> arg, check file exists and is executable, check file contains "# ---- Filter/aggregate" marker (pattern compliance), perform static analysis to count expected output lines (look for print() calls), print "✓ MCP client verified — N lines output (token-efficient)" or "✗ Output too verbose: N lines — add filtering before print statements"
- [x] T038 [US5] Write .claude/skills/mcp-code-execution/REFERENCE.md with sections: Token Math Table (before/after comparison: direct MCP 50k tokens vs skill pattern ~110 tokens), MCP SDK Reference (ClientSession, stdio_client, streamable_http_client import examples), Pattern Walkthrough (gdrive → salesforce 50k token example from hackathon brief), Supported MCP Server Types, Aggregation Patterns (filter/group/summarize examples), Error Handling in Scripts
- [x] T039 [US5] Make scripts executable: chmod +x .claude/skills/mcp-code-execution/scripts/mcp_client.py .claude/skills/mcp-code-execution/scripts/verify.py
- [x] T040 [US5] Validate mcp-code-execution: (a) token count SKILL.md ≤150, (b) generate sample client for a mock MCP server (--server mock --op list --output /tmp/test_client.py), (c) run verify.py --script /tmp/test_client.py confirms ≤5 lines, (d) confirm "# ---- Filter/aggregate" marker present in generated script

**Checkpoint**: mcp-code-execution skill complete. MCP Code Execution pattern demonstrated end-to-end.

---

## Phase 8: User Story 6 — nextjs-k8s-deploy (Priority: P3)

**Goal**: A single prompt "deploy the frontend to Kubernetes" builds the Next.js Docker image,
loads it into Minikube, deploys it, and confirms the app is accessible at a local URL.

**Independent Test**: Start from a Next.js project directory. `claude` → "deploy the learnflow
frontend to Kubernetes" → confirm HTTP 200 at local URL within 10 minutes.

### Implementation for User Story 6

- [x] T041 [US6] Write .claude/skills/nextjs-k8s-deploy/SKILL.md using exact blueprint from plan.md (name: nextjs-k8s-deploy, trigger phrases for deploy frontend/Next.js/containerize, allowed-tools: Bash, 3-step Instructions with image-name/app-dir/namespace args, Validation Checklist with pod Running + HTTP 200 checks)
- [x] T042 [P] [US6] Write .claude/skills/nextjs-k8s-deploy/scripts/build.sh: accept $1=image-name $2=app-dir (both required, exit 1 with usage if missing), source common/checks.sh, call check_docker and check_minikube_running, run docker build -t $image_name $app_dir (redirect to /tmp/nextjs-build.log), run minikube image load $image_name, print "✓ Image $image_name built and loaded into Minikube" or "✗ Build failed — see /tmp/nextjs-build.log"
- [x] T043 [P] [US6] Write .claude/skills/nextjs-k8s-deploy/scripts/deploy.sh: accept $1=image-name $2=namespace (default frontend), create namespace via kubectl create namespace $namespace --dry-run=client -o yaml | kubectl apply -f -, apply K8s Deployment manifest (imagePullPolicy: Never, rollingUpdate maxSurge: 1 maxUnavailable: 0, resource limits cpu 200m/1000m memory 256Mi/1Gi) and Service manifest (NodePort) using kubectl apply heredocs, print "✓ Frontend deployed to namespace '$namespace'"
- [x] T044 [P] [US6] Write .claude/skills/nextjs-k8s-deploy/scripts/verify.py: accept namespace arg (default frontend), use wait_for_pods(namespace, timeout=120) from common, get NodePort URL via subprocess minikube service frontend --url -n <namespace>, curl /health endpoint, print "✓ Frontend running — HTTP 200 at <url>" or "✗ Frontend not ready: <reason>"
- [x] T045 [US6] Write .claude/skills/nextjs-k8s-deploy/REFERENCE.md with sections: Dockerfile Template (Next.js multi-stage build), K8s Manifest Templates, imagePullPolicy Explanation, Rolling Update Strategy, NodePort vs Ingress, Monaco Editor Environment Variables, Troubleshooting (ImagePullBackOff, CrashLoopBackOff)
- [x] T046 [US6] Make scripts executable: chmod +x .claude/skills/nextjs-k8s-deploy/scripts/build.sh .claude/skills/nextjs-k8s-deploy/scripts/deploy.sh .claude/skills/nextjs-k8s-deploy/scripts/verify.py
- [x] T047 [US6] Validate nextjs-k8s-deploy: (a) token count SKILL.md ≤150, (b) run deploy.sh then again to confirm rolling update (no downtime), (c) verify.py confirms HTTP 200, (d) confirm imagePullPolicy: Never in embedded manifest

**Checkpoint**: nextjs-k8s-deploy complete. Frontend deployable to K8s from one prompt.

---

## Phase 9: User Story 7 — docusaurus-deploy (Priority: P3)

**Goal**: A single prompt "deploy the documentation site" builds the Docusaurus static site,
packages it as an Nginx container, deploys to Kubernetes namespace `docs`, and confirms HTTP 200.

**Independent Test**: Start from a docs/ directory with docusaurus.config.js. `claude` →
"build and deploy the documentation site" → confirm docs accessible at local URL within 10 minutes.

### Implementation for User Story 7

- [x] T048 [US7] Write .claude/skills/docusaurus-deploy/SKILL.md using exact blueprint from plan.md (name: docusaurus-deploy, trigger phrases for deploy docs/Docusaurus/publish documentation, allowed-tools: Bash, 3-step Instructions with docs-dir arg, 4-item Validation Checklist)
- [x] T049 [P] [US7] Write .claude/skills/docusaurus-deploy/scripts/build.sh: accept $1=docs-dir (default ./docs), source common/checks.sh, call check_docker and check_minikube_running, run cd $docs_dir && npm run build (redirect to /tmp/docusaurus-build.log), write Dockerfile heredoc (FROM nginx:alpine, COPY build/ /usr/share/nginx/html, EXPOSE 80, USER nginx) to $docs_dir/Dockerfile.deploy, run docker build -t docusaurus-site:latest -f $docs_dir/Dockerfile.deploy $docs_dir (redirect to log), run minikube image load docusaurus-site:latest, print "✓ Docusaurus built and image loaded — docusaurus-site:latest ready" or "✗ Build failed — see /tmp/docusaurus-build.log"
- [x] T050 [P] [US7] Write .claude/skills/docusaurus-deploy/scripts/deploy.sh: no args required, create namespace docs via kubectl apply, apply Deployment manifest (docusaurus-site:latest, imagePullPolicy: Never, resource limits cpu 50m/200m memory 64Mi/256Mi) and NodePort Service via kubectl apply heredocs in namespace docs, print "✓ Docs deployed to namespace 'docs'"
- [x] T051 [P] [US7] Write .claude/skills/docusaurus-deploy/scripts/verify.py: use wait_for_pods("docs", timeout=120) from common, get URL via minikube service docusaurus --url -n docs, curl for HTTP 200, print "✓ Docs live at <url> — HTTP 200" or "✗ Docs not accessible: <reason>"
- [x] T052 [US7] Write .claude/skills/docusaurus-deploy/REFERENCE.md with sections: docusaurus.config.js Reference, Navigation Structure for LearnFlow Docs, Search Configuration, K8s Manifest Templates, Custom Dockerfile Options, Adding New Pages, SSL/TLS with cert-manager
- [x] T053 [US7] Make scripts executable: chmod +x .claude/skills/docusaurus-deploy/scripts/build.sh .claude/skills/docusaurus-deploy/scripts/deploy.sh .claude/skills/docusaurus-deploy/scripts/verify.py
- [x] T054 [US7] Validate docusaurus-deploy: (a) token count SKILL.md ≤150, (b) end-to-end build + deploy from docs/ directory, (c) verify.py confirms HTTP 200, (d) run deploy.sh twice to confirm idempotency

**Checkpoint**: docusaurus-deploy complete. Documentation site deployable from one prompt.

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, cross-agent testing, and repository hygiene.

- [x] T055 [P] Token audit: run wc -w .claude/skills/*/SKILL.md for all 7 skills, confirm each is ≤150 words/tokens, fix any violations before submission
- [ ] T056 [P] Idempotency audit: run all 4 deployment scripts (kafka, postgres, nextjs, docusaurus) twice in succession, confirm second run returns identical success messages with zero errors
- [ ] T057 [P] Cross-agent test — Goose: start fresh `goose` session from skills-library root, trigger each of the 7 skills with plain-English prompts, confirm each executes identically to Claude Code results, document any differences
- [ ] T058 Single-prompt autonomy test — Claude Code: start fresh `claude` session with zero context, trigger all 7 skills one by one with single prompts only, confirm zero additional prompts needed for any skill
- [ ] T059 [P] Update skills-library README.md with: cross-agent compatibility confirmation status, final token counts per skill, links to hackathon submission form
- [ ] T060 [P] Refresh AGENTS.md using agents-md-gen skill after all 7 skills are complete (reflects final directory state)
- [ ] T061 Run docs/skill-development-guide.md walkthrough end-to-end: add a hypothetical new skill (e.g., prometheus-grafana-setup stub) following the guide to validate guide accuracy, then remove the stub

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — BLOCKS all skills
- **US1 kafka-k8s-setup (Phase 3)**: Depends on Phase 2 — can start after foundational ✅
- **US2 agents-md-gen (Phase 4)**: Depends on Phase 2 — can start after foundational ✅
- **US3 postgres-k8s-setup (Phase 5)**: Depends on Phase 2 — can start after foundational ✅
- **US4 fastapi-dapr-agent (Phase 6)**: Depends on Phase 2 — can start after foundational ✅
- **US5 mcp-code-execution (Phase 7)**: Depends on Phase 2 — can start after foundational ✅
- **US6 nextjs-k8s-deploy (Phase 8)**: Depends on Phase 2 — can start after foundational ✅
- **US7 docusaurus-deploy (Phase 9)**: Depends on Phase 2 — can start after foundational ✅
- **Polish (Phase 10)**: Depends on ALL skill phases complete

### Within Each User Story Phase

- SKILL.md first (defines the interface)
- Scripts in parallel [P] (different files, no dependencies)
- REFERENCE.md in parallel [P] with scripts
- chmod after scripts written
- Validation last (depends on all files)

### No Cross-Story Dependencies

All 7 skill phases (3–9) are **fully independent** after foundational phase. They can be
implemented in any order or in parallel.

---

## Parallel Execution Example: Phase 3 (kafka-k8s-setup)

```bash
# After T009 (SKILL.md) is done, launch in parallel:
Task T010: "Write scripts/deploy.sh with helm upgrade --install kafka..."
Task T011: "Write scripts/verify.py with pod polling and timeout logic..."
Task T012: "Write REFERENCE.md with chart versions, topic commands, troubleshooting..."
# Then sequentially:
Task T013: "chmod +x both scripts"
Task T014: "Validate: token count + idempotency + single-prompt test"
```

---

## Implementation Strategy

### MVP First (US1 + US2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: kafka-k8s-setup ← **Highest scoring single skill**
4. Complete Phase 4: agents-md-gen ← **Required for AGENTS.md**
5. **STOP and VALIDATE**: Test both on Claude Code AND Goose
6. Submit MVP if time-constrained

### Recommended Delivery Order (Full Submission)

Priority order after MVP:
1. US3 (postgres-k8s-setup) — enables backend services
2. US4 (fastapi-dapr-agent) — enables all 6 LearnFlow microservices
3. US5 (mcp-code-execution) — demonstrates core hackathon thesis (10% weight)
4. US6 (nextjs-k8s-deploy) — frontend for demo
5. US7 (docusaurus-deploy) — documentation (10% weight)

### Parallel Team Strategy

With multiple developers (or parallel agent sessions):
1. All complete Phase 1 + Phase 2 together
2. Once foundational complete, split:
   - Agent A: US1 (kafka) + US3 (postgres)
   - Agent B: US2 (agents-md-gen) + US5 (mcp-code-execution)
   - Agent C: US4 (fastapi-dapr-agent)
   - Agent D: US6 (nextjs) + US7 (docusaurus)

---

## Notes

- No tests generated — validation is via direct script invocation (exit codes + stdout)
- [P] tasks = different files, independent, can launch simultaneously
- Each skill phase checkpoint = independently testable from a fresh agent session
- Commit after each skill validation checkpoint with message: "feat: add <skill-name> skill — validated on Claude Code and Goose"
- Token counting: `wc -w` gives approximate token count (1 word ≈ 1.3 tokens); target ≤150 word-equivalent
- All scripts MUST handle the "Minikube not running" edge case via common/checks.sh
