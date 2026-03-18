# Skills-Library Build Prompt

---

## 1. Task Description

Build the complete `.claude/skills/` directory with all skills from the spec below. Do **NOT** ask questions — infer all details from the spec. Work skill by skill in the defined execution order. After each skill, print `✓ <name> complete — N files created`. This is an autonomous build — no follow-up messages required.

---

## 2. Spec Reference

<spec>
[PASTE YOUR FULL SPEC DOCUMENT HERE]
</spec>

**Detection rule**: If the spec block contains the literal text `[PASTE YOUR FULL SPEC DOCUMENT HERE]`, halt immediately and respond: "✗ Spec not provided — replace [PASTE YOUR FULL SPEC DOCUMENT HERE] with actual spec." Do not create any files.

---

## 3. Repository Structure

All skills live at `.claude/skills/<skill-name>/`:

```
.claude/skills/
├── common/
│   ├── checks.sh           # Shared bash prerequisite functions
│   └── python_checks.py    # Shared Python helpers
├── <skill-1>/
│   ├── SKILL.md
│   ├── REFERENCE.md
│   └── scripts/
│       ├── deploy.sh  (or scaffold.py, generate.py, etc.)
│       └── verify.py
└── <skill-N>/  ...
README.md
docs/skill-development-guide.md
AGENTS.md  (generated last by agents-md-gen skill)
```

---

## 4. Rules You MUST Follow

### SKILL.md Rules

Every SKILL.md MUST use this exact template:

```yaml
---
name: <skill-name>
description: >
  <One-sentence purpose>. Use when: "<trigger 1>", "<trigger 2>", "<trigger 3>".
allowed-tools: Bash
---

# <Human-Readable Title>

## When to Use
- <Trigger condition 1>
- <Trigger condition 2>

## Instructions
1. Run: `<command 1>`
2. Run: `<command 2>`
3. Confirm: <success indicator>

## Validation Checklist
- [ ] <check 1>
- [ ] <check 2>
- [ ] <check 3>

See [REFERENCE.md](./REFERENCE.md) for <topic>.
```

**After writing each SKILL.md, immediately run `wc -w <path>/SKILL.md`. If count > 150, trim before continuing.**

### Trigger Phrase Specificity Rules

- `description` MUST contain ≥3 trigger phrases
- Each phrase MUST be 3+ words (not generic like "deploy app")
- Trigger phrases MUST NOT overlap between skills
- Canonical trigger phrases for the 7-skill default spec:
  - **agents-md-gen**: "create AGENTS.md", "generate AGENTS.md", "update agent onboarding", "generate agent context file", "create AGENTS file"
  - **kafka-k8s-setup**: "deploy Kafka", "install Kafka on Kubernetes", "set up Kafka on Kubernetes", "configure event streaming", "set up message broker"
  - **postgres-k8s-setup**: "deploy PostgreSQL", "set up database", "install Postgres on Kubernetes", "run migrations", "set up LearnFlow schema"
  - **fastapi-dapr-agent**: "scaffold FastAPI service", "create FastAPI service", "new microservice", "scaffold [name]-service", "create agent service with Dapr"
  - **mcp-code-execution**: "wrap MCP calls", "MCP code execution pattern", "optimize MCP token usage", "create MCP client script", "reduce MCP context bloat"
  - **nextjs-k8s-deploy**: "deploy frontend", "deploy Next.js", "containerize Next.js app", "push frontend to Kubernetes", "update frontend deployment"
  - **docusaurus-deploy**: "deploy docs", "build documentation site", "deploy Docusaurus", "publish documentation", "deploy documentation site"

### Script Rules

- Return ≤5 lines stdout on success or failure
- Redirect verbose output to `/tmp/<skill>-<action>.log`
- Success format: `✓ <message>` | Failure format: `✗ <message>`
- All `.sh` and `.py` scripts MUST be `chmod +x`
- Deploy scripts MUST be idempotent

### Idempotency Patterns (ALL deployment scripts)

