# Tasks: LearnFlow — AI-Powered Python Tutoring Platform

**Input**: Design documents from `/specs/003-learnflow-app/`
**Prerequisites**: plan.md ✅ spec.md ✅ research.md ✅ data-model.md ✅ contracts/ ✅ quickstart.md ✅

**Organization**: Tasks grouped by user story to enable independent implementation and testing.
**Tests**: No test tasks generated — spec does not request TDD. Validation via quickstart.md scenarios.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create repository skeleton and Kubernetes base manifests before any skill invocations.

- [X] T001 Create learnflow-app/ top-level directory structure: services/, frontend/, infrastructure/, mcp-server/, k8s/, docs/ per plan.md
- [X] T002 [P] Create k8s/namespace.yaml (namespace: learnflow) for all service deployments
- [X] T003 [P] Create infrastructure/kong/ directory with kong.yaml skeleton (JWT plugin, service routes for all 6 services)
- [X] T004 [P] Create infrastructure/dapr/kafka-pubsub.yaml (Dapr Kafka pub/sub component pointing to kafka.kafka.svc.cluster.local:9092)
- [X] T005 [P] Create infrastructure/dapr/redis-state.yaml (Dapr Redis state store component for transient service state)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database migrations and shared Dapr/Kong configuration that all services depend on.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T006 Create infrastructure/postgres/migrations/001_create_users.sql (users table: id UUID PK, email UNIQUE, name, role CHECK IN ('student','teacher'), timestamps)
- [X] T007 Create infrastructure/postgres/migrations/002_create_progress.sql (progress table with GENERATED mastery_score and mastery_level columns using weighted formula)
- [X] T008 Create infrastructure/postgres/migrations/003_create_submissions.sql (submissions table: student_id FK, exercise_id TEXT nullable, code, execution_result, review_feedback JSONB, grade, topic)
- [X] T009 Create infrastructure/postgres/migrations/004_create_schema_migrations.sql (schema_migrations table: version TEXT PK, applied_at TIMESTAMPTZ)
- [X] T010 [P] Create k8s/kong-gateway.yaml (Kong K8s Service + Deployment manifest; NodePort for external access)

**Checkpoint**: Foundational complete — all skill invocations and service implementations can now begin.

---

## Phase 3: User Story 5 — Full Platform Built Autonomously (Priority: P1) 🎯 Hackathon Primary

**Goal**: An AI agent builds the entire LearnFlow platform from an empty directory using 8 skill-based prompts — no manual code for infrastructure/scaffolding steps.

**Independent Test**: Run `kubectl get pods --all-namespaces` after all 8 steps. All 6 service pods, Kafka pods, PostgreSQL pod, and frontend pod must be Running. Frontend accessible via `minikube service learnflow-frontend --url`.

### Implementation for User Story 5

- [X] T011 [P] [US5] Invoke agents-md-gen skill — prompt: "generate AGENTS.md for learnflow-app" → learnflow-app/AGENTS.md (commit: `Claude: generate AGENTS.md using agents-md-gen skill`)
- [X] T012 [P] [US5] Invoke kafka-k8s-setup skill — Kafka + Zookeeper Running (Confluent images, enableServiceLinks fix)
- [X] T013 [P] [US5] Invoke postgres-k8s-setup skill — PostgreSQL running, 4 tables verified (users, progress, submissions, schema_migrations)
- [X] T014 [P] [US5] Invoke fastapi-dapr-agent skill for triage-service → services/triage-service/ scaffolded
- [X] T015 [P] [US5] Invoke fastapi-dapr-agent skill for concepts-service → services/concepts-service/ scaffolded
- [X] T016 [P] [US5] Invoke fastapi-dapr-agent skill for code-review-service → services/code-review-service/ scaffolded
- [X] T017 [P] [US5] Invoke fastapi-dapr-agent skill for debug-service → services/debug-service/ scaffolded
- [X] T018 [P] [US5] Invoke fastapi-dapr-agent skill for exercise-service → services/exercise-service/ scaffolded
- [X] T019 [P] [US5] Invoke fastapi-dapr-agent skill for progress-service → services/progress-service/ scaffolded
- [ ] T020 [US5] Invoke nextjs-k8s-deploy skill — BLOCKED: requires Docker Desktop running + Minikube cluster up (frontend source created at learnflow-app/frontend/)
- [X] T021 [US5] Invoke mcp-code-execution skill → mcp-server/mcp_client.py generated and verified
- [ ] T022 [US5] Invoke docusaurus-deploy skill — BLOCKED: requires Docker Desktop running + Minikube cluster up
- [ ] T023 [US5] Verify idempotency: re-run T012 and T014 — confirm exit 0, same output, no duplicate K8s resources

