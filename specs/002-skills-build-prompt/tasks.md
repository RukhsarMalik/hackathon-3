---
description: "Task list for Skills-Library Autonomous Build Prompt"
---

# Tasks: Skills-Library Autonomous Build Prompt

**Input**: Design documents from `/specs/002-skills-build-prompt/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅, quickstart.md ✅

**Organization**: Tasks grouped by user story (US1–US4) to enable independent implementation.
No tests generated (not requested — validation is via agent invocation per quickstart.md).

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no shared dependencies)
- **[Story]**: US1=autonomous build, US2=auto-selection, US3=idempotency, US4=reusability

## Path Conventions

All output paths are relative to repository root:
- Prompt artifacts: `specs/002-skills-build-prompt/`
- Skills (reference): `.claude/skills/<name>/SKILL.md`

---

## Phase 1: Setup

**Purpose**: Extract reusable building blocks from the completed 001-skills-library implementation
to ensure the build prompt encodes proven patterns rather than theoretical ones.

- [X] T001 Read all 7 existing SKILL.md files in `.claude/skills/*/SKILL.md` and record the exact word count (`wc -w`) and trigger phrases for each — this becomes the reference baseline for the SKILL.md template in the build prompt
- [X] T002 [P] Read `.claude/skills/common/checks.sh` to extract the exact bash function signatures (`check_kubectl`, `check_helm`, `check_docker`, `check_minikube_running`, `require_env`) — verbatim content needed for the build prompt's common utilities section
- [X] T003 [P] Read `.claude/skills/common/python_checks.py` to extract the exact function signatures (`wait_for_pods`, `kubectl_get_json`, `print_success`, `print_failure`) — verbatim content needed for the build prompt's common utilities section

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Write the three reusable blocks that appear in both `build-prompt.md` and
`implement-prompt.md`. These MUST be complete before either prompt is written.

**⚠️ CRITICAL**: No prompt file can be written until these blocks are drafted and reviewed.

- [X] T004 Draft the Universal SKILL.md Template block (to be embedded in build-prompt.md SKILL.md Rules section): YAML frontmatter with `name`, `description` (trigger phrases format), `allowed-tools`; body sections `## When to Use`, `## Instructions`, `## Validation Checklist`, `See [REFERENCE.md](./REFERENCE.md)` footer; annotate each line with its constraint (e.g., "description MUST contain ≥2 trigger phrases separated by commas")
- [X] T005 [P] Draft the Edge Case Handling block (to be embedded in both prompts): 4 cases — (1) kubectl connection refused → "✗ kubectl: connection refused — run minikube start" exit 1, (2) missing required arg → usage string exit 1, (3) Docker daemon down → "✗ Docker daemon not accessible — ensure Docker Desktop is running" exit 1, (4) resource already exists → idempotent success identical to first run exit 0
- [X] T006 [P] Draft the Script Rules block (to be embedded in both prompts): max 5 lines stdout; verbose output to `/tmp/<skill>-<action>.log`; success format "✓ <message>"; failure format "✗ <message>"; all `.sh` and `.py` scripts must be `chmod +x`; deploy scripts idempotent via `helm upgrade --install` / `kubectl apply`

**Checkpoint**: Three reusable blocks ready — build-prompt.md and implement-prompt.md can now be written.

---

## Phase 3: User Story 1 — Autonomous Build Prompt Core (Priority: P1) 🎯 MVP

**Goal**: A complete `build-prompt.md` that an AI engineer can submit to Claude Code or Goose
with a spec pasted in and receive the full skills-library with all 7 skills created, validated,
and confirmed — zero follow-up messages.

**Independent Test**: Submit `build-prompt.md` (with 001-skills-library spec pasted) to a fresh
`claude` session → confirm `✓ skills-library complete — 7 skills created` in the output.

### Implementation for User Story 1

- [X] T007 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 1: Task Description — one paragraph stating goal: "Build the complete `.claude/skills/` directory with all skills from the spec below. Do NOT ask questions — infer all details. Work skill by skill." Include explicit "no questions" and "autonomous" directives.
- [X] T008 [P] [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 2: Spec Reference block — use exact XML tag pattern: `<spec>\n[PASTE YOUR FULL SPEC DOCUMENT HERE]\n</spec>`; add detection instruction: "If spec block contains the literal text '[PASTE YOUR FULL SPEC DOCUMENT HERE]', halt immediately and ask the user to provide the spec — do not proceed."
- [X] T009 [P] [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 3: Repository Structure — directory tree showing `.claude/skills/<name>/` pattern with `SKILL.md`, `REFERENCE.md`, `scripts/` subdirs; `common/` shared utilities directory; `README.md` and `docs/skill-development-guide.md` at root
- [X] T010 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 4: Rules — embed the three foundational blocks from Phase 2 (T004–T006): SKILL.md Rules (with Universal SKILL.md Template), Script Rules, Edge Case Handling; add SKILL.md-specific rule "After writing SKILL.md, immediately run `wc -w <path>/SKILL.md` — if count > 150, trim before continuing"
- [X] T011 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 5: Execution Order — numbered list: (1) common/ utilities, (2) agents-md-gen, (3) kafka-k8s-setup, (4) postgres-k8s-setup, (5) fastapi-dapr-agent, (6) mcp-code-execution, (7) nextjs-k8s-deploy, (8) docusaurus-deploy, (9) README.md + skill-development-guide.md, (10) AGENTS.md via agents-md-gen skill
- [X] T012 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 6: Common Utilities — verbatim instructions to create `common/checks.sh` (paste exact function bodies from T002) and `common/python_checks.py` (paste exact function signatures from T003); include "create these FIRST before any skill script that sources them"
- [X] T013 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 7: Per-Skill Instructions — for each of the 7 skills, sub-section with: (a) files to create (SKILL.md + all scripts + REFERENCE.md), (b) exact script stdout contracts from `contracts/build-prompt-contract.md`, (c) `chmod +x` instruction, (d) confirmation format "✓ <name> complete — N files created"
- [X] T014 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 8: Final Verification — embed the three shell check blocks from `contracts/build-prompt-contract.md` (frontmatter check, permissions check, wc -w check); add "Any ✗ line requires immediate fix before printing the Final Summary"
- [X] T015 [US1] Write `specs/002-skills-build-prompt/build-prompt.md` — Section 9: Final Summary Format — exact expected output template: "✓ skills-library complete\n  - N skills created\n  - All scripts executable\n  - All SKILL.md files under 150 tokens\n  - Ready for Claude Code + Goose testing"
- [X] T016 [US1] Validate `build-prompt.md`: (a) all 9 sections present, (b) spec block contains detectable placeholder, (c) all 7 skills have per-skill sub-sections, (d) all 3 final verification shell blocks are included, (e) word count of total prompt < 3000 words (to avoid context bloat when spec is pasted)

**Checkpoint**: build-prompt.md is complete. Single submission with spec → full skills-library.

---

## Phase 4: User Story 2 — SKILL.md Auto-Selection (Priority: P1)

**Goal**: Each SKILL.md generated by the build prompt contains trigger phrases specific enough
to auto-select correctly in Claude Code and Goose — no overlap between skills, no ambiguity.

**Independent Test**: Issue 7 natural-language requests (one per skill) in a fresh agent session
in a skills-library directory — each selects the correct skill 7/7 times.

### Implementation for User Story 2

- [X] T017 [US2] Add a "Trigger Phrase Specificity Rules" subsection to build-prompt.md Section 4 (Rules → SKILL.md Rules): (a) description MUST contain ≥3 trigger phrases, (b) each phrase MUST be 3+ words (not generic like "deploy app"), (c) trigger phrases MUST NOT overlap between skills (e.g., both kafka and postgres cannot use "deploy on Kubernetes" alone), (d) include the exact trigger phrases for each of the 7 skills as the reference implementation
- [X] T018 [P] [US2] Document the 7 canonical trigger phrase sets in build-prompt.md per-skill sections (T013): kafka-k8s-setup → "deploy Kafka", "install Kafka on Kubernetes", "set up Kafka", "set up message broker"; agents-md-gen → "create AGENTS.md", "generate AGENTS.md", "update agent onboarding"; postgres-k8s-setup → "deploy PostgreSQL", "set up database", "run migrations"; fastapi-dapr-agent → "scaffold FastAPI service", "create microservice with Dapr", "new agent service"; mcp-code-execution → "wrap MCP calls", "implement MCP code execution", "optimize MCP token usage"; nextjs-k8s-deploy → "deploy Next.js", "containerize frontend", "deploy frontend to Kubernetes"; docusaurus-deploy → "deploy documentation", "deploy Docusaurus", "publish docs site"
- [X] T019 [US2] Add a "Cross-Agent Compatibility" rule to build-prompt.md Section 4: "All SKILL.md files generated MUST use `.claude/skills/<name>/` path — this path is read natively by both Claude Code and Goose. Scripts MUST use POSIX bash or Python 3 only — no Claude-specific APIs inside scripts."
- [X] T020 [US2] Validate trigger phrase non-overlap: manually review the 7 canonical trigger phrase sets (T018) and confirm no phrase appears in more than one skill's set — document any overlaps found and resolve them

**Checkpoint**: All 7 SKILL.md trigger phrase sets are specific, non-overlapping, and documented.

---

## Phase 5: User Story 3 — Idempotency Rules (Priority: P2)

**Goal**: Every deployment script generated by the build prompt can be run twice in succession
without errors. The second run produces identical output to the first.

**Independent Test**: Run `kafka-k8s-setup/scripts/deploy.sh` twice — second run exits 0 with
identical `✓` message and no Helm conflict errors.

### Implementation for User Story 3

- [X] T021 [US3] Add an "Idempotency Patterns" subsection to build-prompt.md Section 4 (Rules → Script-Specific Rules): (a) Helm deploys MUST use `helm upgrade --install` (not `helm install`), (b) Kubernetes resources MUST use `kubectl apply` (not `kubectl create`), (c) SQL migrations MUST use `schema_migrations` tracking table with `ON CONFLICT DO NOTHING`, (d) namespace creation MUST use `kubectl create namespace --dry-run=client -o yaml | kubectl apply -f -`, (e) file generation (scaffold.py) MUST overwrite silently (not fail if file exists)
- [X] T022 [P] [US3] Add idempotency confirmation instructions to each per-skill section in build-prompt.md (T013): after writing deploy.sh for each applicable skill (kafka, postgres, nextjs, docusaurus), add instruction "Run the script twice in sequence — second run MUST produce identical stdout with exit code 0"
- [X] T023 [US3] Validate idempotency rules coverage: review all 7 skill sections in build-prompt.md and confirm each deploy.sh and scaffold.py has idempotency pattern specified — list any missing and add them

**Checkpoint**: All deployment scripts have explicit idempotency patterns. Re-run safety guaranteed.

---

## Phase 6: User Story 4 — Reusable Prompt Variant (Priority: P2)

**Goal**: `implement-prompt.md` is a focused execution variant with the 7-skill spec pre-filled —
ready to submit directly to an agent for hackathon builds without any pasting required.

**Independent Test**: Submit `implement-prompt.md` to a fresh `claude` session (no spec pasting
needed) → confirm `✓ skills-library complete — 7 skills created`.

### Implementation for User Story 4

- [X] T024 [US4] Create `specs/002-skills-build-prompt/implement-prompt.md` as the specific 7-skill variant: copy build-prompt.md structure, but replace the `<spec>` placeholder block with the actual 7-skill spec content from `specs/001-skills-library/spec.md` (inline the spec — no pasting required); update Task Description to be specific: "Build the skills-library repository with these exact 7 skills for Hackathon III"
- [X] T025 [US4] Add a "Spec Substitution Guide" appendix to `build-prompt.md` explaining how to create a custom variant: (a) copy build-prompt.md, (b) replace `<spec>` block with custom spec, (c) update Repository Structure section to match custom skill count, (d) update Execution Order to match custom skill list — include 2-skill example ("redis-k8s-setup" + "argocd-deploy") showing minimal spec format
- [X] T026 [US4] Validate implement-prompt.md: (a) spec block contains real spec content (not placeholder), (b) skill count in Task Description matches spec, (c) Execution Order lists exactly 7 skills, (d) no `[PASTE YOUR FULL SPEC DOCUMENT HERE]` literal text remains, (e) final verification section matches build-prompt.md exactly (same shell commands)

**Checkpoint**: implement-prompt.md is ready for direct submission. build-prompt.md is validated as reusable.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end validation of both prompt artifacts and documentation alignment.

- [X] T027 [P] Run quickstart.md Scenario 3 (Spec Substitution) using the minimal 2-skill spec defined in the quickstart — confirm build-prompt.md produces exactly 2 skills when the 2-skill spec is substituted: verify only `redis-k8s-setup/` and `argocd-deploy/` directories are created (excluding `common/`)
- [X] T028 [P] Audit build-prompt.md for context bloat: run `wc -w specs/002-skills-build-prompt/build-prompt.md` — if > 2000 words (before spec substitution), trim verbose sections while preserving all required rules; target: prompt alone < 2000 words, prompt + spec < 4000 words
- [X] T029 Verify cross-agent compatibility statement is present in both prompt artifacts (build-prompt.md and implement-prompt.md): search for "Claude Code AND Goose" or equivalent phrasing — add if missing
- [X] T030 [P] Update `docs/skill-development-guide.md` to add a new section "Using the Build Prompt" with: path to build-prompt.md, path to implement-prompt.md, instructions for spec substitution, and link to quickstart.md scenarios
- [X] T031 [P] Update `README.md` at repository root to add a "Build Prompt" row to the skills table or a dedicated "Build Prompt" section pointing to both prompt artifacts
- [X] T032 Run complete final verification from `contracts/build-prompt-contract.md` against all files created in this feature: frontmatter check on all SKILL.md files, permissions check, wc -w check — confirm all pass

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 (T001–T003 provide content for T004–T006) — BLOCKS all prompt writing
- **US1 build-prompt.md (Phase 3)**: Depends on Phase 2 — can start after foundational ✅
- **US2 auto-selection (Phase 4)**: Depends on Phase 3 (T013 must exist before T017–T018 augment it) — sequential within phases
- **US3 idempotency (Phase 5)**: Depends on Phase 3 (T013 per-skill sections must exist) — sequential
- **US4 implement-prompt.md (Phase 6)**: Depends on Phase 3 (build-prompt.md must be complete) — T024 copies build-prompt.md structure
- **Polish (Phase 7)**: Depends on Phase 3–6 completion

### Within Each Phase

- Phase 3: T007 first (sets document structure), then T008–T009 in parallel, then T010–T015 sequentially (each section depends on previous)
- Phase 4: T017 first (adds subsection to build-prompt.md), T018 in parallel (fills per-skill trigger phrases), then T019–T020
- Phase 5: T021 first (adds subsection), then T022–T023 sequentially
- Phase 6: T024 first (creates implement-prompt.md), then T025–T026 in parallel

### US1 and US2 are both P1 (co-MVP)

US1 alone (build-prompt.md without verified trigger phrases) does not deliver SC-003
(auto-selection validation). Both US1 and US2 MUST be complete for the MVP to work end-to-end.

---

## Parallel Example: Phase 3

```bash
# After T007 (document structure created):
Task T008: "Write spec reference XML block with placeholder detection"
Task T009: "Write repository structure directory tree"

# After T010–T015 (all sections written):
Task T016: "Validate build-prompt.md — all 9 sections present and correct"
```

---

## Parallel Example: Phase 7

```bash
# All Polish tasks are independent — run together:
Task T027: "Run quickstart Scenario 3 — 2-skill spec substitution"
Task T028: "Audit word count — build-prompt.md < 2000 words"
Task T030: "Update skill-development-guide.md with Build Prompt section"
Task T031: "Update README.md with build prompt reference"
```

---

## Implementation Strategy

### MVP First (US1 + US2 Only)

1. Complete Phase 1: Setup (read existing SKILL.md files)
2. Complete Phase 2: Foundational (three reusable blocks)
3. Complete Phase 3: build-prompt.md core (T007–T016)
4. Complete Phase 4: trigger phrase specificity (T017–T020)
5. **STOP and VALIDATE**: Submit build-prompt.md to fresh agent, confirm 7 skills + auto-selection

### Full Delivery (US1–US4)

After MVP:
1. Phase 5 (US3): Idempotency rules audit + verification
2. Phase 6 (US4): implement-prompt.md (direct-submit variant)
3. Phase 7: Polish — word count audit, cross-reference docs, final validation

### Single-Developer Execution Order

T001 → T002+T003 → T004+T005+T006 → T007 → T008+T009 → T010 → T011 → T012 → T013 → T014 → T015 → T016 → T017 → T018+T019 → T020 → T021 → T022 → T023 → T024 → T025+T026 → T027+T028+T029+T030+T031 → T032

---

## Notes

- No tests generated — validation is via direct agent submission (quickstart.md scenarios)
- [P] tasks = different sections/files, independent, can run simultaneously
- US1 and US2 are both P1 — neither is an MVP without the other (auto-selection requires correct trigger phrases)
- The primary artifact (`build-prompt.md`) is a markdown document, not code — "implementation" means writing and validating document content
- Token counting: `wc -w` approximates tokens; build-prompt.md itself must stay < 2000 words before spec injection to leave room for spec content and agent context
- Commit after Phase 3 checkpoint: `"feat: add skills-library build prompt — autonomous 7-skill build"`
- Commit after Phase 6: `"feat: add implement-prompt.md — direct-submit hackathon variant"`
