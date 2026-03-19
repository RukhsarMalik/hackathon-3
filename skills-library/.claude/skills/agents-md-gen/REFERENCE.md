# Reference: agents-md-gen

## AGENTS.md Section Reference

| Section | Content | Source |
|---|---|---|
| Repository Purpose | One-line description | README.md first paragraph |
| Directory Structure | 2-level tree | os.walk of repository root |
| Key Conventions | Coding standards | .editorconfig, pyproject.toml, package.json |
| Skills Available | List of skills | .claude/skills/ directory listing |
| Getting Started | Agent onboarding steps | Static template |

## Protected Custom Blocks

Content between `<!-- CUSTOM START -->` and `<!-- CUSTOM END -->` is preserved on every
regeneration. Use this for manual additions that shouldn't be overwritten:

```markdown
<!-- CUSTOM START -->
## Special Instructions for This Repo

- Always check the constitution at .specify/memory/constitution.md
- Run preflight before any skill invocation
<!-- CUSTOM END -->
```

## Idempotency Behavior

- **First run**: Creates AGENTS.md with all 5 sections
- **Subsequent runs**: Updates all auto-generated sections; preserves custom blocks
- **No AGENTS.md exists**: Creates fresh file
- **AGENTS.md exists with custom block**: Updates content, preserves block

## Customization

To add a section, append it after the `<!-- CUSTOM END -->` marker manually.
Re-running generate.py will not overwrite content outside the auto-generated sections.

## Examples

### skills-library output
```markdown
# AGENTS.md
## Repository Purpose
Skills library for Hackathon III — 7 reusable cloud-native Skills.
## Directory Structure
...
## Skills Available
  - `kafka-k8s-setup`: Deploy Apache Kafka on Kubernetes...
```

### learnflow-app output
```markdown
# AGENTS.md
## Repository Purpose
AI-powered Python tutoring platform (LearnFlow).
## Skills Available
  - `fastapi-dapr-agent`: Scaffold FastAPI + Dapr microservice...
```
