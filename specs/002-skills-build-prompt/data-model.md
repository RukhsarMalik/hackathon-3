# Data Model: Skills-Library Build Prompt

**Feature**: 002-skills-build-prompt
**Date**: 2026-03-08

---

## Entity Definitions

This feature produces documents and files, not a database schema. Entities below describe
the logical artifacts the build prompt creates and their structural constraints.

---

### Entity: Build Prompt

**What it is**: A self-contained markdown document that instructs any AAIF-compatible AI agent
to build a complete skills-library repository from a spec document.

**Fields**:
- `task_description` — Plain-language statement of goal ("Build every file for all N skills")
- `spec_block` — XML-tag-delimited spec document; substitutable; default = 7-skill spec
- `repository_structure` — Directory tree the agent must create; derived from spec
- `rules` — SKILL.md format rules, script rules, edge case handling; universal (not spec-specific)
- `execution_order` — Ordered list of skills to build; derived from spec priority order
- `post_skill_confirmation` — Per-skill `chmod` + confirmation output format
- `final_verification` — Shell commands to check frontmatter, permissions, and token count

**Relationships**:
- Contains 1 `Spec Document` (injected at runtime)
- Produces N `Skills` (one per skill in spec)

**Validation Rules**:
- `spec_block` MUST NOT contain the literal placeholder `[PASTE YOUR FULL SPEC DOCUMENT HERE]`
- `execution_order` MUST list skills in dependency order (foundational infrastructure before services)
- `rules` section is read-only (not spec-specific); MUST NOT be modified when substituting spec

---

### Entity: Spec Document

**What it is**: The feature specification that defines which skills to build and what they do.
Injected into the Build Prompt's `<spec>` block at runtime.

**Fields**:
- `skill_list` — Ordered list of skill names (kebab-case identifiers)
- `skill_purposes` — One-line purpose per skill
- `script_descriptions` — Per-skill script name + expected output descriptions
- `validation_criteria` — How to confirm each skill worked

**Relationships**:
- Injected into 1 `Build Prompt`
- Defines N `Skills` to be created

**Validation Rules**:
- Skill names MUST be kebab-case (e.g., `kafka-k8s-setup`, not `Kafka Setup`)
- Each skill MUST have at least one script described
- Must not be empty when the Build Prompt is submitted

---

### Entity: Skill

**What it is**: A directory under `.claude/skills/<name>/` containing the executable
unit of agent capability. The primary output of the Build Prompt.

**Fields**:
- `name` — kebab-case identifier; also the directory name
- `skill_md` — SKILL.md file (≤150 words)
- `scripts` — List of executable files under scripts/
- `reference_md` — Optional REFERENCE.md for deep docs
- `word_count` — `wc -w` count of SKILL.md body (MUST be ≤150)

**State Transitions**:
```
pending → created → validated
         ↗        ↘
  (chmod +x)   (token count check)
```

**Relationships**:
- 1 Skill contains 1 SKILL.md, 1 optional REFERENCE.md, and 1..N Scripts
- N Skills form 1 complete Skills Library

---

### Entity: SKILL.md

**What it is**: The minimal instruction file loaded into agent context when the skill is triggered.

**Fields**:
- `name` — YAML frontmatter; matches directory name
- `description` — YAML frontmatter; MUST include trigger phrases
- `allowed_tools` — YAML frontmatter; valid Claude Code tool names
- `when_to_use` — Markdown section; trigger conditions for auto-selection
- `instructions` — Markdown section; step-by-step numbered list referencing scripts
- `validation_checklist` — Markdown section; checklist items for agent self-verification

**Validation Rules**:
- YAML frontmatter MUST be valid (starts and ends with `---`)
- `description` MUST contain ≥2 trigger phrases
- Body MUST NOT exceed 150 words (`wc -w`)
- MUST reference REFERENCE.md by name only (never inline REFERENCE content)
- MUST NOT contain manual steps (steps requiring human decision belong in REFERENCE.md)

---

### Entity: Script

**What it is**: An executable file under `scripts/` that performs the actual work.
Never loaded into agent context — only executed.

**Fields**:
- `filename` — Conventions: `deploy.sh`, `verify.py`, `build.sh`, `scaffold.py`, `generate.py`, `migrate.py`, `mcp_client.py`
- `permissions` — MUST be executable (`chmod +x`)
- `stdout_lines` — MUST be ≤5 lines to stdout
- `log_file` — Verbose output redirected to `/tmp/<skill>-<action>.log`
- `exit_code` — 0 on success, 1 on failure
- `idempotent` — Boolean; all deployment scripts MUST be idempotent

**Validation Rules**:
- File MUST be executable (`-x` permission set)
- MUST handle missing prerequisites with actionable error messages
- Deployment scripts MUST be idempotent (re-run = identical success)
- MUST redirect verbose output to log file

---

### Entity: REFERENCE.md

**What it is**: Detailed documentation loaded on-demand only, not at skill invocation.

**Fields**:
- `section_headings` — Required sections per skill type (defined in contracts/)
- `examples` — Configuration examples, command references, troubleshooting tables
- `escalation_paths` — Steps requiring human decision (extracted from SKILL.md instructions)

**Validation Rules**:
- MUST NOT be auto-loaded at skill invocation (agent loads only when asked)
- MUST be referenced from SKILL.md with `See [REFERENCE.md](./REFERENCE.md)` exactly

---

## Structural Constraints Summary

| Entity | Constraint | Source |
|--------|-----------|--------|
| SKILL.md | ≤150 words (`wc -w`) | Constitution Principle II |
| Script | ≤5 lines stdout | Constitution Principle II |
| Script | Executable permissions | FR-004 |
| Script | Idempotent (deployment) | Constitution Principle III, FR-005 |
| Script | Prerequisite error handling | FR-007 |
| SKILL.md | ≥2 trigger phrases in description | FR-002 |
| Skill dir | `name`, `description`, `allowed-tools` in YAML | FR-002 |