**Checkpoint**: US5 complete — all services scaffolded, infrastructure running, platform skeleton live. US1, US2, US3, US4 business logic can now be implemented in parallel.

---

## Phase 4: User Story 1 — Student Gets Python Help from AI Tutor (Priority: P1) 🎯 MVP

**Goal**: Student submits a Python question and receives an AI-generated explanation with runnable code example within 5 seconds.

**Independent Test**: `curl -X POST http://<kong-url>/triage/route -H "Authorization: Bearer <jwt>" -d '{"message": "explain Python list comprehensions", "session_id": "test-1"}'` returns `{"routed_to": "concepts", "confidence": >0.8}`. Then `curl -X POST http://<kong-url>/concepts/explain` returns explanation + code example in < 5 seconds.

### Implementation for User Story 1

- [X] T024 [P] [US1] Implement triage-service POST /route: OpenAI Agents SDK Agent with classification prompt (concept/code_review/debug_help/exercise_request), returns routed_to + confidence + topic + classification — in services/triage-service/main.py
- [X] T025 [P] [US1] Implement triage-service Kafka publish: after classification, publish to learning.concept.requested, code.review.requested, code.debug.requested, or exercise.generation.requested via Dapr pub/sub — in services/triage-service/main.py
- [X] T026 [P] [US1] Implement triage-service explicit struggle signal detection: if message contains "I don't understand" or "I'm stuck", publish struggle.detected event with trigger_type "explicit_signal" before routing — in services/triage-service/main.py
- [X] T027 [P] [US1] Implement concepts-service POST /explain: OpenAI Agents SDK Agent with tutor prompt (student_level-aware, ≤150 words, one code example), returns explanation + code_example + topic — in services/concepts-service/main.py
- [X] T028 [US1] Implement concepts-service Kafka subscription: subscribe to learning.concept.requested via Dapr pub/sub, invoke Agent, publish learning.concept.delivered — in services/concepts-service/main.py
- [X] T029 [US1] Implement mcp-server/mcp_client.py: fetch student mastery context at query time via GET /progress/mastery/{student_id}, return ≤5-line summary (current mastery level per topic, recent error types) for use as Agent context
- [X] T030 [P] [US1] Create frontend/pages/tutor.tsx: chat interface with Monaco Editor, POST to /triage/route on submit, display AI response from /concepts/explain, run code button calling /exercise/grade sandbox

**Checkpoint**: US1 complete — student can ask a Python question and receive an AI tutor response end-to-end.

---

## Phase 5: User Story 2 — Student Submits Code for Review and Debugging Help (Priority: P1)

**Goal**: Student submits code with errors and receives PEP8 violations with line numbers + debug hints without raw tracebacks. Struggle detection triggers after 3+ same errors.

**Independent Test**: Submit `print(x)` with error "NameError: name 'x' is not defined" to `/debug/debug` → response contains `explanation` (plain English) and `hint` (specific fix). Submit same code 3 times → response includes `struggle_triggered: true`.

### Implementation for User Story 2

