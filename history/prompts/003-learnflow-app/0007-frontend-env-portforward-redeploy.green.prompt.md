---
id: "0007"
title: Frontend Env PortForward Redeploy
stage: green
date: 2026-03-14
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: ARC
command: Write .env.local + port-forward.ps1, rebuild + redeploy frontend
labels: ["frontend","env","port-forward","kubernetes","nextjs","learnflow"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - learnflow-app/frontend/.env.local
  - learnflow-app/scripts/port-forward.ps1
tests:
  - kubectl get pods -n learnflow | grep frontend (1/1 Running)
  - Next.js build log shows "- Environments: .env.local"
---

## Prompt

Create .env.local file for the LearnFlow Next.js frontend.

Backend services are running in Kubernetes learnflow namespace:
- triage-service: http://triage-service:8000
- concepts-service: http://concepts-service:8000
- code-review-service: http://code-review-service:8000
- debug-service: http://debug-service:8000
- exercise-service: http://exercise-service:8000
- progress-service: http://progress-service:8000

Create frontend/.env.local with:
NEXT_PUBLIC_TRIAGE_URL=http://localhost:8001
NEXT_PUBLIC_CONCEPTS_URL=http://localhost:8002
NEXT_PUBLIC_CODE_REVIEW_URL=http://localhost:8003
NEXT_PUBLIC_DEBUG_URL=http://localhost:8004
NEXT_PUBLIC_EXERCISE_URL=http://localhost:8005
NEXT_PUBLIC_PROGRESS_URL=http://localhost:8006

Then create port-forward script at scripts/port-forward.ps1 that forwards all 6 services to localhost ports 8001-8006.

Then rebuild and redeploy frontend.

## Response snapshot

1. Created `learnflow-app/frontend/.env.local` with all 6 NEXT_PUBLIC_ env vars.
2. Created `learnflow-app/scripts/port-forward.ps1` — starts 6 background kubectl port-forward jobs, streams output, cleans up on Ctrl+C.
3. Rebuilt `learnflow-frontend:latest` in Minikube Docker context — Next.js build confirmed `.env.local` loaded (`- Environments: .env.local`).
4. `kubectl rollout restart deployment/learnflow-frontend -n learnflow` — new pod `1/1 Running` in ~15s.

## Outcome

- ✅ Impact: Frontend rebuilt with all 6 backend service URLs baked in via NEXT_PUBLIC_ env vars; NodePort 30300 serving updated image
- 🧪 Tests: kubectl get pods -n learnflow | grep frontend — PASS (1/1 Running); Next.js build log confirms env.local loaded
- 📁 Files: frontend/.env.local (created), scripts/port-forward.ps1 (created)
- 🔁 Next prompts: Run port-forward.ps1 for local dev, configure Kong ingress to route /api/* to backend services
- 🧠 Reflection: NEXT_PUBLIC_ prefix required for client-side access in Next.js; port-forward pattern bridges local dev to K8s cluster

## Evaluation notes (flywheel)

- Failure modes observed: PowerShell exit code 1 for docker build despite success (stderr treated as error) — consistent, non-blocking
- Graders run and results (PASS/FAIL): kubectl get pods (frontend) — PASS
- Prompt variant (if applicable): null
- Next experiment: Add .dockerignore to exclude .env.local from image (env vars should come from K8s ConfigMap in production)
