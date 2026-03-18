---
id: "0002"
title: "Plan LearnFlow app architecture"
stage: plan
date: 2026-03-10
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: rukhsarmalik
command: /sp.plan
labels: ["plan","learnflow","architecture","microservices","skills-library"]
links:
  spec: specs/003-learnflow-app/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-learnflow-app/plan.md (created)
  - specs/003-learnflow-app/research.md (created)
  - specs/003-learnflow-app/data-model.md (created)
  - specs/003-learnflow-app/quickstart.md (created)
  - specs/003-learnflow-app/contracts/api-contract.md (created)
  - specs/003-learnflow-app/contracts/event-contract.md (created)
  - specs/003-learnflow-app/contracts/sandbox-contract.md (created)
  - CLAUDE.md (updated via agent context script)
tests:
  - Constitution Check all 8 principles PASS (one noted partial for Argo CD MVP)
  - Phase 0 research 8 decisions resolved PASS
  - Phase 1 all artifacts present PASS
---

## Prompt

/sp.plan (no user input — operates on current branch 003-learnflow-app)

## Response snapshot

Executed full planning workflow for learnflow-app. Generated all Phase 0 and Phase 1 artifacts:

**Phase 0 (research.md)**: Resolved 8 architectural decisions — AI inference engine (OpenAI Agents SDK), Dapr state store selection (Redis transient + PostgreSQL durable), code execution sandbox (subprocess + resource limits), Kong JWT configuration (JWT plugin + Better Auth HMAC), service communication topology (sync REST for user-facing + async Kafka for background), MCP context design (per-student at query time), GitOps strategy (kubectl apply MVP + Argo CD production), real-time teacher dashboard (SSE from progress-service).

**Phase 1 (design)**: data-model.md with 6 entities (User, Exercise, Submission, ProgressRecord, StruggleEvent, KafkaEvent) + state transitions + validation rules; api-contract.md with 22 REST endpoints across 6 services; event-contract.md with 13 Kafka event types; sandbox-contract.md with code execution input/output/error contracts; quickstart.md with 6 scenarios covering full build, student flows, sandbox testing, struggle detection, mastery updates, and idempotency verification.

**plan.md**: Technical Context filled (Python 3.11 + TypeScript + OpenAI Agents SDK + Dapr + Kafka + PostgreSQL + Kong + Prometheus); Constitution Check all 8 principles evaluated; Project Structure defined; 5 Architecture Decisions documented (AD-001 to AD-005); 3 complexity justifications in Complexity Tracking table.

**Agent context updated**: CLAUDE.md updated with 003-learnflow-app technology stack via update-agent-context.sh.

**ADR suggestions surfaced**: GitOps MVP vs Argo CD, code sandbox implementation approach.

## Outcome

- ✅ Impact: Complete implementation plan ready — all prerequisites for /sp.tasks are satisfied (spec + plan + research + data-model + contracts + quickstart).
- 🧪 Tests: Constitution Check PASS (8/8 principles evaluated); Phase 0 PASS (8/8 decisions resolved); Phase 1 PASS (all 7 artifacts created).
- 📁 Files: 7 new files + CLAUDE.md updated
- 🔁 Next prompts: /sp.tasks to generate task breakdown; /sp.adr gitops-mvp-vs-argocd (optional); /sp.adr code-sandbox-implementation (optional)
- 🧠 Reflection: The plan surfaces two meaningful ADR opportunities (GitOps and sandbox). The complexity tracking table justifies 3 architectural choices (6 microservices, dual state stores, 3 comms patterns) — all traceable to constitution principles.

## Evaluation notes (flywheel)

- Failure modes observed: Background agents for research.md and data-model.md wrote files in parallel; I wrote them directly to avoid waiting, which was more efficient.
- Graders run and results (PASS/FAIL): Constitution Check PASS | Phase 0 complete PASS | Phase 1 artifacts present PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Run /sp.tasks to see if task breakdown is comprehensive enough to drive autonomous implementation
