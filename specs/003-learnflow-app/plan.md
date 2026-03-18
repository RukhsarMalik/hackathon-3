# Implementation Plan: LearnFlow — AI-Powered Python Tutoring Platform

**Branch**: `003-learnflow-app` | **Date**: 2026-03-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-learnflow-app/spec.md`

## Summary

Build the LearnFlow platform — an AI-powered Python tutoring system — entirely via autonomous agent skills from the skills-library. Six FastAPI + Dapr microservices (triage, concepts, code-review, debug, exercise, progress) are scaffolded by the `fastapi-dapr-agent` skill, infrastructure deployed by `kafka-k8s-setup` and `postgres-k8s-setup`, frontend by `nextjs-k8s-deploy`, MCP integration by `mcp-code-execution`, and documentation by `docusaurus-deploy`. No manual code writing for infrastructure or scaffolding steps — all via single-prompt skill invocations.

## Technical Context

**Language/Version**: Python 3.11 (FastAPI services); TypeScript/Next.js 14 (frontend); Bash 5.x + Python 3.11 (skill scripts)
**Primary Dependencies**: FastAPI + Dapr sidecar + OpenAI Agents SDK (services); Next.js + Monaco Editor + Better Auth (frontend); Apache Kafka (Bitnami Helm 32.4.3); PostgreSQL 16 (Bitnami Helm 18.5.1); Kong API Gateway; Prometheus; Dapr 1.13+
**Storage**: PostgreSQL — `users`, `progress`, `submissions`, `schema_migrations`; Redis (Dapr state store for transient service state)
**Testing**: Manual agent invocation + quickstart.md scenarios; pytest for unit tests on business logic (Step 5)
**Target Platform**: Kubernetes on Minikube (local development); Cloud K8s (production — target TBD per constitution TODO)
**Project Type**: Multi-service web application (6 microservices + frontend + infrastructure)
**Performance Goals**: AI tutor response < 5s end-to-end; code sandbox execution ≤ 5s; struggle alerts delivered to teacher < 10s; service startup < 30s
**Constraints**: Code sandbox: 5s timeout, 50MB memory, no network, stdlib only; SKILL.md ≤ 150 tokens; scripts ≤ 5 lines stdout; idempotent deployments; non-root container images
**Scale/Scope**: 6 microservices + 1 frontend + 3 infrastructure services (Kafka, PostgreSQL, Kong) on Minikube with 4 CPUs / 8GB RAM

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Skills-First Development | ✅ PASS | Steps 1–4, 6–8 use skills exclusively; Step 5 (business logic) is the only direct code writing |
| II. Token Efficiency | ✅ PASS | MCP server wrapped via `mcp-code-execution`; SKILL.md ≤ 150 tokens each |
| III. Agentic Autonomy | ✅ PASS | 8-step build order; each step triggered by single prompt; all skills idempotent |
| IV. Cross-Agent Portability | ✅ PASS | All skills in `.claude/skills/` — read natively by Claude Code and Goose |
| V. Cloud-Native Architecture | ✅ PASS | All services containerized; Dapr pub/sub for async; stateless services; Kafka topics per naming convention |
| VI. Spec-Driven Development | ✅ PASS | spec.md ✅; plan.md (this file); tasks.md pending `/sp.tasks` |
| VII. Security & Sandbox | ✅ PASS | Sandbox: 5s/50MB/no-network enforced; Better Auth + Kong JWT; non-root containers |
| VIII. Observability & GitOps | ⚠️ PARTIAL | Prometheus /metrics exposed; Argo CD is production-path (not MVP/Minikube); GitOps noted in ADR |

**Gate Result**: PASS with one noted exception — Argo CD is production path; Minikube MVP uses `kubectl apply` via skills (acceptable per research Decision 7).

## Project Structure

### Documentation (this feature)

```text
specs/003-learnflow-app/
├── plan.md              # This file (/sp.plan output)
├── research.md          # Phase 0 output — 8 decisions resolved
├── data-model.md        # Phase 1 output — 6 entities
├── quickstart.md        # Phase 1 output — 6 scenarios
├── contracts/
│   ├── api-contract.md        # REST API contracts for all 6 services
│   ├── event-contract.md      # Kafka event payload contracts
│   └── sandbox-contract.md    # Code execution sandbox contract
└── tasks.md             # Phase 2 output (/sp.tasks — not yet created)
```

### Source Code (repository root)

```text
learnflow-app/
├── AGENTS.md                          # agents-md-gen skill output
├── README.md
├── docs/                              # Docusaurus site
│   └── docusaurus.config.js
├── frontend/                          # Next.js (nextjs-k8s-deploy skill)
│   ├── package.json
│   ├── pages/
│   │   ├── index.tsx
│   │   ├── tutor.tsx                  # Chat + Monaco Editor
│   │   ├── exercises.tsx
│   │   └── progress.tsx
│   └── components/
├── services/                          # 6 FastAPI services (fastapi-dapr-agent skill)
│   ├── triage-service/
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── dapr/
│   │   └── k8s/
│   ├── concepts-service/     # same structure
│   ├── code-review-service/
│   ├── debug-service/
│   ├── exercise-service/
│   └── progress-service/
├── infrastructure/
│   ├── postgres/migrations/
│   │   ├── 001_create_users.sql
│   │   ├── 002_create_progress.sql
│   │   ├── 003_create_submissions.sql
│   │   └── 004_create_schema_migrations.sql
│   ├── kong/                          # Kong declarative config
│   └── dapr/                          # Dapr component manifests
├── mcp-server/
│   └── mcp_client.py                  # mcp-code-execution skill output
└── k8s/
    ├── namespace.yaml
    └── kong-gateway.yaml
