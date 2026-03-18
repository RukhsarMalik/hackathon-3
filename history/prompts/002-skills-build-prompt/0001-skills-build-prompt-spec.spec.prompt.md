---
id: "0001"
title: skills-build-prompt-spec
stage: spec
date: 2026-03-08
surface: agent
model: claude-sonnet-4-6
feature: 002-skills-build-prompt
branch: 002-skills-build-prompt
user: rukhsarmalik
command: /sp.specify
labels: ["spec","skills","build-prompt","claude-code","goose","aaif","automation"]
links:
  spec: specs/002-skills-build-prompt/spec.md
  ticket: "null"
  adr: "null"
  pr: "null"
files:
  - specs/002-skills-build-prompt/spec.md
  - specs/002-skills-build-prompt/checklists/requirements.md
tests:
  - "Checklist validation: all 12 items PASS"
  - "No NEEDS CLARIFICATION markers: PASS"
  - "Success criteria are measurable and technology-agnostic: PASS"
---

## Prompt

You are an expert AI engineer. Using the feature specification provided
below, build the complete skills-library repository with all 7 skills
following the official Claude Code SKILL.md pattern.

## Your Task

Build every file for all 7 skills. Do NOT ask questions — infer all
details from the spec. Work autonomously skill by skill.

## Spec Reference

<spec>
[PASTE YOUR FULL SPEC DOCUMENT HERE]
</spec>

## Repository Structure to Create

skills-library/
├── README.md
├── docs/
│   └── skill-development-guide.md
└── .claude/skills/
    ├── agents-md-gen/
    │   ├── SKILL.md
    │   ├── REFERENCE.md
    │   └── scripts/
    │       └── generate.py
    ├── kafka-k8s-setup/
    │   ├── SKILL.md
    │   ├── REFERENCE.md
    │   └── scripts/
    │       ├── deploy.sh
    │       └── verify.py
    ├── postgres-k8s-setup/ [...]
    ├── fastapi-dapr-agent/ [...]
    ├── mcp-code-execution/ [...]
    ├── nextjs-k8s-deploy/ [...]
    └── docusaurus-deploy/ [...]

[full prompt with Rules, Edge Cases, Execution Order, Final Verification as provided]

## Response snapshot

Created spec for `002-skills-build-prompt` — a reusable autonomous build prompt for the skills-library repository.

**Branch**: `002-skills-build-prompt`
**Spec**: `specs/002-skills-build-prompt/spec.md`

4 user stories defined:
- US1 (P1): AI Engineer builds all 7 skills autonomously from single prompt
- US2 (P1): SKILL.md files auto-select correctly in Claude Code and Goose
- US3 (P2): Scripts are idempotent and safe to re-run
- US4 (P2): Build prompt is reusable with any skills spec

12 functional requirements, 7 success criteria, 6 key entities, 5 assumptions.
Checklist: all 12 items PASS — spec ready for `/sp.plan`.

## Outcome

- ✅ Impact: Complete spec for the autonomous build prompt; frames the prompt itself as the product, not the skills
- 🧪 Tests: Checklist requirements.md — all 12 items PASS
- 📁 Files: spec.md + checklists/requirements.md created in specs/002-skills-build-prompt/
- 🔁 Next prompts: `/sp.plan` to generate implementation plan and contracts for the build prompt
- 🧠 Reflection: The spec input was already an implementation-level prompt (build instructions). The spec correctly abstracts this to user-value framing while preserving the measurable constraints (150-word limit, idempotency, 5-line output) as acceptance criteria rather than technical specs.

## Evaluation notes (flywheel)

- Failure modes observed: None — no NEEDS CLARIFICATION markers needed; spec input was detailed enough to infer all decisions
- Graders run and results (PASS/FAIL): Checklist validation — PASS (12/12)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add a US5 for "Build prompt detects and rejects malformed spec documents" to improve robustness framing
