---
id: "0005"
title: Deploy All 6 LearnFlow Microservices
stage: green
date: 2026-03-14
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: ARC
command: fastapi-dapr-agent skill + kubectl apply
labels: ["deployment","kubernetes","microservices","minikube","learnflow"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - services/triage/k8s/deployment.yaml
  - services/triage/k8s/service.yaml
  - services/concepts/k8s/deployment.yaml
  - services/concepts/k8s/service.yaml
  - services/code-review/k8s/deployment.yaml
  - services/code-review/k8s/service.yaml
  - services/debug/k8s/deployment.yaml
  - services/debug/k8s/service.yaml
  - services/exercise/k8s/deployment.yaml
  - services/exercise/k8s/service.yaml
  - services/progress/k8s/deployment.yaml
  - services/progress/k8s/service.yaml
tests:
  - kubectl get pods -n learnflow (all 6 pods 1/1 Running)
---

## Prompt

Using the fastapi-dapr-agent skill, deploy all 6 LearnFlow microservices to the learnflow namespace on Kubernetes.

Services to deploy:
1. triage-service
2. concepts-service
3. code-review-service
4. debug-service
5. exercise-service
6. progress-service

Each service is already scaffolded in services/ directory. Use kubectl apply for k8s manifests in each service's k8s/ folder.

After each service:
- Confirm pod is Running in learnflow namespace
- Report: "✓ <service-name> deployed"

Final output: All 6 services running in learnflow namespace.

## Response snapshot

1. Discovered minikube running on Windows (WSL2 environment — used `powershell.exe` for kubectl/minikube/docker).
2. Patched all 6 k8s deployment.yaml and service.yaml files: `namespace: default` → `namespace: learnflow`.
3. Applied all manifests via `kubectl apply -f D:\hackathon-3\services\<svc>\k8s\`.
4. Pods stuck in `ErrImageNeverPull` — images not present in Minikube's Docker daemon.
5. Built all 6 images inside Minikube's Docker context (`DOCKER_HOST=tcp://127.0.0.1:60975`).
6. Ran `kubectl rollout restart` on all 6 deployments.
7. All 6 pods reached `1/1 Running` state in learnflow namespace.

## Outcome

- ✅ Impact: All 6 LearnFlow microservices deployed and running in learnflow namespace on Minikube
- 🧪 Tests: kubectl get pods -n learnflow confirmed all 6 pods at 1/1 Running
- 📁 Files: 12 k8s manifest files patched (namespace: default → learnflow)
- 🔁 Next prompts: Configure Dapr sidecars, set up Kafka pub/sub, configure Kong API gateway ingress
- 🧠 Reflection: WSL2+Windows minikube requires using powershell.exe for kubectl/docker; imagePullPolicy: Never requires images pre-built in Minikube's Docker context

## Evaluation notes (flywheel)

- Failure modes observed: ErrImageNeverPull due to imagePullPolicy:Never with no pre-built images; kubectl connection refused from WSL2 Linux kubectl (no kubeconfig)
- Graders run and results (PASS/FAIL): kubectl get pods -n learnflow — PASS (6/6 Running)
- Prompt variant (if applicable): null
- Next experiment: Pre-build images as part of scaffold step to avoid ErrImageNeverPull on first deploy