- [X] T031 [P] [US2] Implement code-review-service POST /review: OpenAI Agents SDK Agent with review prompt (correctness + PEP8), returns verdict + pep8_violations (line, rule, message) + correctness_issues + suggestions — in services/code-review-service/main.py
- [X] T032 [US2] Implement code-review-service Kafka subscription: subscribe to code.review.requested via Dapr pub/sub, invoke Agent, publish code.review.completed with review_feedback — in services/code-review-service/main.py
- [X] T033 [P] [US2] Implement code-review-service Submission persistence: write submission record (student_id, code, review_feedback JSONB, grade) to PostgreSQL submissions table — in services/code-review-service/main.py
- [X] T034 [P] [US2] Implement debug-service POST /debug: OpenAI Agents SDK Agent with debug prompt (root cause 1–2 sentences, location, one specific hint — no raw traceback), returns explanation + location + hint — in services/debug-service/main.py
- [X] T035 [US2] Implement debug-service Redis error count tracking: use Dapr state store (redis-state) to track per-student error count with key `error_count:{student_id}:{error_type}`. Increment on each /debug call. When count ≥ 3, set struggle_triggered: true in response — in services/debug-service/main.py
- [X] T036 [US2] Implement debug-service consecutive failure tracking: track consecutive failed executions counter per student in Redis. When ≥ 5, publish struggle.detected event with trigger_type "consecutive_failures" via Dapr pub/sub — in services/debug-service/main.py
- [X] T037 [US2] Implement debug-service Kafka subscription: subscribe to code.debug.requested via Dapr pub/sub, invoke Agent, publish code.debug.completed. If struggle threshold met, also publish struggle.detected — in services/debug-service/main.py

**Checkpoint**: US2 complete — student gets structured code review feedback and actionable debug hints; struggle detection fires at threshold.

---

## Phase 6: User Story 3 — Student Completes Exercise and Updates Mastery Score (Priority: P2)

**Goal**: Student completes a generated exercise; mastery score updates using weighted formula (exercise_completion×0.40 + quiz_score×0.30 + code_quality×0.20 + consistency_streak×0.10).

**Independent Test**: `POST /exercise/generate` returns exercise with problem + expected_output + test case. `POST /exercise/grade` with correct solution returns `grade: pass` and `exercise.completed` event appears. `GET /progress/mastery/{student_id}/for_loops` shows updated mastery_score.

### Implementation for User Story 3

- [X] T038 [P] [US3] Implement exercise-service code execution sandbox in services/exercise-service/sandbox.py: Python subprocess with `resource.setrlimit` (50MB memory), `subprocess.run(timeout=5)`, stdlib-only import hook blocking non-stdlib modules; raise SANDBOX_TIMEOUT (408), SANDBOX_MEMORY (413), SANDBOX_NETWORK (403) on violations
- [X] T039 [P] [US3] Implement exercise-service POST /generate: OpenAI Agents SDK Agent with generation prompt (mastery_level-aware, 2–3 sentence problem, exact expected_output, one test case), returns exercise_id + problem + expected_output + test_input + test_expected — in services/exercise-service/main.py
- [X] T040 [US3] Implement exercise-service POST /grade: run student code in sandbox (T038), compare stdout to test_expected, return grade pass/fail/partial + score + execution_output + feedback — in services/exercise-service/main.py
- [X] T041 [US3] Implement exercise-service Kafka subscription and event publishing: subscribe to exercise.generation.requested, publish exercise.generated on generate, publish exercise.completed or exercise.failed after grading — in services/exercise-service/main.py
- [X] T042 [P] [US3] Implement progress-service mastery score calculation: apply formula `(exercise_completion×0.40) + (quiz_score×0.30) + (code_quality×0.20) + (consistency_streak×0.10)` and map to level (Beginner/Learning/Proficient/Mastered), update progress table via PostgreSQL UPSERT on (student_id, topic) — in services/progress-service/main.py
- [X] T043 [US3] Implement progress-service Kafka consumer for exercise.completed: consume event, update exercise_completion component in progress table, trigger mastery recalculation, publish learning.mastery.updated — in services/progress-service/main.py
- [X] T044 [US3] Implement progress-service Kafka consumer for code.review.completed: consume event, update code_quality component (derived from review verdict), trigger mastery recalculation — in services/progress-service/main.py
- [X] T045 [P] [US3] Implement progress-service GET /mastery/{student_id} and GET /mastery/{student_id}/{topic} endpoints: read from progress table, return mastery profile with all component scores and computed level — in services/progress-service/main.py
- [X] T046 [P] [US3] Create frontend/pages/exercises.tsx: exercise display (problem statement, Monaco Editor for solution), submit to /exercise/grade, show grade result and feedback
- [X] T047 [P] [US3] Create frontend/pages/progress.tsx: fetch mastery profile from /progress/mastery/{student_id}, display per-topic mastery level (Beginner/Learning/Proficient/Mastered) with component scores

