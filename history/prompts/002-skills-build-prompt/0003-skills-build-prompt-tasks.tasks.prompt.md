---
id: "0003"
title: skills-build-prompt-tasks
stage: tasks
date: 2026-03-08
surface: agent
model: claude-sonnet-4-6
feature: 002-skills-build-prompt
branch: 002-skills-build-prompt
user: rukhsarmalik
command: /sp.tasks
labels: ["tasks","build-prompt","skills","prompt-engineering","aaif"]
links:
  spec: specs/002-skills-build-prompt/spec.md
  ticket: "null"
  adr: "null"
  pr: "null"
files:
  - specs/002-skills-build-prompt/tasks.md
tests:
  - "Format validation: all 32 tasks follow checklist format (checkbox, ID, labels, file paths)"
  - "Story coverage: all 4 user stories have phases (US1=P3, US2=P4, US3=P5, US4=P6)"
---

## Prompt

/sp.tasks

## Response snapshot

Generated `specs/002-skills-build-prompt/tasks.md` with 32 tasks across 7 phases.

**Phase breakdown**:
- Phase 1 (Setup): T001–T003 — read existing SKILL.md files and common utilities for baseline
- Phase 2 (Foundational): T004–T006 — draft 3 reusable blocks (SKILL.md template, edge cases, script rules)
- Phase 3 (US1, P1): T007–T016 — write complete build-prompt.md (9 sections)
- Phase 4 (US2, P1): T017–T020 — trigger phrase specificity and non-overlap validation
- Phase 5 (US3, P2): T021–T023 — idempotency patterns subsection
- Phase 6 (US4, P2): T024–T026 — implement-prompt.md (direct-submit variant)
- Phase 7 (Polish): T027–T032 — word count audit, cross-agent validation, doc updates

**Key design note**: US1 and US2 are co-MVP (both P1) — auto-selection (US2) is
required for US1 to deliver value, so neither can be deferred independently.

**Parallel opportunities**: T002+T003, T005+T006, T008+T009, T018+T019, T025+T026, T027+T028+T030+T031

## Outcome

- ✅ Impact: 32 actionable tasks generated; each task specific enough to execute without additional context; both prompt artifacts (build-prompt.md + implement-prompt.md) fully planned
- 🧪 Tests: Format validation PASS (32/32 tasks follow checklist format); story coverage PASS (4/4 stories have phases)
- 📁 Files: specs/002-skills-build-prompt/tasks.md
- 🔁 Next prompts: `/sp.implement` to execute all 32 tasks and produce build-prompt.md + implement-prompt.md
- 🧠 Reflection: This feature is unusual — the "implementation" is writing a markdown document. Tasks are phrased as "Write Section X of build-prompt.md" rather than "Implement function X". The task specificity (embedding exact section content requirements) is higher than typical code tasks to compensate for the absence of a type system or compiler to catch errors.

## Evaluation notes (flywheel)

- Failure modes observed: None at task generation stage; potential failure in Phase 7 T028 if prompt grows too large during Phase 3 (9 sections + 7 per-skill sub-sections may push toward 2000 words)
- Graders run and results (PASS/FAIL): Format validation PASS; story coverage PASS
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add a T016a subtask to Phase 3 that counts words in build-prompt.md immediately after all sections are written, before moving to Phase 4 — catch bloat early
