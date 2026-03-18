# Research: LearnFlow — AI-Powered Python Tutoring Platform

**Feature**: 003-learnflow-app
**Branch**: `003-learnflow-app`
**Date**: 2026-03-10

---

## Decision 1: AI Inference Engine

**Decision**: OpenAI Agents SDK (mandated by constitution Technical Stack Standards)

**Rationale**: The constitution specifies "FastAPI + OpenAI Agents SDK" as the required backend stack. Each microservice creates an `Agent` with a system prompt matching the prompt template in spec Section 4. The SDK supports routing to any OpenAI-compatible endpoint, including Claude models via the `openai` client with a base URL override — making it compatible with the hackathon's Claude Code context without violating the constitution mandate.

**Alternatives considered**:
- **Claude API directly**: Would require bypassing the constitution-mandated stack; rejected.
- **LiteLLM abstraction layer**: Adds a dependency not in the constitution stack; rejected for MVP.
- **Raw HTTP calls to LLM**: No retry/streaming support; rejected.

---

## Decision 2: Dapr State Store Selection

**Decision**: Redis for transient per-service state (debug error counts, session tracking); PostgreSQL via direct Dapr binding for progress-service (durable mastery scores).

**Rationale**: debug-service needs to track how many times a student has seen the same error type within a session — this is inherently transient and benefits from Redis TTL (auto-expiry when session ends). progress-service stores mastery scores that must survive restarts, be queryable by teacher dashboards via SQL, and support computed columns — PostgreSQL is the only viable choice. Using Dapr state store for PostgreSQL would lose SQL query capability.

**Alternatives considered**:
- **Redis for everything**: Progress scores would require custom querying logic; SQL computed columns (mastery_score, mastery_level) not possible.
- **PostgreSQL for everything**: No TTL semantics for session state; error count records would accumulate and require manual cleanup.
- **In-memory service state**: Lost on pod restart; violates cloud-native statelessness (Principle V).

---

## Decision 3: Code Execution Sandbox Implementation

**Decision**: Python subprocess with `resource.setrlimit` (memory), `subprocess.run(timeout=5)` (time), and a stdlib import hook (network/filesystem blocking).

**Rationale**: For the hackathon MVP on Minikube, a subprocess-based sandbox satisfies all spec constraints (5s/50MB/no-network/stdlib) without requiring Docker-in-Docker complexity. The `resource` module provides POSIX-standard memory limits; `subprocess.run(timeout=5)` handles timeout; a custom import hook blocks non-stdlib modules at Python level. This approach runs inside the exercise-service container without additional infrastructure.

**Alternatives considered**:
- **Docker container per execution**: Requires Docker socket access inside K8s pod (security concern, DinD complexity); rejected for MVP.
- **nsjail sandbox**: Best production choice (process isolation + namespace); requires native binary installation; overkill for hackathon timeline.
- **gVisor (runsc)**: Strongest isolation but requires K8s node configuration; not available on standard Minikube.

---

## Decision 4: Kong API Gateway JWT Configuration

**Decision**: Kong JWT plugin with Better Auth HMAC secret. `student_id` and `role` forwarded as `X-Student-Id` and `X-User-Role` headers to all services.

**Rationale**: Better Auth issues HMAC-signed JWTs by default. Kong's built-in JWT plugin validates HMAC tokens without additional plugins. The `student_id` claim is extracted from the JWT payload and forwarded as a header, so downstream services never need to decode the JWT themselves — they trust Kong-forwarded headers. This keeps auth logic centralized at the gateway.

**Alternatives considered**:
- **Kong OIDC plugin**: Required for OAuth2/OpenID Connect flows; overkill for the hackathon's Better Auth setup.
- **Service-level JWT verification**: Each service decodes the JWT independently; duplicates logic and risks inconsistency.
- **No gateway auth, service-level auth**: Violates Principle VII (security); rejected.

---

## Decision 5: Service Communication Topology

**Decision**: Synchronous REST via Kong for user-facing responses; async Kafka pub/sub via Dapr for background processing (mastery updates, struggle detection).