**Checkpoint**: US3 complete — student completes exercises, mastery scores update correctly, progress page reflects current levels.

---

## Phase 7: User Story 4 — Teacher Receives Struggle Alert (Priority: P2)

**Goal**: Teacher opens dashboard and receives real-time alerts (SSE) within 10 seconds when any student triggers struggle detection. Dashboard shows student name, topic, and trigger type.

**Independent Test**: Submit failing code 5 times via `/debug/debug` (same student_id). Open SSE stream `GET /events/stream/{teacher_id}`. Within 10 seconds, `struggle.detected` event appears with correct student_id, topic, trigger_type.

### Implementation for User Story 4

- [X] T048 [P] [US4] Implement progress-service SSE endpoint GET /events/stream/{teacher_id}: maintain in-memory queue per teacher_id, yield events as `text/event-stream` format, keep connection alive with heartbeat every 15s — in services/progress-service/main.py
- [X] T049 [US4] Implement progress-service Kafka consumer for struggle.detected: consume event, persist StruggleEvent to PostgreSQL (student_id, topic, trigger_type, trigger_detail, resolved=false), push to SSE queue for all teacher streams — in services/progress-service/main.py
- [X] T050 [P] [US4] Implement progress-service GET /class/{teacher_id}: query progress table for all students, join with users table for student names, return class overview with per-student mastery per topic — in services/progress-service/main.py
- [X] T051 [US4] Implement timeout-based struggle detection in progress-service: track last_activity timestamp per student per topic in Redis (Dapr state). If >10 minutes without activity update on same topic, publish struggle.detected with trigger_type "timeout" — in services/progress-service/main.py
- [X] T052 [US4] Implement POST /mastery/update (teacher-initiated): validate component name, update single component in progress table, trigger mastery recalculation — in services/progress-service/main.py
- [X] T053 [P] [US4] Create frontend/pages/index.tsx teacher dashboard: fetch /class/{teacher_id} for overview table, connect EventSource to /events/stream/{teacher_id} for real-time struggle alerts, display alerts as banner notifications with student name + topic + trigger type

**Checkpoint**: US4 complete — teacher receives real-time struggle alerts within 10 seconds, dashboard shows full class mastery overview.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Observability, validation, and final integration checks across all user stories.

