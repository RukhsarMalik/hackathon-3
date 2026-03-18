---
name: docusaurus-deploy
description: >
  Build and deploy a Docusaurus documentation site to Kubernetes. Runs npm build,
  creates Docker image, deploys to K8s, confirms docs accessible at local URL.
  Use when: "deploy docs", "build documentation site", "deploy Docusaurus",
  "publish documentation", "update docs site", "deploy LearnFlow documentation"
allowed-tools: Bash
---

# Docusaurus Deploy

## When to Use
- Building and deploying the LearnFlow documentation site
- User says "deploy docs", "build Docusaurus", "publish documentation"

## Instructions
1. Build: `bash .claude/skills/docusaurus-deploy/scripts/build.sh <docs-dir>`
2. Deploy: `bash .claude/skills/docusaurus-deploy/scripts/deploy.sh`
3. Verify: `python .claude/skills/docusaurus-deploy/scripts/verify.py`

## Validation Checklist
- [ ] npm build succeeded (check /tmp/docusaurus-build.log)
- [ ] Docker image built and loaded into Minikube
- [ ] Pod in Running state in namespace `docs`
- [ ] Documentation site accessible at local URL (HTTP 200)

See [REFERENCE.md](./REFERENCE.md) for navigation, search config, and custom pages.
