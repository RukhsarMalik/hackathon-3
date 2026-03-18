# Implementation Plan: Skills-Library Autonomous Build Prompt

**Branch**: `002-skills-build-prompt` | **Date**: 2026-03-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-skills-build-prompt/spec.md`

## Summary

Create a reusable, self-contained autonomous build prompt (`build-prompt.md`) that instructs
any AAIF-compatible AI agent to produce a complete skills-library repository from a spec
document. The prompt contains universal SKILL.md rules, edge case handling, a fixed build
order, and an inline validation protocol. The spec is injected via an XML-tag `<spec>` block,
making the prompt reusable with any skills spec by substitution — no structural edits required.

Additionally, create an `implement-prompt.md` (the more focused execution variant) that can
be used when the spec is already known and the goal is maximum autonomy for a specific
skills set.

## Technical Context

**Language/Version**: Markdown (prompt artifacts); Bash 5.x + Python 3.11 (generated scripts)
**Primary Dependencies**: Claude Code CLI / Goose CLI (for execution); `wc`, `find`, `head` (shell tools for validation)
**Storage**: N/A — prompt artifacts are static documents; no database
**Testing**: Manual agent invocation + output verification per quickstart.md scenarios
**Target Platform**: Claude Code CLI, Goose CLI, any AAIF-compatible agent
**Project Type**: Document/prompt artifact (single project, no web/mobile)
**Performance Goals**: Single session completion; no time SLA beyond "reasonable agent session"
**Constraints**: SKILL.md ≤150 words; scripts ≤5 lines stdout; idempotent deployments
**Scale/Scope**: 7 skills (default spec); extensible to N skills via spec substitution

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Skills-First Development | ✅ PASS | The prompt IS a skill-building tool; all outputs follow SKILL.md + scripts/ pattern |
| II. Token Efficiency | ✅ PASS | Build prompt enforces ≤150 word budget per SKILL.md; inline `wc -w` checks after each skill |
| III. Agentic Autonomy | ✅ PASS | Single prompt → complete repository; no manual steps in generated skill instructions |
| IV. Cross-Agent Portability | ✅ PASS | Same prompt works on Claude Code and Goose; no agent-specific constructs in generated files |
| V. Cloud-Native Architecture | ✅ N/A | Build prompt itself doesn't deploy services; generated skills follow cloud-native patterns |
| VI. Spec-Driven Development | ✅ PASS | spec.md exists; plan.md (this file); tasks.md to be generated via /sp.tasks |
| VII. Security & Sandbox | ✅ PASS | No secrets in prompt; generated scripts use env vars; non-root Docker images |
| VIII. Observability & GitOps | ✅ N/A | Prompt is a document artifact; generated deployment skills follow observability patterns |

**Gate Result**: PASS — all applicable principles satisfied, no violations.

## Project Structure

### Documentation (this feature)

```text
specs/002-skills-build-prompt/
├── plan.md              # This file (/sp.plan output)
├── research.md          # Phase 0 output — 7 research decisions resolved
├── data-model.md        # Phase 1 output — 6 entities (Prompt, Spec, Skill, SKILL.md, Script, REFERENCE)
├── quickstart.md        # Phase 1 output — 5 integration scenarios
├── contracts/
│   └── build-prompt-contract.md  # Input/output, per-skill output, validation protocol
└── tasks.md             # Phase 2 output (/sp.tasks — not yet created)
```

### Source Code (repository root)

```text
specs/002-skills-build-prompt/
├── build-prompt.md          # PRIMARY ARTIFACT — the reusable autonomous build prompt
└── implement-prompt.md      # SECONDARY ARTIFACT — focused execution variant (7-skill specific)
```

**Structure Decision**: The build prompt artifacts live in the spec directory (not at repo root)
because they are design-time documents used to instruct agents building a skills-library,
not runtime code. The spec directory is the correct home for the artifact being specified.

## Phase 0: Research Summary

All 7 decisions resolved in `research.md`. Key outcomes:

1. **Prompt structure**: User-turn, self-contained (not system prompt) — AAIF portability
2. **Spec injection**: `<spec>` XML tag block with `[PASTE YOUR FULL SPEC DOCUMENT HERE]` placeholder
3. **Token enforcement**: Inline `wc -w` check after each skill with halt-and-fix instruction
4. **Build order**: Canonical fixed order (agents-md-gen → kafka → postgres → fastapi → mcp → nextjs → docusaurus → docs)
5. **Common utilities**: Shared `common/` directory (`checks.sh` + `python_checks.py`) built in foundational phase
6. **Reusability**: `<spec>` block is the only substitutable element; rules are universal
7. **Validation**: Agent self-check via inline shell commands in Final Verification section

## Phase 1: Design Summary

### Build Prompt Architecture

The build prompt (`build-prompt.md`) has these sections:

```markdown
# Skills-Library Build Prompt

