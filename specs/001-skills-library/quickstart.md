# Quickstart: Skills Library — Hackathon III

**Branch**: `001-skills-library` | **Date**: 2026-03-08

This guide covers: (1) setting up the skills-library repository, (2) using an existing skill
with Claude Code or Goose, and (3) adding a new skill.

---

## Prerequisites

Ensure all prerequisites are installed and running:

```bash
# Verify environment
docker --version          # Docker 24+
minikube status           # Must be Running (minikube start --cpus=4 --memory=8192)
kubectl cluster-info      # Must return cluster URL
helm version              # Helm 3.12+
claude --version          # Claude Code
goose --version           # Goose
python3 --version         # Python 3.11+
```

---

## 1. Repository Setup

```bash
# Clone or initialize skills-library
git clone <skills-library-repo-url>
cd skills-library

# Verify skill directories exist
ls .claude/skills/
# Expected: agents-md-gen  kafka-k8s-setup  postgres-k8s-setup
#           fastapi-dapr-agent  mcp-code-execution  nextjs-k8s-deploy  docusaurus-deploy

# Make all scripts executable
find .claude/skills -name "*.sh" -o -name "*.py" | xargs chmod +x
```

---

## 2. Using a Skill with Claude Code

Claude Code automatically discovers skills in `.claude/skills/` when you start a session
from the repository root.

```bash
# Start Claude Code from skills-library root (or learnflow-app root)
cd skills-library   # or learnflow-app
claude

# Skills are now available. Use plain English triggers:
```

**Example prompts that auto-trigger skills**:

| Prompt | Skill Triggered |
|---|---|
| "create AGENTS.md for this repository" | `agents-md-gen` |
| "deploy Kafka on Kubernetes" | `kafka-k8s-setup` |
| "set up PostgreSQL with migrations" | `postgres-k8s-setup` |
| "scaffold the triage-service with Dapr" | `fastapi-dapr-agent` |
| "wrap the kubernetes MCP server calls in a script" | `mcp-code-execution` |
| "deploy the frontend to Kubernetes" | `nextjs-k8s-deploy` |
| "build and deploy the documentation site" | `docusaurus-deploy` |

**Manual invocation**:
```
/agents-md-gen
/kafka-k8s-setup
```

---

## 3. Using a Skill with Goose

Goose natively reads `.claude/skills/` — no extra configuration needed.

```bash
# Start Goose from the repository root
cd skills-library   # or learnflow-app
goose

# Same plain-English prompts work identically to Claude Code
```

---

## 4. Running a Script Directly (Debugging)

All scripts are independently executable for debugging:

```bash
# agents-md-gen
python .claude/skills/agents-md-gen/scripts/generate.py

# kafka-k8s-setup
bash .claude/skills/kafka-k8s-setup/scripts/deploy.sh
python .claude/skills/kafka-k8s-setup/scripts/verify.py

# postgres-k8s-setup
export POSTGRES_PASSWORD=your-password
bash .claude/skills/postgres-k8s-setup/scripts/deploy.sh
python .claude/skills/postgres-k8s-setup/scripts/migrate.py
python .claude/skills/postgres-k8s-setup/scripts/verify.py

# fastapi-dapr-agent
python .claude/skills/fastapi-dapr-agent/scripts/scaffold.py --name triage-service
python .claude/skills/fastapi-dapr-agent/scripts/verify.py --name triage-service

# mcp-code-execution
python .claude/skills/mcp-code-execution/scripts/mcp_client.py \
  --server kubernetes --op list-pods --output ./scripts/get_pods.py

# nextjs-k8s-deploy
bash .claude/skills/nextjs-k8s-deploy/scripts/build.sh learnflow-frontend:latest ./frontend
bash .claude/skills/nextjs-k8s-deploy/scripts/deploy.sh learnflow-frontend:latest frontend
python .claude/skills/nextjs-k8s-deploy/scripts/verify.py frontend

# docusaurus-deploy
bash .claude/skills/docusaurus-deploy/scripts/build.sh ./docs
bash .claude/skills/docusaurus-deploy/scripts/deploy.sh
python .claude/skills/docusaurus-deploy/scripts/verify.py
```

---

## 5. Adding a New Skill

Follow the skill development lifecycle from the constitution:

```bash
# 1. Create skill directory
mkdir -p .claude/skills/my-new-skill/scripts

# 2. Write SKILL.md (≤150 tokens)
cat > .claude/skills/my-new-skill/SKILL.md << 'EOF'
---
name: my-new-skill
description: >
  One-line description. What it does and when to use it.
  Use when: "trigger phrase 1", "trigger phrase 2"
allowed-tools: Bash
---

# My New Skill

## When to Use
- Specific situation 1
- Specific situation 2

## Instructions
1. Run: `bash .claude/skills/my-new-skill/scripts/deploy.sh`
2. Verify: `python .claude/skills/my-new-skill/scripts/verify.py`

## Validation Checklist
- [ ] Expected outcome 1
- [ ] Expected outcome 2

See [REFERENCE.md](./REFERENCE.md) for details.
EOF

# 3. Write scripts (minimal output)
cat > .claude/skills/my-new-skill/scripts/deploy.sh << 'EOF'
#!/bin/bash
set -e
# ... actual work ...
echo "✓ My new skill deployed"
EOF
chmod +x .claude/skills/my-new-skill/scripts/deploy.sh

# 4. Write REFERENCE.md (deep docs)
# ... add detailed docs ...

# 5. Test on Claude Code
claude
# Prompt: "trigger phrase 1"
# Verify: single prompt → skill triggers → script runs → ≤5 line output

# 6. Test on Goose
goose
# Same prompt — must work identically

# 7. Commit
git add .claude/skills/my-new-skill/
git commit -m "feat: add my-new-skill skill"
```

---

## 6. Validation Checklist (per skill)

Before committing any skill:

- [ ] `SKILL.md` token count ≤ 150 (count with: `wc -w .claude/skills/<name>/SKILL.md`)
- [ ] All scripts are executable: `ls -la .claude/skills/<name>/scripts/`
- [ ] Scripts return ≤ 5 lines on success: `bash .claude/skills/<name>/scripts/deploy.sh | wc -l`
- [ ] Scripts are idempotent: run twice, second run succeeds with same output
- [ ] `REFERENCE.md` exists and is NOT referenced in auto-load (only `See REFERENCE.md for...`)
- [ ] Tested on Claude Code: single prompt → skill auto-triggered → task complete
- [ ] Tested on Goose: same prompt → same result

---

## 7. Verbose Logs

All deployment scripts write verbose logs to `/tmp/`:

| Skill | Log File |
|---|---|
| kafka-k8s-setup | `/tmp/kafka-deploy.log` |
| postgres-k8s-setup | `/tmp/postgres-deploy.log` |
| nextjs-k8s-deploy | `/tmp/nextjs-build.log` |
| docusaurus-deploy | `/tmp/docusaurus-build.log` |

```bash
# View logs after a deployment
cat /tmp/kafka-deploy.log
```
