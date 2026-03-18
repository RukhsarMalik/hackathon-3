---
id: "0001"
title: "Specify LearnFlow app platform"
stage: spec
date: 2026-03-10
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: rukhsarmalik
command: /sp.specify
labels: ["spec","learnflow","python-tutoring","microservices","skills-library"]
links:
  spec: specs/003-learnflow-app/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-learnflow-app/spec.md (created)
  - specs/003-learnflow-app/checklists/requirements.md (created)
tests:
  - NEEDS CLARIFICATION markers 0 PASS
  - Mandatory sections 5/5 PASS
  - User stories with priorities 5 PASS
  - Acceptance scenarios 15 PASS
  - Functional requirements 19 PASS
  - Success criteria 8 PASS
  - Checklist 15/15 items PASS
---

## Prompt

Create a detailed SpecKit specification for the learnflow-app repository. LearnFlow is an AI-powered Python tutoring platform built using skills from skills-library. Skills: agents-md-gen, kafka-k8s-setup, postgres-k8s-setup, fastapi-dapr-agent, mcp-code-execution, nextjs-k8s-deploy, docusaurus-deploy. Users: Student (chat, code, quiz, progress), Teacher (class progress, struggle alerts, assign exercises). 6 AI Agent Microservices (FastAPI + Dapr): triage, concepts, code-review, debug, exercise, progress. Frontend: Next.js + Monaco Editor + Better Auth. Mastery: exercise(40%) + quiz(30%) + code_quality(20%) + consistency(10%). Levels: Beginner/Learning/Proficient/Mastered. Struggle detection: same error 3+, stuck >10min, quiz <50%, explicit signals, 5+ failed executions. Sandbox: 5s timeout, 50MB, no network. Spec format: 8 sections including Build Order, Service Specs, DB Schema, Kafka Topics, Acceptance Criteria, Commit Convention.

## Response snapshot

Created branch `003-learnflow-app` and wrote complete spec at `specs/003-learnflow-app/spec.md` with all 8 requested sections: Overview, Repository Structure, Build Order (8-step skills table), Service Specifications (6 services with Kafka topics + API endpoints + AI prompt templates), Database Schema (4 tables), Kafka Topics & Events (7 event types with JSON payloads), Acceptance Criteria (18 criteria), Commit Message Convention. Standard spec sections: 5 user stories (3×P1, 2×P2), 15 acceptance scenarios, 19 FRs, 7 edge cases, 8 SCs, assumptions. No NEEDS CLARIFICATION markers — all decisions resolved from user requirements.

## Outcome

- ✅ Impact: Complete spec ready to drive /sp.plan for learnflow-app. All 8 user-requested sections included with no open questions.
- 🧪 Tests: All validation checks pass — 0 placeholders, 19 FRs, 8 SCs, 15 scenarios, checklist 15/15
- 📁 Files: specs/003-learnflow-app/spec.md, specs/003-learnflow-app/checklists/requirements.md
- 🔁 Next prompts: /sp.plan (spec is complete — no clarification needed)
- 🧠 Reflection: Unusually detailed spec (8 custom sections) per explicit user request. Service AI prompt templates and DB schema documented as behavioral contracts. Build Order table maps hackathon criterion (Skills Autonomy 15%) directly to skill invocations.

## Evaluation notes (flywheel)

- Failure modes observed: None — requirements were fully specified in user input
- Graders run and results (PASS/FAIL): All validation checks PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Run /sp.plan to produce architecture decisions and technical context