**Rationale**: The < 5 second response requirement for AI tutor answers requires synchronous request-response, not waiting for a Kafka consumer. Triage-service routes the student query directly to the appropriate service via synchronous Dapr service invocation (HTTP), which returns the AI response inline. Mastery score updates and struggle event processing are non-blocking background work — these go through Kafka and do not block the user-facing response.

**Alternatives considered**:
- **Fully async (all via Kafka)**: Frontend would need polling or SSE to get query responses; latency unpredictable; rejected for user-facing endpoints.
- **Fully synchronous (no Kafka)**: Loses the event-driven decoupling for mastery/struggle processing; violates Principle V (Dapr pub/sub for async events); rejected.

---

## Decision 6: MCP Server Context Design

**Decision**: Per-student context fetched at query time. `mcp_client.py` (generated by `mcp-code-execution` skill) wraps `GET /progress/mastery/{student_id}` and returns a ≤5-line summary: current mastery level per topic + recent error types.

**Rationale**: AI agents in concepts-service and debug-service need to know a student's current mastery level to tailor their responses (e.g., simpler explanation for Beginner vs advanced example for Proficient). Fetching this per-query from progress-service keeps the context fresh without stale caching. The mcp-code-execution pattern ensures this context call adds ≤5 lines to the agent's context window (Principle II token budget).

**Alternatives considered**:
- **Static knowledge base**: No per-student personalization; AI tutor gives same answer to Beginner and Mastered students; rejected.
- **Full progress history in context**: Too many tokens; violates Principle II; rejected.
- **In-service caching**: Adds TTL complexity; stale mastery data; rejected for MVP.

---

## Decision 7: GitOps for MVP vs Production

**Decision**: `kubectl apply` via skills (`nextjs-k8s-deploy`, `fastapi-dapr-agent` manifests) for Minikube MVP; Argo CD documented as production path.

**Rationale**: Constitution Principle VIII requires Argo CD for production GitOps. However, setting up Argo CD on Minikube adds significant overhead for the hackathon MVP (requires Argo CD server deployment, Git repo webhook config, application manifests). Skills already produce `kubectl apply` commands that are idempotent and traceable. For the hackathon submission, skills-based `kubectl apply` is acceptable; Argo CD is noted as the documented production upgrade path.

**Alternatives considered**:
- **Argo CD from day one**: Correct production approach; blocked by Minikube setup complexity for hackathon timeline.
- **Helm upgrade --install only**: Helm handles stateful infra (Kafka, PostgreSQL) well but not application service rollouts; mixed approach is more complex.

---

## Decision 8: Real-Time Teacher Dashboard Updates

**Decision**: Server-Sent Events (SSE) from `progress-service GET /events/stream/{teacher_id}`; proxied through Kong; Next.js `EventSource` API on teacher dashboard.

**Rationale**: SSE is a one-directional push protocol that works natively in browsers and Next.js without additional libraries. It is sufficient for teacher alerts (one direction: server → client). Kong can proxy SSE streams without additional configuration. This avoids the bidirectional complexity of WebSockets while meeting the < 10 second alert delivery requirement.

**Alternatives considered**:
- **WebSockets**: Bidirectional; unnecessary for one-directional alerts; adds socket management complexity.
- **Short polling**: Simple but wasteful; 1-second polling would work but creates unnecessary load.
- **Long polling**: More efficient than short polling but more complex than SSE; no advantage here.

---

## Resolved: No NEEDS CLARIFICATION items

All 8 architectural decisions have been resolved. The technical approach is fully determined:
- OpenAI Agents SDK for AI inference within FastAPI services
- Redis (transient) + PostgreSQL (durable) for state
- Python subprocess sandbox for code execution
- Kong JWT plugin with Better Auth
- Synchronous REST for user-facing + async Kafka for background
- Per-student context via mcp-code-execution pattern
- kubectl apply for MVP, Argo CD for production
- SSE for real-time teacher dashboard updates
