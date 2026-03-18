# Skill Development Guide

This guide explains how to create a new Skill following the AAIF/MCP Code Execution pattern.

---

## The Pattern

```
.claude/skills/<name>/
├── SKILL.md        (~100 tokens — what the agent loads)
├── REFERENCE.md    (deep docs — loaded only on demand)
└── scripts/
    ├── deploy.sh   (executed, never loaded into context)
    └── verify.py   (returns minimal output only)
```

**Token math**:
- SKILL.md: ~100 tokens (loaded when triggered)
- Scripts: 0 tokens (executed as subprocesses)
- Final output: ~10 tokens ("✓ Done")
- **Total: ~110 tokens** vs ~50,000 for direct MCP

---

## SKILL.md Format

```markdown
---
name: my-skill-name
description: >
  One-sentence description. What it does and when an agent should use it.
  Use when: "trigger phrase 1", "trigger phrase 2", "trigger phrase 3"
allowed-tools: Bash
---

# Skill Title

## When to Use
- Specific situation that triggers this skill
- Another situation (list 2-4 items)

## Instructions
1. Run: `bash .claude/skills/<name>/scripts/deploy.sh`
2. Verify: `python .claude/skills/<name>/scripts/verify.py`
3. Confirm output shows "✓ ..."

## Validation Checklist
- [ ] Expected outcome 1
- [ ] Expected outcome 2

See [REFERENCE.md](./REFERENCE.md) for configuration options.
```

**Token budget rules**:
- Keep SKILL.md under **150 tokens** (check with `wc -w SKILL.md`)
- `description` field is where agents find trigger phrases — make it specific
- Instructions must be executable without human judgment (no "decide which option")

---

## Script Requirements

### Output Contract (CRITICAL)
Every script MUST:
- Return **≤ 5 lines** to stdout on both success and failure
- Print success as: `✓ <description>` (with ✓ prefix)
- Print failure as: `✗ <description>: <reason>` (with ✗ prefix)
- Exit with code `0` on success, non-zero on failure
- Redirect verbose output to `/tmp/<skill>-<action>.log`

```bash
# ✅ Correct
echo "✓ Kafka deployed to namespace 'kafka'"

# ❌ Wrong — too verbose
helm install kafka ... # (this would dump 50 lines to stdout)
```

### Idempotency (REQUIRED)
Every deployment script MUST be safe to run twice:
```bash
# ✅ Idempotent
helm upgrade --install kafka ...    # upgrade-or-install
kubectl apply -f manifest.yaml      # apply is idempotent
--create-namespace --dry-run=client # create only if missing

# ❌ Not idempotent
helm install kafka ...              # fails if already installed
kubectl create namespace kafka      # fails if namespace exists
```

### Prerequisite Checks
Source the shared checks at the top of every `deploy.sh`:
```bash
#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

check_kubectl
check_helm
check_minikube_running
```

### Python Scripts
Import shared helpers at the top of every `verify.py`:
```python
#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../common'))
from python_checks import wait_for_pods, print_success, print_failure
```

---

## REFERENCE.md Format

REFERENCE.md is loaded **on demand only** — never automatically. Keep it comprehensive.

```markdown
# Reference: <skill-name>

## Configuration Options
[Detailed config parameters]

## Advanced Usage
[Complex scenarios]

## Troubleshooting
[Common errors and fixes]
```

---

## Skill Development Lifecycle

```
1. Write SKILL.md (≤150 tokens, trigger conditions, validation checklist)
2. Write scripts/ (execution logic, minimal output, idempotent)
3. Write REFERENCE.md (deep docs)
4. chmod +x scripts/*.sh scripts/*.py
5. Test on Claude Code: single prompt → skill auto-triggered → task complete
6. Test on Goose: identical prompt → identical result
7. Validate token count: wc -w SKILL.md (must be ≤150)
8. Validate idempotency: run deploy script twice, confirm same output
9. Commit: "feat: add <skill-name> skill — validated on Claude Code and Goose"
```

---

## Validation Checklist (per skill)

Before committing:

- [ ] `wc -w SKILL.md` ≤ 150
- [ ] All scripts are executable: `ls -la scripts/`
- [ ] Deploy script run twice = same success output
- [ ] Verify script returns ≤ 5 lines
- [ ] REFERENCE.md exists (content is a living doc, any content is fine)
- [ ] Tested on Claude Code with a fresh session
- [ ] Tested on Goose with the same prompt

---

## Cross-Agent Compatibility

Both Claude Code and Goose natively discover `.claude/skills/`. No configuration needed.

```bash
# Claude Code
claude
# "deploy Kafka" → triggers kafka-k8s-setup automatically

# Goose
goose
# "deploy Kafka" → triggers kafka-k8s-setup automatically
```

Goose's skill priority order (later = higher priority):
1. `~/.claude/skills/` (global)
2. `./.claude/skills/` ← **our path** (project-level)
3. `./.goose/skills/` (project-level Goose-specific, overrides ours if conflict)

---

## Using the Build Prompt

Instead of building skills manually, you can use the autonomous build prompt to create a complete skills-library in a single agent session.

### Prompt Artifacts

| File | Purpose |
|------|---------|
| [`specs/002-skills-build-prompt/build-prompt.md`](../specs/002-skills-build-prompt/build-prompt.md) | Reusable build prompt — paste your spec into the `<spec>` block |
| [`specs/002-skills-build-prompt/implement-prompt.md`](../specs/002-skills-build-prompt/implement-prompt.md) | Direct-submit variant — 7-skill spec already inlined, no pasting required |

### Spec Substitution

To build a custom skill set with `build-prompt.md`:
1. Copy `build-prompt.md`
2. Replace the `<spec>` block with your custom spec
3. Submit to Claude Code or Goose: `claude` → paste prompt → Enter

See [`quickstart.md`](../specs/002-skills-build-prompt/quickstart.md) for full usage scenarios including Goose, idempotency testing, and edge cases.

---

## Example: Adding prometheus-grafana-setup

```bash
# 1. Create directories
mkdir -p .claude/skills/prometheus-grafana-setup/scripts

# 2. Write SKILL.md (keep under 150 tokens)
cat > .claude/skills/prometheus-grafana-setup/SKILL.md << 'SKILL'
---
name: prometheus-grafana-setup
description: >
  Deploy Prometheus and Grafana monitoring stack to Kubernetes.
  Use when: "set up monitoring", "deploy Prometheus", "install Grafana",
  "add observability", "set up metrics"
allowed-tools: Bash
---

# Prometheus + Grafana Setup

## When to Use
- Setting up monitoring for LearnFlow services
- User says "deploy monitoring", "set up Prometheus and Grafana"

## Instructions
1. Deploy: `bash .claude/skills/prometheus-grafana-setup/scripts/deploy.sh`
2. Verify: `python .claude/skills/prometheus-grafana-setup/scripts/verify.py`

## Validation Checklist
- [ ] All monitoring pods in Running state
- [ ] Grafana accessible at local URL

See [REFERENCE.md](./REFERENCE.md) for dashboard configuration.
SKILL

# 3. Write scripts (implement + verify)
# ... (follow contracts above)

# 4. chmod
chmod +x .claude/skills/prometheus-grafana-setup/scripts/*.sh
chmod +x .claude/skills/prometheus-grafana-setup/scripts/*.py

# 5. Test and commit
```
