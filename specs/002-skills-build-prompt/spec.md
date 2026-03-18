# Feature Specification: Skills-Library Autonomous Build Prompt

**Feature Branch**: `002-skills-build-prompt`
**Created**: 2026-03-08
**Status**: Draft
**Input**: User description: "Autonomous build prompt for skills-library — a reusable AI engineer prompt that builds all 7 Claude Code skills from spec reference, following SKILL.md pattern with token budget, idempotent scripts, and cross-agent compatibility"

## User Scenarios & Testing *(mandatory)*

### User Story 1 — AI Engineer Builds All 7 Skills Autonomously (Priority: P1)

An AI engineer (Claude Code or Goose) receives the build prompt with the full spec document pasted in and autonomously creates the complete skills-library repository — all 7 skills, all scripts, all REFERENCE.md files, and docs — without asking any questions or requiring manual intervention.

**Why this priority**: This is the core deliverable. The entire purpose of the prompt is single-input autonomous execution. Without this, nothing else works.

**Independent Test**: Drop the prompt into a fresh Claude Code or Goose session with the spec document substituted. Confirm all 7 skills are created with correct files within one session and no follow-up prompts are needed.

**Acceptance Scenarios**:

1. **Given** a fresh agent session with no prior context, **When** the build prompt is submitted with the full spec pasted, **Then** all 7 skill directories exist with SKILL.md, scripts/, and REFERENCE.md before the session ends
2. **Given** the completed repository, **When** all SKILL.md files are checked for word count, **Then** every file is at or under 150 words
3. **Given** the completed repository, **When** all script files are checked for permissions, **Then** every .sh and .py file under scripts/ is executable

---

### User Story 2 — SKILL.md Files Auto-Select Correctly in Agents (Priority: P1)

Each generated SKILL.md contains trigger phrases precise enough that both Claude Code and Goose select the correct skill automatically when a user issues a relevant natural-language request — without being told the skill name.

**Why this priority**: Agent auto-selection is the primary value of the SKILL.md pattern. Skills that require explicit invocation defeat the purpose.

**Independent Test**: Issue "deploy Kafka on Kubernetes" to a fresh agent session in the skills-library root — the kafka-k8s-setup skill executes without the user specifying its name.

**Acceptance Scenarios**:

1. **Given** skills-library is the working directory, **When** "deploy Kafka on Kubernetes" is requested, **Then** the kafka-k8s-setup skill executes (not another skill, not a raw response)
2. **Given** skills-library is the working directory, **When** "create AGENTS.md for this repo" is requested, **Then** the agents-md-gen skill executes
3. **Given** skills-library is the working directory, **When** "scaffold the triage-service with Dapr" is requested, **Then** fastapi-dapr-agent executes with triage-service substituted throughout all generated files

---

### User Story 3 — Scripts Are Idempotent and Safe to Re-run (Priority: P2)

Every deployment and setup script can be run multiple times without error, without duplicate resources, and without requiring cleanup between runs. The second invocation produces the same success message as the first.

**Why this priority**: Agents frequently re-run scripts during debugging. A non-idempotent script causes spurious failures that break autonomous workflows.

**Independent Test**: Run kafka deploy.sh twice in succession — second run exits 0 with identical success message, no conflict errors.

**Acceptance Scenarios**:

1. **Given** Kafka is already deployed, **When** deploy.sh is run again, **Then** exit code 0 and identical "✓ Kafka deployed" message (no "already exists" error)
2. **Given** PostgreSQL migrations have been applied, **When** migrate.py is run again, **Then** "✓ Migrations complete — 0 applied, 7 skipped"
3. **Given** a service has already been scaffolded, **When** scaffold.py is run again with the same name, **Then** files are overwritten cleanly with exit code 0

---

### User Story 4 — Build Prompt Is Reusable with Any Skills Spec (Priority: P2)

The build prompt structure is generic enough to be reused for a different set of skills by substituting a different spec document in the `<spec>` block — the agent produces a different skill set without requiring any changes to the prompt structure itself.

**Why this priority**: Reusability is a key evaluation criterion. The prompt is the product, not just a one-time script.

**Independent Test**: Replace the spec with a 2-skill spec (e.g., "redis-k8s-setup" and "argocd-deploy") — the agent produces exactly those 2 skills with correct structure.

**Acceptance Scenarios**:

1. **Given** the build prompt with a 2-skill spec substituted, **When** submitted to an agent, **Then** exactly 2 skill directories are created (not 7)
2. **Given** the build prompt with an empty or placeholder spec block, **When** submitted to an agent, **Then** the agent outputs a clear error about missing spec and does not hallucinate skills