- Helm: `helm upgrade --install` (NOT `helm install`)
- Kubernetes: `kubectl apply` (NOT `kubectl create`)
- Namespace: `kubectl create namespace <ns> --dry-run=client -o yaml | kubectl apply -f -`
- SQL migrations: use `schema_migrations` table with `ON CONFLICT DO NOTHING`
- File generation (scaffold.py): overwrite silently — no error if file exists

### Cross-Agent Compatibility

All SKILL.md files MUST use `.claude/skills/<name>/` path — read natively by both **Claude Code AND Goose**. Scripts MUST use POSIX bash or Python 3 only — no agent-specific APIs inside scripts.

### Edge Case Handling

Every deployment script MUST handle:

| Edge Case | Required Output | Exit |
|-----------|----------------|------|
| kubectl connection refused | `✗ kubectl: connection refused — run minikube start` | 1 |
| Missing required argument | `Usage: <script> <arg1> [arg2]` | 1 |
| Docker daemon down | `✗ Docker daemon not accessible — ensure Docker Desktop is running` | 1 |
| Resource already exists | Idempotent success (identical to first run) | 0 |

---

## 5. Execution Order

Build in this exact order:

1. `common/` utilities — prerequisite for all skills
2. `agents-md-gen`
3. `kafka-k8s-setup`
4. `postgres-k8s-setup`
5. `fastapi-dapr-agent`
6. `mcp-code-execution`
7. `nextjs-k8s-deploy`
8. `docusaurus-deploy`
9. `README.md` + `docs/skill-development-guide.md`
10. `AGENTS.md` — invoke agents-md-gen after all other files exist

---

## 6. Common Utilities (Build First)

Create these BEFORE any skill script that sources them.

### `.claude/skills/common/checks.sh`

```bash
#!/bin/bash
# Shared prerequisite checks — sourced by all deploy.sh scripts
# Usage: source "$(dirname "$0")/../../common/checks.sh"

check_kubectl() {
    if ! command -v kubectl &>/dev/null; then
        echo "✗ kubectl not found — install kubectl and run: minikube start"; exit 1
    fi
    if ! kubectl cluster-info &>/dev/null 2>&1; then
        echo "✗ kubectl cannot reach cluster — run: minikube start --cpus=4 --memory=8192"; exit 1
    fi
}

check_helm() {
    if ! command -v helm &>/dev/null; then
        echo "✗ helm not found — install Helm 3.12+: https://helm.sh/docs/intro/install/"; exit 1
    fi
}

check_docker() {
    if ! command -v docker &>/dev/null; then
        echo "✗ docker not found — install Docker 24+"; exit 1
    fi
    if ! docker info &>/dev/null 2>&1; then
        echo "✗ docker daemon not running — start Docker Desktop or dockerd"; exit 1
    fi
}

check_minikube_running() {
    if ! command -v minikube &>/dev/null; then
        echo "✗ minikube not found — install minikube 1.32+"; exit 1
    fi
    local status
    status=$(minikube status --format='{{.Host}}' 2>/dev/null)
    if [ "$status" != "Running" ]; then
        echo "✗ minikube not running — run: minikube start --cpus=4 --memory=8192 --driver=docker"; exit 1
    fi
}

check_python3() {
    if ! command -v python3 &>/dev/null; then
        echo "✗ python3 not found — install Python 3.11+"; exit 1
    fi
}

require_env() {
    local var_name="$1"
    local description="$2"
    if [ -z "${!var_name}" ]; then
        echo "✗ Required environment variable $var_name is not set — $description"; exit 1
    fi
}
```

### `.claude/skills/common/python_checks.py`