```

**Structure Decision**: Multi-service web application. `services/` houses all FastAPI microservices (each scaffolded by `fastapi-dapr-agent`). `frontend/` is the Next.js app deployed via `nextjs-k8s-deploy`. All Kubernetes manifests are agent-generated inside service `k8s/` subdirectories.

## Phase 0: Research Summary

All 8 decisions resolved in `research.md`. Key outcomes:

1. **AI Inference Engine**: OpenAI Agents SDK (constitution-mandated); each service creates an Agent with the prompt template from spec Section 4; works with Claude models via OpenAI-compatible endpoints.
2. **Dapr State Store**: Redis for transient state (debug error counts, session tracking); PostgreSQL direct writes for progress-service (durable, queryable).
3. **Code Execution Sandbox**: Python subprocess with `resource.setrlimit` for memory, `subprocess.run(timeout=5)` for time; stdlib import hook for blocking non-stdlib imports.
4. **Kong JWT Configuration**: Kong JWT plugin with Better Auth HMAC secret; `student_id` and `role` forwarded as `X-Student-Id` and `X-User-Role` headers to services.
5. **Service Communication Topology**: User-facing responses via synchronous REST (Kong → service direct); background events (mastery updates, struggle detection) via Kafka pub/sub through Dapr.
6. **MCP Context Design**: Per-student context at query time; `mcp_client.py` wraps `GET /progress/mastery/{student_id}` and returns ≤5-line summary (current mastery level, recent topics, error history).
7. **GitOps MVP**: `kubectl apply` via skills for Minikube MVP; Argo CD as documented production path (not blocking hackathon delivery).
8. **Real-time Teacher Dashboard**: Server-Sent Events from `progress-service GET /events/stream/{teacher_id}`; proxied through Kong; Next.js `EventSource` on teacher dashboard.

## Phase 1: Design Summary

### Service Interaction Flow

```
Student → Kong (JWT) → triage-service (classify) → Kafka pub/sub
                                                    ↓
                    concepts-service ← learning.concept.requested
                    code-review-service ← code.review.requested
                    debug-service ← code.debug.requested
                    exercise-service ← exercise.generation.requested
                         ↓
                    progress-service ← exercise.completed / code.review.completed
                         ↓
                    SSE stream → Teacher Dashboard
```

### Key Architecture Decisions

**AD-001: Skills-First Build Order**
All infrastructure and scaffolding created via skills before any business logic is written. This enforces Principle I and ensures each skill is independently testable.

**AD-002: Synchronous REST for User-Facing + Async Kafka for Background**
Triage service routes user queries synchronously (Kong → triage → response back to frontend) while publishing Kafka events for background processing (mastery updates, struggle detection). This gives < 5s response times while decoupling the event processing pipeline.

**AD-003: Code Execution Sandbox — In-Process Subprocess**
For hackathon MVP, the sandbox runs as a subprocess with Python's `resource` module for memory limits. This avoids Docker-in-Docker complexity while meeting the 5s/50MB/no-network constraints. Production path would be nsjail or gVisor.

**AD-004: Redis for Transient + PostgreSQL for Durable State**
debug-service tracks per-student error counts in Redis (TTL-based, transient — resets after session). progress-service writes mastery scores directly to PostgreSQL (durable, queryable by teacher dashboard). Avoids Dapr state store for the persistence layer that needs SQL queries.

**AD-005: Server-Sent Events for Real-Time Teacher Alerts**
SSE is simpler than WebSockets, works natively with Next.js, and is sufficient for one-directional teacher alerts. No additional broker needed — progress-service emits events directly.

📋 Architectural decision detected: GitOps strategy — `kubectl apply` for MVP vs Argo CD for production.
Document reasoning and tradeoffs? Run `/sp.adr gitops-mvp-vs-argocd`

📋 Architectural decision detected: Code execution sandbox approach — subprocess vs Docker-in-Docker vs nsjail.
Document reasoning and tradeoffs? Run `/sp.adr code-sandbox-implementation`

### Data Model Summary

See `data-model.md` for full entity definitions. Key computed columns:

- `progress.mastery_score`: GENERATED from `exercise_completion×0.40 + quiz_score×0.30 + code_quality×0.20 + consistency_streak×0.10`
- `progress.mastery_level`: GENERATED from mastery_score thresholds

### Contract Summary

See `contracts/` for full contracts:
- `api-contract.md`: REST endpoints for all 6 services (22 endpoints total)
- `event-contract.md`: 13 Kafka event types with JSON payloads
- `sandbox-contract.md`: Code execution input/output/error contracts

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 6 microservices (vs 1 monolith) | Hackathon requires FastAPI + Dapr per-service architecture; each service has distinct AI agent persona and Kafka routing | Monolith would violate constitution Principle V (cloud-native, stateless microservices) |
| Redis + PostgreSQL (two stores) | Error count state needs TTL (Redis); mastery scores need SQL queries (PostgreSQL) | Single store would require either losing TTL semantics or complex SQL polling |
| SSE + REST + Kafka (three comms patterns) | User responses need synchronous REST; background events need async Kafka; real-time dashboard needs SSE | Standardizing on one pattern would either block on Kafka latency for user responses or lose event-driven decoupling |
