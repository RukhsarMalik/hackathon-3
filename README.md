# Skills Library — Hackathon III

> Reusable Intelligence and Cloud-Native Mastery

This repository contains seven reusable AI agent Skills built with the **MCP Code Execution pattern**. Each Skill teaches Claude Code and Goose to autonomously deploy cloud-native infrastructure and scaffold microservices — without manual intervention.

**The Skill is the Product.** The LearnFlow application is built *using* these Skills.

---

## Quick Start

### Prerequisites

```bash
docker --version          # Docker 24+
minikube status           # Must be Running
kubectl cluster-info      # Must return cluster URL
helm version              # Helm 3.12+
claude --version          # Claude Code
goose --version           # Goose
python3 --version         # Python 3.11+
```

Start Minikube:
```bash
minikube start --cpus=4 --memory=8192 --driver=docker
```

Run preflight check:
```bash
bash .claude/skills/common/preflight.sh
```

### Using Skills with Claude Code

```bash
claude
# Then use plain English:
```

| Prompt | Skill Triggered |
|---|---|
| "create AGENTS.md for this repository" | `agents-md-gen` |
| "deploy Kafka on Kubernetes" | `kafka-k8s-setup` |
| "set up PostgreSQL with migrations" | `postgres-k8s-setup` |
| "scaffold the triage-service with Dapr" | `fastapi-dapr-agent` |
| "wrap the kubernetes MCP server calls in a script" | `mcp-code-execution` |
| "deploy the frontend to Kubernetes" | `nextjs-k8s-deploy` |
| "build and deploy the documentation site" | `docusaurus-deploy` |

### Using Skills with Goose

```bash
goose
# Identical prompts — same .claude/skills/ directory is read natively
```

---

## Skills Reference

| Skill | Purpose | Token Budget | Scripts |
|---|---|---|---|
| [`agents-md-gen`](.claude/skills/agents-md-gen/REFERENCE.md) | Generate AGENTS.md for any repo | ~105 tokens | `generate.py` |
| [`kafka-k8s-setup`](.claude/skills/kafka-k8s-setup/REFERENCE.md) | Deploy Kafka on K8s (chart 32.4.3) | ~110 tokens | `deploy.sh`, `verify.py` |
| [`postgres-k8s-setup`](.claude/skills/postgres-k8s-setup/REFERENCE.md) | Deploy PostgreSQL + run migrations | ~115 tokens | `deploy.sh`, `migrate.py`, `verify.py` |
| [`fastapi-dapr-agent`](.claude/skills/fastapi-dapr-agent/REFERENCE.md) | Scaffold FastAPI + Dapr microservice | ~125 tokens | `scaffold.py`, `verify.py` |
| [`mcp-code-execution`](.claude/skills/mcp-code-execution/REFERENCE.md) | MCP Code Execution pattern wrapper | ~120 tokens | `mcp_client.py`, `verify.py` |
| [`nextjs-k8s-deploy`](.claude/skills/nextjs-k8s-deploy/REFERENCE.md) | Build + deploy Next.js to K8s | ~115 tokens | `build.sh`, `deploy.sh`, `verify.py` |
| [`docusaurus-deploy`](.claude/skills/docusaurus-deploy/REFERENCE.md) | Deploy Docusaurus docs to K8s | ~115 tokens | `build.sh`, `deploy.sh`, `verify.py` |

---

## Why Skills + Scripts (Not Direct MCP)?

| Approach | Tokens Before Conversation | Notes |
|---|---|---|
| Direct MCP (5 servers) | ~50,000 tokens | 25% context window consumed at startup |
| Skills + scripts | ~110 tokens per invocation | 80–98% token reduction |

Scripts execute *outside* the agent context window. Only the final `✓ Done` line enters context.

---

## Token Budget Verification

```bash
# Check all SKILL.md files stay under 150 tokens
wc -w .claude/skills/*/SKILL.md
```

---

## Build Prompt

Autonomously build a complete skills-library from a spec in a single agent session.

| Artifact | Purpose |
|----------|---------|
| [`specs/002-skills-build-prompt/build-prompt.md`](specs/002-skills-build-prompt/build-prompt.md) | Reusable prompt — substitute any skills spec via `<spec>` block |
| [`specs/002-skills-build-prompt/implement-prompt.md`](specs/002-skills-build-prompt/implement-prompt.md) | Direct-submit prompt — 7-skill spec pre-filled, no pasting required |

Submit to Claude Code or Goose: paste prompt → single session → `✓ skills-library complete — 7 skills created`

---

## Adding a New Skill

See [docs/skill-development-guide.md](docs/skill-development-guide.md) for the full lifecycle.

---

## Evaluation Alignment

| Criterion | Weight | How Skills Address It |
|---|---|---|
| Skills Autonomy | 15% | Single prompt → deployed infrastructure |
| Token Efficiency | 10% | SKILL.md ≤150 tokens; scripts return ≤5 lines |
| Cross-Agent Compat | 5% | `.claude/skills/` read natively by Claude Code AND Goose |
| Architecture | 20% | K8s/Helm/Dapr patterns enforced by skills |
| MCP Integration | 10% | `mcp-code-execution` skill demonstrates the pattern |
| Documentation | 10% | `docusaurus-deploy` publishes docs to K8s |
| Spec-Kit Plus | 15% | This repo built with full spec → plan → tasks → implement |