```python
#!/usr/bin/env python3
"""Shared Python helpers for all verify.py scripts."""
import subprocess, json, sys, time

def kubectl_get_json(args: list[str]) -> dict:
    result = subprocess.run(["kubectl"] + args + ["-o", "json"], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"kubectl {' '.join(args)} failed: {result.stderr.strip()}")
    return json.loads(result.stdout)

def wait_for_pods(namespace: str, timeout: int = 300, expected_count: int = None) -> tuple[int, int]:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            data = kubectl_get_json(["get", "pods", "-n", namespace])
            pods = data.get("items", [])
            if not pods: time.sleep(5); continue
            total = len(pods)
            running = sum(1 for p in pods if p.get("status", {}).get("phase") == "Running")
            target = expected_count if expected_count is not None else total
            if running >= target and running > 0: return running, total
        except Exception: pass
        time.sleep(10)
    try:
        data = kubectl_get_json(["get", "pods", "-n", namespace])
        pods = data.get("items", [])
        total = len(pods)
        running = sum(1 for p in pods if p.get("status", {}).get("phase") == "Running")
        return running, total
    except Exception: return 0, 0

def print_success(msg: str): print(f"✓ {msg}")
def print_failure(msg: str): print(f"✗ {msg}"); sys.exit(1)
```

After creating: `chmod +x .claude/skills/common/checks.sh .claude/skills/common/python_checks.py`

---

## 7. Per-Skill Instructions

For each skill: create directory, write SKILL.md + scripts + REFERENCE.md, `chmod +x` all scripts, verify `wc -w SKILL.md ≤ 150`, print confirmation.

---

### agents-md-gen

**Trigger phrases**: "create AGENTS.md", "generate AGENTS.md", "update agent onboarding", "generate agent context file", "create AGENTS file"

**Files to create**: `SKILL.md`, `scripts/generate.py`, `REFERENCE.md`

**stdout contracts**: `generate.py` → `✓ AGENTS.md generated — 5 sections`

**Confirm**: `✓ agents-md-gen complete — 3 files created`

---

### kafka-k8s-setup

**Trigger phrases**: "deploy Kafka", "install Kafka on Kubernetes", "set up Kafka on Kubernetes", "configure event streaming", "set up message broker"

**Files to create**: `SKILL.md`, `scripts/deploy.sh`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `deploy.sh` → `✓ Kafka deployed to namespace 'kafka'`
- `verify.py` → `✓ Kafka ready — N/N pods running`

**Idempotency**: `helm upgrade --install`; namespace via dry-run apply. Run twice — second run: identical stdout, exit 0.

**Confirm**: `✓ kafka-k8s-setup complete — 4 files created`

---

### postgres-k8s-setup

**Trigger phrases**: "deploy PostgreSQL", "set up database", "install Postgres on Kubernetes", "run migrations", "set up LearnFlow schema"

**Files to create**: `SKILL.md`, `scripts/deploy.sh`, `scripts/migrate.py`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `deploy.sh` → `✓ PostgreSQL deployed to namespace 'postgres'`
- `migrate.py` → `✓ Migrations complete — N applied, M skipped`
- `verify.py` → `✓ PostgreSQL ready — N tables verified`

**Idempotency**: `helm upgrade --install`; `migrate.py` uses `schema_migrations` with `ON CONFLICT DO NOTHING`. Run twice — second run: identical stdout, exit 0.

**Confirm**: `✓ postgres-k8s-setup complete — 5 files created`

---

### fastapi-dapr-agent

**Trigger phrases**: "scaffold FastAPI service", "create FastAPI service", "new microservice", "scaffold [name]-service", "create agent service with Dapr"

**Files to create**: `SKILL.md`, `scripts/scaffold.py`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `scaffold.py --name <service-name>` → `✓ <name>-service scaffold complete — 6 files created`
- `verify.py` → `✓ <name>-service scaffold verified`

**Arguments**: `scaffold.py --name <service-name>`. Overwrite silently if files exist.

**Confirm**: `✓ fastapi-dapr-agent complete — 4 files created`

---

### mcp-code-execution

**Trigger phrases**: "wrap MCP calls", "MCP code execution pattern", "optimize MCP token usage", "create MCP client script", "reduce MCP context bloat"

