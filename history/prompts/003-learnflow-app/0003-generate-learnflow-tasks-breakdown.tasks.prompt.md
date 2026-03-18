---
id: "0003"
title: "Generate LearnFlow tasks breakdown"
stage: tasks
date: 2026-03-10
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: rukhsarmalik
command: /sp.tasks
labels: ["tasks","learnflow","microservices","user-stories","skills-library"]
links:
  spec: specs/003-learnflow-app/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-learnflow-app/tasks.md (created)
tests:
  - Format validation: all 62 tasks follow checklist format (checkbox + ID + labels + file paths) PASS
  - User story coverage: all 5 user stories have phases PASS
  - Phase completeness: Setup + Foundational + US5 + US1 + US2 + US3 + US4 + Polish PASS
---

## Prompt

/sp.tasks (no user input — operates on current branch 003-learnflow-app)

## Response snapshot

Generated full task breakdown for LearnFlow across 8 phases with 62 tasks organized by user story.

**Phase 1 (Setup — 5 tasks)**: Repo skeleton, K8s namespace, Kong/Dapr/Redis config files.

**Phase 2 (Foundational — 5 tasks)**: 4 SQL migration files (001–004) for users, progress (with GENERATED columns), submissions, schema_migrations. Kong K8s manifest.

**Phase 3 (US5 P1 — 13 tasks)**: All 8 skill invocations in order — agents-md-gen, kafka-k8s-setup, postgres-k8s-setup, 6×fastapi-dapr-agent, nextjs-k8s-deploy, mcp-code-execution, docusaurus-deploy. Plus idempotency verification. T011–T019 are parallelizable (different skills, different output paths).

**Phase 4 (US1 P1 — 7 tasks)**: triage-service POST /route (OpenAI Agents SDK), Kafka publish, explicit struggle signal detection, concepts-service POST /explain, Kafka subscription wiring, MCP client for student context, frontend tutor page (Monaco + chat).

**Phase 5 (US2 P1 — 7 tasks)**: code-review-service POST /review, Kafka subscription, Submission persistence to PostgreSQL, debug-service POST /debug, Redis error count tracking (Dapr state), consecutive failure counter → struggle.detected, Kafka subscription.

**Phase 6 (US3 P2 — 10 tasks)**: Sandbox implementation (subprocess + resource limits), exercise-service POST /generate + POST /grade, Kafka events, progress-service mastery formula calculation, 2 Kafka consumers (exercise.completed + code.review.completed), GET /mastery endpoints, frontend exercises and progress pages.

**Phase 7 (US4 P2 — 6 tasks)**: Progress-service SSE endpoint GET /events/stream/{teacher_id}, struggle.detected Kafka consumer → SSE push, GET /class/{teacher_id}, timeout-based struggle detection (Redis), POST /mastery/update, frontend teacher dashboard.

**Phase 8 (Polish — 9 tasks)**: Prometheus /metrics on all 6 services, Kafka unavailability graceful degradation, empty code validation guard, quickstart.md Scenarios 2–6 validation, SKILL.md token count check.

## Outcome

- ✅ Impact: Complete task breakdown ready — all prerequisites for /sp.implement are satisfied (62 tasks, 8 phases, dependency graph, parallel opportunities, implementation strategy).
- 🧪 Tests: Format validation PASS (all tasks have checkbox + ID + story label + file path); Phase coverage PASS (8 phases, all 5 user stories); Dependency graph PASS (US4 correctly depends on US2+US3+US5).
- 📁 Files: 1 new file (specs/003-learnflow-app/tasks.md, 62 tasks)
- 🔁 Next prompts: /sp.implement to execute tasks; /sp.analyze to validate cross-artifact consistency; /sp.git.commit_pr to commit and open PR
- 🧠 Reflection: US5 (skills-based autonomous build, P1) is placed before US1/US2/US3 because service scaffolds must exist before business logic can be added. This ordering matches the hackathon's evaluation criterion (Skills Autonomy 15%) and ensures the skills-first principle is reflected in the task sequence.

## Evaluation notes (flywheel)

- Failure modes observed: Context was compacted mid-session (tasks generation started after plan.md was already created). All required design docs were available and read fresh from disk — no stale context issues.
- Graders run and results (PASS/FAIL): Format check PASS (62/62 tasks comply) | Phase coverage PASS (8/8 phases present) | Story label coverage PASS (US1–US5 all covered)
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Run /sp.implement to execute Phase 1 + Phase 2 tasks and verify DB migrations are correct before proceeding to skill invocations in Phase 3
