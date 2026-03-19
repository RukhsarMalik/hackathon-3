---
name: fastapi-dapr-agent
description: >
  Scaffold a FastAPI microservice with Dapr sidecar, Dockerfile, and K8s manifests.
  Pass --name <service-name> to customize all generated files.
  Use when: "scaffold service", "create FastAPI service", "new microservice",
  "scaffold [name]-service", "create agent service with Dapr"
argument-hint: "[service-name]"
allowed-tools: Bash, Write
---

# FastAPI + Dapr Service Scaffold

## When to Use
- Creating a new backend microservice for LearnFlow
- User says "scaffold [name]-service", "create FastAPI service with Dapr"

## Instructions
1. Scaffold: `python .claude/skills/fastapi-dapr-agent/scripts/scaffold.py --name <service-name>`
2. Verify: `python .claude/skills/fastapi-dapr-agent/scripts/verify.py --name <service-name>`
3. Confirm "✓ [name]-service scaffold complete"

## Validation Checklist
- [ ] main.py, requirements.txt, Dockerfile exist in services/<name>/
- [ ] dapr/pubsub.yaml and k8s/deployment.yaml exist
- [ ] App importable: `python -c "import main"` succeeds

See [REFERENCE.md](./REFERENCE.md) for Dapr component configuration.