## Task Description
[One-paragraph statement of goal — tells agent what it's building and why]

## Spec Reference
<spec>
[PASTE YOUR FULL SPEC DOCUMENT HERE]
</spec>

## Repository Structure
[Directory tree derived from spec — agent fills skill names from spec]

## Rules You MUST Follow
### SKILL.md Rules
### Script Rules
### Script-Specific Rules (per-skill contract)
### Edge Case Handling

## Execution Order
[Numbered list — canonical dependency order]

## Common Utilities (Foundational Phase)
[Instructions to create common/checks.sh and common/python_checks.py FIRST]

## Per-Skill Instructions
[For each skill: create files, chmod, confirm "✓ <name> complete — N files created"]

## Final Verification
[Shell commands: frontmatter check, permissions check, wc -w check]

## Final Summary Format
[Expected output template for agent to confirm completion]
```

### SKILL.md Blueprint (Universal Template)

Every skill generated by the build prompt MUST produce a SKILL.md matching this blueprint:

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
1. Run deployment: `bash scripts/deploy.sh`
2. Verify status: `python scripts/verify.py`
3. Confirm [specific success indicator]

## Validation Checklist
- [ ] [check 1]
- [ ] [check 2]
- [ ] [check 3]

See [REFERENCE.md](./REFERENCE.md) for [configuration / troubleshooting / details].
```

**Token budget**: 90–130 words for body; 20–25 words for frontmatter. Total ≤150 words.

### Skill-Specific Script Contracts

Derived from `contracts/build-prompt-contract.md`:

| Skill | Scripts | stdout contract |
|-------|---------|----------------|
| agents-md-gen | generate.py | `✓ AGENTS.md generated — 5 sections` |
| kafka-k8s-setup | deploy.sh, verify.py | `✓ Kafka deployed to namespace 'kafka'` / `✓ Kafka ready — N/N pods running` |
| postgres-k8s-setup | deploy.sh, migrate.py, verify.py | `✓ PostgreSQL deployed` / `✓ Migrations complete — N applied, M skipped` / `✓ PostgreSQL ready — N tables verified` |
| fastapi-dapr-agent | scaffold.py, verify.py | `✓ <name>-service scaffold complete — 6 files created` |
| mcp-code-execution | mcp_client.py, verify.py | `✓ MCP client generated at <path> — est. N tokens vs M tokens direct` |
| nextjs-k8s-deploy | build.sh, deploy.sh, verify.py | `✓ Image built and loaded` / `✓ Frontend deployed` / `✓ Frontend running — HTTP 200 at <url>` |
| docusaurus-deploy | build.sh, deploy.sh, verify.py | `✓ Docusaurus built and image loaded` / `✓ Docs deployed` / `✓ Docs live at <url>` |

### Edge Case Rules (injected into build prompt)

Every script generated by the build prompt MUST handle:

| Edge Case | Required Output | Exit |
|-----------|----------------|------|
| `kubectl` connection refused | `✗ kubectl: connection refused — run minikube start` | 1 |
| Missing required argument | `Usage: <script> <arg1> [arg2]` | 1 |
| Docker daemon down | `✗ Docker daemon not accessible — ensure Docker Desktop is running` | 1 |
| Resource already exists | Idempotent success message (identical to first run) | 0 |

### Architecture Decisions

**AD-001: Prompt as Product**
The build prompt is the primary deliverable, not the skills it generates. The prompt encodes
AAIF best practices and is reusable across different skill specifications. This framing aligns
with the hackathon evaluation criterion "Skills Autonomy (15%)".

**AD-002: XML Tags for Spec Injection**
`<spec>...</spec>` tags provide clear delimiters that both Claude and Goose parse reliably.
The placeholder text `[PASTE YOUR FULL SPEC DOCUMENT HERE]` is detectable as a sentinel value.
See research.md Decision 2 for alternatives considered.

**AD-003: Inline Token Enforcement**
The build prompt includes `wc -w` checks after each skill rather than post-build batch
validation. This matches the "fix early, not late" pattern that prevented cascading violations
in the 001-skills-library session.

**AD-004: Common Utilities as Foundational Phase**
`common/checks.sh` and `common/python_checks.py` are built in an explicit foundational step
before any skill scripts are created. This prevents forward-reference errors where deploy.sh
tries to `source ../common/checks.sh` before the file exists.

**AD-005: Two Prompt Variants**
- `build-prompt.md`: Generic, spec-parameterized — for reuse with different skill specs
- `implement-prompt.md`: Specific to 7-skill skills-library — for hackathon submission and testing

📋 Architectural decision detected: Dual-variant prompt design (generic + specific). The
reusability vs. specificity tradeoff is architecturally significant. Document?
Run `/sp.adr dual-variant-build-prompt`

## Complexity Tracking

No constitution violations requiring justification.

The only "complexity" is the dual-prompt artifact (build-prompt.md + implement-prompt.md).
This is justified by distinct use cases: one for reuse across hackathons/projects, one for
this specific deliverable. Both are documents (not code), so maintenance overhead is low.
