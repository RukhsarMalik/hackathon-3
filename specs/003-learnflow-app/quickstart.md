# Quickstart: LearnFlow — Build and Run

**Feature**: 003-learnflow-app
**Date**: 2026-03-10

---

## Prerequisites

```bash
docker --version       # Docker 24+
minikube status        # Must be Running
kubectl cluster-info   # Must return cluster URL
helm version           # Helm 3.12+
claude --version       # Claude Code
python3 --version      # Python 3.11+
```

Start Minikube:
```bash
minikube start --cpus=4 --memory=8192 --driver=docker
eval $(minikube docker-env)
```

Clone and enter the repository:
```bash
git clone <learnflow-app-repo>
cd learnflow-app
```

---

## Scenario 1: Build Full Platform Autonomously (Primary Flow)

Issue these prompts to Claude Code or Goose in sequence. One prompt per step. No manual code writing for infrastructure/scaffolding.

```bash
claude
# Then issue prompts one at a time:
```

| Step | Prompt to Agent | Expected Confirmation |
|------|-----------------|----------------------|
| 1 | "generate AGENTS.md for learnflow-app" | `✓ AGENTS.md generated — 5 sections` |
| 2 | "deploy Kafka on Kubernetes" | `✓ Kafka deployed to namespace 'kafka'` |
| 3 | "deploy PostgreSQL with LearnFlow schema migrations" | `✓ PostgreSQL ready — 4 tables verified` |
| 4a | "scaffold the triage-service as a FastAPI app with Dapr" | `✓ triage-service scaffold complete — 6 files created` |
| 4b | "scaffold the concepts-service as a FastAPI app with Dapr" | `✓ concepts-service scaffold complete — 6 files created` |
| 4c | "scaffold the code-review-service as a FastAPI app with Dapr" | `✓ code-review-service scaffold complete — 6 files created` |
| 4d | "scaffold the debug-service as a FastAPI app with Dapr" | `✓ debug-service scaffold complete — 6 files created` |
| 4e | "scaffold the exercise-service as a FastAPI app with Dapr" | `✓ exercise-service scaffold complete — 6 files created` |
| 4f | "scaffold the progress-service as a FastAPI app with Dapr" | `✓ progress-service scaffold complete — 6 files created` |
| 5 | (Claude Code direct) Implement business logic per specs/003-learnflow-app/spec.md | Services updated with AI tutor logic |
| 6 | "deploy the LearnFlow frontend to Kubernetes" | `✓ Frontend running — HTTP 200 at <url>` |
| 7 | "wrap the Kubernetes MCP server calls in a code-execution script" | `✓ MCP client generated at mcp-server/mcp_client.py` |
| 8 | "deploy the Docusaurus documentation site" | `✓ Docs live at <url>` |

**Verify all pods running**:
```bash
kubectl get pods --all-namespaces
```

---

## Scenario 2: Test Core Student Flow

After the platform is built, test the primary student journey:

```bash
# Get the frontend URL
minikube service learnflow-frontend --url

# Open browser to that URL, or test via curl:
curl -X POST http://<kong-url>/triage/route \
  -H "Authorization: Bearer <student-jwt>" \
  -H "Content-Type: application/json" \
  -d '{"message": "explain Python list comprehensions", "session_id": "test-session-1"}'

# Expected response:
# {"data": {"routed_to": "concepts", "confidence": 0.95, "topic": "list_comprehensions"}}
```

Test concepts-service directly:
```bash
curl -X POST http://<kong-url>/concepts/explain \
  -H "Authorization: Bearer <student-jwt>" \
  -H "Content-Type: application/json" \
  -d '{"topic": "list_comprehensions", "question": "how do I use them?", "student_level": "beginner"}'
```

---

## Scenario 3: Test Code Execution Sandbox

```bash
# Correct code
curl -X POST http://<kong-url>/exercise/grade \
  -H "Authorization: Bearer <student-jwt>" \
  -d '{"exercise_id": "<id>", "student_id": "<id>", "code": "print([x*2 for x in range(5)])"}'
# Expected: {"data": {"grade": "pass", "score": 100}}

# Timeout test
curl -X POST http://<kong-url>/exercise/grade \
  -H "Authorization: Bearer <student-jwt>" \
  -d '{"exercise_id": "<id>", "student_id": "<id>", "code": "while True: pass"}'
# Expected: 408 SANDBOX_TIMEOUT

# Network test
curl -X POST http://<kong-url>/exercise/grade \
  -H "Authorization: Bearer <student-jwt>" \
  -d '{"exercise_id": "<id>", "student_id": "<id>", "code": "import urllib.request; urllib.request.urlopen(\"http://example.com\")"}'
# Expected: 403 SANDBOX_NETWORK
```

---

## Scenario 4: Test Struggle Detection

Trigger struggle detection by submitting the same failing code 5 times:

```bash
for i in {1..5}; do
  curl -X POST http://<kong-url>/debug/debug \
    -H "Authorization: Bearer <student-jwt>" \
    -d '{"code": "print(x)", "error": "NameError: name x is not defined", "student_id": "<id>"}'
done

# After 3rd submission: response includes "struggle_triggered": true
# After all 5: check teacher SSE stream for struggle.detected event
```

---

## Scenario 5: Test Mastery Score Update

```bash
# Check initial mastery (should be Beginner)
curl http://<kong-url>/progress/mastery/<student-id>/for_loops \
  -H "Authorization: Bearer <student-jwt>"

# Complete an exercise on for_loops
curl -X POST http://<kong-url>/exercise/grade \
  -H "Authorization: Bearer <student-jwt>" \
  -d '{"exercise_id": "<id>", "student_id": "<id>", "code": "for i in range(5): print(i)"}'

# Check mastery again — exercise_completion component updated
curl http://<kong-url>/progress/mastery/<student-id>/for_loops \
  -H "Authorization: Bearer <student-jwt>"
```

---

## Scenario 6: Verify Idempotency

Re-run any build step — it must complete with identical output and exit 0:

```bash
# Re-run Kafka deployment
# (in agent session)
# Prompt: "deploy Kafka on Kubernetes"
# Expected: ✓ Kafka deployed to namespace 'kafka' (same as first run, no conflict errors)

# Re-run a scaffold
# Prompt: "scaffold the triage-service as a FastAPI app with Dapr"
# Expected: ✓ triage-service scaffold complete — 6 files created (overwrites silently)
```

---

## Troubleshooting

| Symptom | Check |
|---------|-------|
| Service not responding | `kubectl logs <pod-name> -n learnflow` |
| Kafka connection refused | `kubectl get pods -n kafka` — all Running? |
| PostgreSQL migration failed | `kubectl logs <postgres-pod> -n postgres` |
| Frontend 404 | `minikube service list` — check NodePort |
| Dapr sidecar not injecting | `kubectl get pods -n learnflow -o wide` — 2/2 containers? |
