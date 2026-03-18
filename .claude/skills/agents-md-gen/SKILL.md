---
name: agents-md-gen
description: >
  Generate or update AGENTS.md for any repository. Inspects directory structure,
  README, and .claude/skills/ to produce complete agent onboarding documentation.
  Use when: "create AGENTS.md", "generate AGENTS.md", "update agent onboarding",
  "generate agent context file", "create AGENTS file"
allowed-tools: Bash, Read, Write
---

# AGENTS.md Generator

## When to Use
- Starting a new repository agents will work in
- Updating agent context after adding new skills or services

## Instructions
1. Run: `python .claude/skills/agents-md-gen/scripts/generate.py`
2. Review the generated `AGENTS.md` at repository root
3. Confirm output: "✓ AGENTS.md generated"

## Validation Checklist
- [ ] AGENTS.md exists at repository root
- [ ] Contains sections: Repository Purpose, Directory Structure, Key Conventions, Skills Available
- [ ] No placeholder text remains

See [REFERENCE.md](./REFERENCE.md) for section customization options.
