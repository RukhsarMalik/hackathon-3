---
id: "0002"
title: skills-build-prompt-plan
stage: plan
date: 2026-03-08
surface: agent
model: claude-sonnet-4-6
feature: 002-skills-build-prompt
branch: 002-skills-build-prompt
user: rukhsarmalik
command: /sp.plan
labels: ["plan","build-prompt","skills","aaif","prompt-engineering","research"]
links:
  spec: specs/002-skills-build-prompt/spec.md
  ticket: "null"
  adr: "null"
  pr: "null"
files:
  - specs/002-skills-build-prompt/plan.md
  - specs/002-skills-build-prompt/research.md
  - specs/002-skills-build-prompt/data-model.md
  - specs/002-skills-build-prompt/quickstart.md
  - specs/002-skills-build-prompt/contracts/build-prompt-contract.md
tests:
  - "Constitution Check: all 8 principles evaluated — PASS (5 applicable, 3 N/A)"
  - "Research: 7 decisions resolved, 0 NEEDS CLARIFICATION remaining"
---

## Prompt

/sp.plan

## Response snapshot

Generated complete implementation plan for `002-skills-build-prompt`.

**Phase 0 (Research)**: 7 decisions resolved in research.md
- Prompt structure: user-turn self-contained (not system prompt)
- Spec injection: `<spec>` XML tags with detectable placeholder
- Token enforcement: inline `wc -w` after each skill
- Build order: canonical dependency order (agents-md-gen → infra → services → deploy → docs)
- Common utilities: foundational phase before any skill scripts
- Reusability: only `<spec>` block substituted between uses
- Validation: agent self-check via inline shell commands

**Phase 1 (Design)**:
- data-model.md: 6 entities (Build Prompt, Spec Document, Skill, SKILL.md, Script, REFERENCE.md)
- contracts/build-prompt-contract.md: input/output contract, per-skill stdout specs, validation protocol
- quickstart.md: 5 integration scenarios
- plan.md: universal SKILL.md template, skill-specific script contracts table, 5 architecture decisions

**Constitution Check**: PASS — all applicable principles satisfied

**Architecture Decision surfaced**:
📋 AD-005: Dual-variant prompt design (build-prompt.md generic + implement-prompt.md specific).
Run `/sp.adr dual-variant-build-prompt` to document.

## Outcome

- ✅ Impact: Complete implementation plan with 7 research decisions, data model, contracts, and SKILL.md blueprint; ready for /sp.tasks
- 🧪 Tests: Constitution Check PASS (5/5 applicable principles); 0 NEEDS CLARIFICATION remaining
- 📁 Files: plan.md, research.md, data-model.md, quickstart.md, contracts/build-prompt-contract.md
- 🔁 Next prompts: `/sp.tasks` to generate task list; optionally `/sp.adr dual-variant-build-prompt`
- 🧠 Reflection: Build prompt as "prompt engineering product" is an unusual spec — most specs describe software features. Treating the prompt itself as the artifact (with input/output contracts) produced a clean, actionable plan. The dual-variant design (generic + specific) is the key reusability decision.

## Evaluation notes (flywheel)

- Failure modes observed: None — all research decisions resolved from prior implementation learnings
- Graders run and results (PASS/FAIL): Constitution Check PASS; research completeness PASS
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add a formal "prompt testing" section to quickstart.md with expected agent transcripts to enable regression testing of the build prompt
