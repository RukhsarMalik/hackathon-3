# Quickstart: Skills-Library Build Prompt

**Feature**: 002-skills-build-prompt
**Date**: 2026-03-08

---

## Scenario 1: Build All 7 Skills from Scratch (Primary Flow)

**Setup**: Fresh Claude Code or Goose session in an empty directory.

**Steps**:

1. Copy the build prompt from `specs/002-skills-build-prompt/build-prompt.md`
2. Open `specs/001-skills-library/spec.md` and copy the full contents
3. In the build prompt, replace `[PASTE YOUR FULL SPEC DOCUMENT HERE]` with the spec contents
4. Submit the completed prompt to Claude Code: `claude` → paste prompt → Enter
5. Agent builds skill by skill, confirms each: `✓ kafka-k8s-setup complete — 3 files created`
6. Final verification runs automatically
7. Expected output:
   ```
   ✓ skills-library complete
     - 7 skills created
     - All scripts executable
     - All SKILL.md files under 150 tokens
     - Ready for Claude Code + Goose testing
   ```

**Success Check**: `ls .claude/skills/` shows 7 directories + common/

---

## Scenario 2: Build Skills with Goose

**Setup**: Same directory, Goose installed and configured.

**Steps**:

1. Same as Scenario 1, but use `goose` instead of `claude`
2. Goose reads `.claude/skills/` natively — no configuration change needed
3. Same build prompt works identically
4. Verify: `goose` → "list available skills" → should show all 7 skills

**Cross-agent validation**: If output matches Scenario 1, portability is confirmed.

---

## Scenario 3: Substitute a Different Spec (Reuse Test)

**Setup**: Build prompt + a custom 2-skill spec.

**Custom spec**:
```markdown
## Required Skills

1. redis-k8s-setup
   - Purpose: Deploy Redis on Kubernetes via Helm
   - Scripts: deploy.sh (helm install), verify.py (check pods running)

2. argocd-deploy
   - Purpose: Deploy application manifests via ArgoCD GitOps
   - Scripts: deploy.sh (argocd app create), verify.py (check sync status)
```

**Steps**:

1. Copy build prompt
2. Replace spec block with custom 2-skill spec above
3. Submit — agent should build exactly 2 skill directories
4. Verify: `ls .claude/skills/` shows `redis-k8s-setup/` and `argocd-deploy/` (and `common/`)

**Expected output**:
```
✓ redis-k8s-setup complete — 3 files created
✓ argocd-deploy complete — 3 files created
✓ skills-library complete
  - 2 skills created
  - All scripts executable
  - All SKILL.md files under 150 tokens
  - Ready for Claude Code + Goose testing
```

---

## Scenario 4: Idempotency Validation

**Setup**: Skills already built from Scenario 1.

**Steps**:

1. Run any deployment skill script twice:
   ```bash
   cd .claude/skills/kafka-k8s-setup/scripts
   ./deploy.sh  # First run
   ./deploy.sh  # Second run — must succeed identically
   ```
2. Check exit codes: both must be `0`
3. Check stdout: both must print `✓ Kafka deployed to namespace 'kafka'`
4. No "already installed" errors, no Helm conflicts

---

## Scenario 5: Edge Case — Missing Prerequisites

**Setup**: Minikube not running.

**Steps**:

1. Stop minikube: `minikube stop`
2. Run: `.claude/skills/kafka-k8s-setup/scripts/deploy.sh`
3. Expected output:
   ```
   ✗ kubectl: connection refused — run minikube start
   ```
4. Exit code: `1`
5. No partial state created

---

## New Skill Development Checklist

Use this when the build prompt is used to create a new skill not in the default spec:

- [ ] Skill name is kebab-case
- [ ] SKILL.md has valid YAML frontmatter (name, description with trigger phrases, allowed-tools)
- [ ] SKILL.md body is ≤150 words (`wc -w SKILL.md`)
- [ ] All scripts are executable (`ls -la scripts/`)
- [ ] Scripts return ≤5 lines stdout
- [ ] Verbose output goes to `/tmp/<skill>-<action>.log`
- [ ] Deploy/setup scripts are idempotent (run twice, same result)
- [ ] Missing prerequisite produces actionable error message
- [ ] REFERENCE.md exists and is referenced from SKILL.md
- [ ] Skill tested on Claude Code with a single natural-language prompt
- [ ] Skill tested on Goose with same prompt (cross-agent validation)