**Files to create**: `SKILL.md`, `scripts/mcp_client.py`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `mcp_client.py` → `✓ MCP client generated at <path> — est. N tokens vs M tokens direct`
- `verify.py` → `✓ MCP client working — returned N bytes (filtered to M lines)`

**Confirm**: `✓ mcp-code-execution complete — 4 files created`

---

### nextjs-k8s-deploy

**Trigger phrases**: "deploy frontend", "deploy Next.js", "containerize Next.js app", "push frontend to Kubernetes", "update frontend deployment"

**Files to create**: `SKILL.md`, `scripts/build.sh`, `scripts/deploy.sh`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `build.sh` → `✓ Image built and loaded into Minikube`
- `deploy.sh` → `✓ Frontend deployed to Kubernetes`
- `verify.py` → `✓ Frontend running — HTTP 200 at <url>`

**Idempotency**: `kubectl apply -f`; `minikube image load` safe to re-run. Run twice — second run: identical stdout, exit 0.

**Confirm**: `✓ nextjs-k8s-deploy complete — 5 files created`

---

### docusaurus-deploy

**Trigger phrases**: "deploy docs", "build documentation site", "deploy Docusaurus", "publish documentation", "deploy documentation site"

**Files to create**: `SKILL.md`, `scripts/build.sh`, `scripts/deploy.sh`, `scripts/verify.py`, `REFERENCE.md`

**stdout contracts**:
- `build.sh` → `✓ Docusaurus built and image loaded into Minikube`
- `deploy.sh` → `✓ Docs deployed to Kubernetes`
- `verify.py` → `✓ Docs live at <url>`

**Idempotency**: `kubectl apply -f`; rebuild and reload image on each run. Run twice — second run: identical stdout, exit 0.

**Confirm**: `✓ docusaurus-deploy complete — 5 files created`

---

## 8. Final Verification

After all skills are built, run these checks and report each line:

```bash
# Check 1: SKILL.md frontmatter valid
for d in .claude/skills/*/; do
  head -1 "$d/SKILL.md" | grep -q '^---' && echo "✓ $d frontmatter valid" || echo "✗ $d frontmatter missing"
done

# Check 2: All scripts are executable
find .claude/skills -name "*.sh" -o -name "*.py" | while read f; do
  [ -x "$f" ] && echo "✓ $f executable" || echo "✗ $f not executable"
done

# Check 3: Token count per SKILL.md
for skill_dir in .claude/skills/*/; do
  skill=$(basename "$skill_dir")
  count=$(wc -w < "$skill_dir/SKILL.md")
  [ "$count" -le 150 ] && echo "✓ $skill: $count words" || echo "✗ $skill: $count words — OVER BUDGET"
done
```

**Any `✗` requires immediate fix before printing the Final Summary.**

---

## 9. Final Summary Format

Print exactly this when all checks pass:

```
✓ skills-library complete
  - N skills created
  - All scripts executable
  - All SKILL.md files under 150 tokens
  - Ready for Claude Code + Goose testing
```

---

## Appendix: Spec Substitution Guide

To use this prompt with a different skill set:

1. Copy `build-prompt.md`
2. Replace the `<spec>` block with your custom spec
3. Update Section 3 (Repository Structure) to match your skill count
4. Update Section 5 (Execution Order) to list your skills
5. Update Section 7 (Per-Skill Instructions) with your skill sub-sections

**Minimal 2-skill spec example**:

```markdown
## Required Skills

1. redis-k8s-setup
   - Purpose: Deploy Redis on Kubernetes via Helm
   - Scripts: deploy.sh (helm upgrade --install), verify.py (check pods running)

2. argocd-deploy
   - Purpose: Deploy application manifests via ArgoCD GitOps
   - Scripts: deploy.sh (argocd app create/sync), verify.py (check sync status)
```

Expected output: `✓ redis-k8s-setup complete — 3 files created` / `✓ argocd-deploy complete — 3 files created` / `✓ skills-library complete — 2 skills created`