---

### Edge Cases

- What if a skill name in the spec contains spaces (e.g., "Kafka Setup")? → Agent normalizes to kebab-case for directory and file names
- What if Minikube is not running when a deployment script executes? → Script outputs "✗ kubectl: connection refused — run minikube start" and exits 1
- What if a script is called without required arguments? → Exits 1 with usage instructions
- What if SKILL.md word count exceeds 150 after generation? → Build prompt specifies explicit count check after each skill; violations must be trimmed before moving to the next skill
- What if Docker daemon is not running during a build step? → Script outputs "✗ Docker daemon not accessible — ensure Docker Desktop is running" and exits 1
- What if the spec placeholder `[PASTE YOUR FULL SPEC DOCUMENT HERE]` is not replaced? → Agent detects the literal placeholder text and halts with a message asking the user to provide the actual spec

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The build prompt MUST produce all files for all skills in the spec from a single submission with zero follow-up messages
- **FR-002**: Each generated SKILL.md MUST contain `name`, `description` (with trigger phrases), and `allowed-tools` in valid YAML frontmatter
- **FR-003**: Each SKILL.md body MUST be at or under 150 words (measured by `wc -w`)
- **FR-004**: All scripts (.sh and .py) MUST be made executable after creation
- **FR-005**: All deployment scripts MUST be idempotent — re-running produces identical success output with exit code 0
- **FR-006**: Every script MUST redirect verbose output to a log file and return at most 5 lines to stdout
- **FR-007**: Every script MUST detect missing prerequisites (unreachable cluster, Docker down, missing args) and exit with a clear, actionable error message
- **FR-008**: The build prompt MUST include a final verification step checking YAML frontmatter validity, executable permissions, and word count for all skills
- **FR-009**: The build prompt MUST accept any spec document in the `<spec>` block — the 7-skill skills-library spec is the default reference, but the prompt structure must work with any well-formed spec
- **FR-010**: The build prompt MUST specify a fixed build order to prevent forward dependency violations
- **FR-011**: The agents-md-gen/generate.py script MUST produce an AGENTS.md with 5 required sections and preserve custom content blocks on re-run
- **FR-012**: The fastapi-dapr-agent/scaffold.py script MUST accept a `--name` argument and substitute the service name throughout all generated files

### Key Entities

- **Build Prompt**: The self-contained natural-language prompt document that, when given to any AAIF-compatible AI agent, produces a complete skills-library repository
- **Spec Document**: The feature specification pasted into the `<spec>` block; defines which skills to build; substitutable without changing the prompt structure
- **Skill**: A directory under `.claude/skills/<name>/` containing SKILL.md, REFERENCE.md, and scripts/ — the atomic unit of agent capability
- **SKILL.md**: The minimal-token instruction file (≤150 words) that triggers skill execution; loaded into agent context only when the skill is invoked
- **Script**: An executable file under scripts/ that performs the actual work; executed but never loaded into agent context
- **REFERENCE.md**: Detailed documentation loaded on-demand; kept out of context unless explicitly needed

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All skills defined in the spec are fully created from a single prompt submission — zero follow-up messages required
- **SC-002**: All SKILL.md files are at or under 150 words when measured by `wc -w` — 100% compliance
- **SC-003**: Each skill auto-triggers correctly on first natural-language request in both Claude Code and Goose — 100% of skills trigger without explicit skill name
- **SC-004**: All deployment scripts pass idempotency validation (run twice, zero errors on second run) — 100% of scripts pass
- **SC-005**: Every script returns at most 5 lines to stdout — verified by running each script and counting output lines
- **SC-006**: The build prompt works unmodified on both Claude Code and Goose
- **SC-007**: A developer can substitute a different spec and the prompt produces the correct skills — prompt structure requires zero edits between uses

## Assumptions

- The spec document pasted into `<spec>` follows a consistent structure (skill name, purpose, script descriptions) — the prompt relies on this for skill extraction
- The AI engineer agent has filesystem write access to the working directory
- `wc -w` is used as an approximate token count (1 word ≈ 1.3 tokens); actual tokenizer counts may vary slightly but this is sufficient for a 150-word budget
- Skills that already exist on disk are handled gracefully (build prompt's idempotency requirement applies)
- The `[PASTE YOUR FULL SPEC DOCUMENT HERE]` placeholder detection relies on natural language understanding of the agent
