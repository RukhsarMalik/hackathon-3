---
id: "0006"
title: Deploy LearnFlow Frontend Kubernetes
stage: green
date: 2026-03-14
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: ARC
command: kubectl apply -f k8s/frontend-deployment.yaml
labels: ["deployment","kubernetes","frontend","nextjs","minikube","learnflow"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - learnflow-app/k8s/frontend-deployment.yaml
tests:
  - kubectl get pods -n learnflow | grep frontend (1/1 Running)
---

## Prompt

Create Kubernetes deployment manifest for the LearnFlow frontend.

Requirements:
- Image: learnflow-frontend:latest
- Namespace: learnflow
- Port: 3000
- Service type: NodePort
- Save to: k8s/frontend-deployment.yaml

Then build the Docker image and deploy:
1. Build: minikube image build -t learnflow-frontend:latest ./frontend
2. Apply: kubectl apply -f k8s/frontend-deployment.yaml -n learnflow
3. Verify: kubectl get pods -n learnflow | grep frontend

## Response snapshot

1. Inspected `learnflow-app/frontend/` — confirmed Dockerfile (node:20-alpine multi-stage, port 3000).
2. Created `learnflow-app/k8s/frontend-deployment.yaml` with Deployment + NodePort Service (nodePort: 30300).
3. Built `learnflow-frontend:latest` inside Minikube's Docker context — Next.js 14 build succeeded, 6 static pages generated.
4. Applied manifest via `kubectl apply -f D:\hackathon-3\learnflow-app\k8s\frontend-deployment.yaml`.
5. Pod reached `1/1 Running` in ~20s.

## Outcome

- ✅ Impact: LearnFlow frontend (Next.js 14) deployed and running in learnflow namespace, accessible via NodePort 30300
- 🧪 Tests: kubectl get pods -n learnflow | grep frontend — PASS (1/1 Running)
- 📁 Files: learnflow-app/k8s/frontend-deployment.yaml (created)
- 🔁 Next prompts: Configure Kong ingress for frontend, set up env vars for backend API URLs, enable HTTPS
- 🧠 Reflection: Next.js standalone output mode requires `.next/standalone` copy — Dockerfile correctly handles this

## Evaluation notes (flywheel)

- Failure modes observed: PowerShell exit code 1 for docker build despite success (stderr treated as error) — non-blocking
- Graders run and results (PASS/FAIL): kubectl get pods -n learnflow | grep frontend — PASS
- Prompt variant (if applicable): null
- Next experiment: Add liveness/readiness probes to frontend deployment
