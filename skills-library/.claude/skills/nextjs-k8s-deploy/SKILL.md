---
name: nextjs-k8s-deploy
description: >
  Build a Next.js application Docker image and deploy it to Kubernetes on Minikube.
  Uses minikube image load (no external registry needed). Idempotent rolling updates.
  Use when: "deploy frontend", "deploy Next.js", "containerize Next.js app",
  "deploy learnflow frontend", "push frontend to Kubernetes", "update frontend deployment"
allowed-tools: Bash
---

# Next.js Kubernetes Deploy

## When to Use
- Deploying or updating the LearnFlow Next.js frontend
- User says "deploy frontend", "deploy Next.js app to K8s"

## Instructions
1. Build image: `bash .claude/skills/nextjs-k8s-deploy/scripts/build.sh <image-name> <app-dir>`
2. Deploy: `bash .claude/skills/nextjs-k8s-deploy/scripts/deploy.sh <image-name> <namespace>`
3. Verify: `python .claude/skills/nextjs-k8s-deploy/scripts/verify.py <namespace>`

## Validation Checklist
- [ ] Docker image built and loaded into Minikube
- [ ] Pod in Running state in target namespace
- [ ] /health endpoint returns HTTP 200

See [REFERENCE.md](./REFERENCE.md) for Ingress, NodePort, and Monaco Editor configuration.
