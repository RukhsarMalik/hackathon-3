# Contract: Build Prompt Input/Output

**Feature**: 002-skills-build-prompt
**Date**: 2026-03-08

---

## Build Prompt Contract

### Input

```
<build-prompt>
  <task>Build complete skills-library from spec</task>
  <spec>[Spec document — markdown text]</spec>
  <rules>[Universal rules — not modified]</rules>
</build-prompt>
```

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| spec content | markdown text | YES | MUST NOT be literal placeholder text |
| spec skill list | list of skill names | YES | Each name MUST be kebab-case |
| spec script descriptions | per-skill descriptions | YES | ≥1 script per skill |

### Output (Success)

```
✓ <skill-name> complete — N files created
[... repeated for each skill ...]
✓ skills-library complete
  - N skills created
  - All scripts executable
  - All SKILL.md files under 150 tokens
  - Ready for Claude Code + Goose testing
```

### Output (Failure)

```
✗ <skill-name>/SKILL.md exceeds 150 words (N words) — trimming before continuing
```
or
```
✗ Spec not provided — replace [PASTE YOUR FULL SPEC DOCUMENT HERE] with actual spec
```

### Exit Conditions

| Condition | Behavior |
|-----------|----------|
| All skills created and validated | Print final summary, exit 0 |
| SKILL.md token violation | Trim inline, re-count, continue |
| Empty spec block | Halt with message, do not create any files |
| Missing required script in spec | Generate best-guess script with TODO comment, note in summary |

---

## Per-Skill Output Contract

Each skill directory MUST satisfy this contract after the build prompt completes:

### SKILL.md

```yaml
---
name: <skill-name>          # kebab-case, matches directory name
description: >              # ≥2 trigger phrases
  <purpose>. Use when: "<trigger 1>", "<trigger 2>", "<trigger 3>"
allowed-tools: Bash [Read] [Write]
---

# <Title>

## When to Use
- [trigger condition 1]
- [trigger condition 2]

## Instructions
1. Run: `<script command 1>`
2. Run: `<script command 2>`
3. Confirm: [success indicator]

## Validation Checklist
- [ ] [check 1]
- [ ] [check 2]
- [ ] [check 3]

See [REFERENCE.md](./REFERENCE.md) for [topic].
```

**Constraints**: wc -w of body ≤ 150; YAML valid; 3 sections present

### scripts/ directory

| Script type | Filename | stdout | Exit |
|-------------|----------|--------|------|
| Deploy | deploy.sh | `✓ <resource> deployed to namespace '<ns>'` | 0 success / 1 fail |
| Verify | verify.py | `✓ <resource> ready — N/N pods running` | 0 success / 1 fail |
| Build | build.sh | `✓ Image <name> built and loaded into Minikube` | 0 success / 1 fail |
| Scaffold | scaffold.py | `✓ <name>-service scaffold complete — N files created` | 0 success / 1 fail |
| Generate | generate.py | `✓ AGENTS.md generated — N sections` | 0 success / 1 fail |
| Migrate | migrate.py | `✓ Migrations complete — N applied, M skipped` | 0 success / 1 fail |
| MCP client | mcp_client.py | `✓ MCP client generated at <path>` | 0 success / 1 fail |

---

## Validation Protocol Contract

After all skills are built, the agent MUST execute these checks and report results:

```bash
# Check 1: SKILL.md exists and has valid YAML frontmatter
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

**Expected output**: All lines start with `✓`; any `✗` requires immediate fix before final summary