- [X] T054 [P] Add Prometheus /metrics endpoint to all 6 FastAPI services (request count, latency histogram, error rate) — in each services/*/main.py
- [X] T055 [P] Add Kafka unavailability graceful degradation: if Dapr pub/sub publish fails, log error and return tutoring response to user with "Progress tracking temporarily offline" message — in services/triage-service/main.py and services/exercise-service/main.py
- [X] T056 [P] Add empty code validation guard to all endpoints accepting `code` field: return EMPTY_CODE (400) before invoking any AI agent — in services/code-review-service/main.py, services/debug-service/main.py, services/exercise-service/main.py
- [ ] T057 Run quickstart.md Scenario 2 (core student flow): verify triage → concepts routing end-to-end
- [ ] T058 Run quickstart.md Scenario 3 (sandbox enforcement): verify SANDBOX_TIMEOUT (408), SANDBOX_MEMORY (413), SANDBOX_NETWORK (403) for each constraint
- [ ] T059 Run quickstart.md Scenario 4 (struggle detection): 5× failing debug submissions → struggle.detected event within 10s
- [ ] T060 Run quickstart.md Scenario 5 (mastery update): exercise pass → mastery score delta matches exercise_completion×0.40 weight
- [ ] T061 Run quickstart.md Scenario 6 (idempotency): re-run kafka-k8s-setup and postgres-k8s-setup — confirm exit 0, no duplicate resources
- [ ] T062 [P] Validate all SKILL.md files invoked during build remain ≤150 tokens: `wc -w .claude/skills/*/SKILL.md` — all must be ≤150

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories
- **US5 (Phase 3)**: Depends on Foundational — BLOCKS US1/US2/US3/US4 (scaffolds must exist before business logic)
- **US1 (Phase 4)**: Depends on US5 scaffolds (triage-service and concepts-service directories must exist)
- **US2 (Phase 5)**: Depends on US5 scaffolds (code-review-service and debug-service directories must exist)
- **US3 (Phase 6)**: Depends on US5 scaffolds + Foundational DB migrations (exercise-service + progress-service)
- **US4 (Phase 7)**: Depends on US2 (struggle.detected events) + US3 (mastery data) + US5 (progress-service scaffold)
- **Polish (Phase 8)**: Depends on all user stories complete

### User Story Dependencies

- **US5 (P1)**: Can start after Foundational (Phase 2) — no story dependencies
- **US1 (P1)**: Can start after US5 service scaffolds exist — no US2/US3/US4 dependencies
- **US2 (P1)**: Can start after US5 scaffolds — no US1/US3/US4 dependencies
- **US3 (P2)**: Can start after US5 scaffolds + DB migrations — no US1/US2 dependencies (except code.review.completed consumer T044 benefits from US2)
- **US4 (P2)**: Depends on US2 (struggle events), US3 (mastery data), and US5 (progress-service scaffold)

### Within Each User Story

- Services (API routes) before Kafka consumers where possible
- Sandbox implementation (T038) before grading endpoint (T040)
- Error count tracking (T035) before struggle event publishing (T036–T037)
- SSE endpoint (T048) before Kafka consumer pushing to it (T049)
- Models [P] before services; services before endpoints

---

## Parallel Opportunities

### User Story 5 (Phase 3) — Highly Parallelizable
```
# These can run simultaneously:
T011: agents-md-gen
T012: kafka-k8s-setup
T013: postgres-k8s-setup
T014–T019: all 6 fastapi-dapr-agent scaffolds
```

### User Stories 1, 2, 3 (after US5 complete)
```
# All three can be worked in parallel after Phase 3:
US1: T024–T030 (triage + concepts + tutor page)
US2: T031–T037 (code-review + debug + failure tracking)
US3: T038–T047 (exercise + progress + mastery calc)
```

### Within User Story 1
```
T024 [P]: triage POST /route logic
T025 [P]: triage Kafka publish
T026 [P]: triage explicit signal detection
T027 [P]: concepts POST /explain logic
T030 [P]: frontend tutor page
→ Then T028, T029 sequentially (Kafka wiring depends on above)
```

---

## Implementation Strategy

### MVP First (US5 + US1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (DB migrations + Dapr/Kong config)
3. Complete Phase 3: US5 (all 8 skill invocations)
4. Complete Phase 4: US1 (triage + concepts + frontend chat)
5. **STOP and VALIDATE**: `curl POST /triage/route` → response in < 5s
6. Demo: student asks a Python question, receives AI tutor response

### Incremental Delivery

1. Foundation (Phases 1–2) → DB + K8s base ready
2. US5 (Phase 3) → Platform skeleton deployed via skills
3. US1 (Phase 4) → AI tutor chat working — first demo milestone
4. US2 (Phase 5) → Code review + debugging working — second demo
5. US3 (Phase 6) → Exercises + mastery tracking — third demo
6. US4 (Phase 7) → Teacher dashboard + struggle alerts — full demo
7. Polish (Phase 8) → Observability + integration validation

### Parallel Team Strategy

With multiple developers after US5 completes:
- **Developer A**: US1 (T024–T030) — triage + concepts + frontend
- **Developer B**: US2 (T031–T037) — code-review + debug + failure tracking
- **Developer C**: US3 (T038–T047) — exercise + progress + mastery
- Then all converge on US4 (T048–T053) and Polish

---

## Notes

- [P] tasks touch different files — no write conflicts, safe to parallelize
- [USN] label maps every task to its user story for traceability
- US5 uses skills exclusively (no direct code writing for T011–T022)
- US1/US2/US3/US4 are Step 5 "business logic" — direct Claude Code implementation
- All services implement `/health` endpoint (provided by fastapi-dapr-agent scaffold)
- Kong JWT configuration in T003 must include all 6 service routes before any service is tested end-to-end
- Commit convention for skill steps: `Claude: <action> using <skill-name> skill`
- Commit convention for business logic: `Claude: implement <feature>`
- Stop at each checkpoint to validate the story independently before proceeding
