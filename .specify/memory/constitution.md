<!--
SYNC IMPACT REPORT
==================
Version change: (new) → 1.0.0
Modified principles: N/A (initial constitution)
Added sections:
  - Core Principles (8 principles)
  - Technical Stack Standards
  - Development Workflow
  - Evaluation & Scoring Alignment
  - Governance
Templates requiring updates:
  ✅ .specify/templates/plan-template.md — Constitution Check gates align with principles below
  ✅ .specify/templates/spec-template.md — Scope/requirements sections align with hackathon deliverables
  ✅ .specify/templates/tasks-template.md — Task phases align with agentic workflow phases
Deferred TODOs:
  - RATIFICATION_DATE confirmed as 2026-03-08 (today, initial adoption)
  - Cloud deployment target (Azure / Google / Oracle) not yet chosen; marked TODO in stack section
-->

# Hackathon III Constitution

*Reusable Intelligence and Cloud-Native Mastery — Building Agentic Infrastructure with Skills,
MCP Code Execution, Claude Code, and Goose*

---

## Core Principles

### I. Skills-First Development (NON-NEGOTIABLE)

**The Skill is the Product.** Every capability delivered in this project MUST be expressed as a
reusable Skill (`SKILL.md` + `scripts/`) before any application code is written or deployed.

- All work MUST follow the structure: `SKILL.md` (instructions, ~100 tokens) + `scripts/`
  (execution logic, 0 tokens in context) + optional `REFERENCE.md` (deep docs, loaded on-demand).
- Application code MUST NOT be written manually. Agents (Claude Code, Goose) MUST generate all
  application code by consuming Skills.
- Every component of the LearnFlow platform MUST have a corresponding Skill in `skills-library/`.
- Commit messages MUST reflect agentic authorship:
  `"Claude: implemented X using <skill-name> skill"` or `"Goose: deployed Y using <skill-name> skill"`.
- Skills MUST be independently testable: a single prompt to an agent MUST trigger the skill,
  execute its scripts, and return a verifiable result with zero manual intervention.

**Rationale**: This enforces the paradigm shift from "writing code" to "teaching machines."
Reusable Skills compound in value across applications; manually written code does not.

---

### II. Token Efficiency via MCP Code Execution (NON-NEGOTIABLE)

**MCP servers MUST be wrapped in scripts, never loaded directly into agent context.**

- SKILL.md files MUST stay under ~200 tokens of instruction content.
- All heavy data retrieval, filtering, and transformation MUST occur inside `scripts/` files
  (Python, bash, etc.) that execute outside the context window.
- MCP server tool definitions MUST NOT be loaded at agent startup for operational tasks;
  they MUST be invoked programmatically from within scripts.
- Each script MUST return only the minimal, actionable result to the agent context
  (e.g., `"✓ All 3 pods running"` — not the full pod JSON).
- Token budget target: **≤ 110 tokens per skill invocation** (SKILL.md ~100 + final output ~10).
  Direct MCP equivalents consuming 50,000+ tokens are a constitution violation.
- Scripts MUST filter and aggregate before returning; only the final distilled result
  enters the agent context.

**Rationale**: Context window is the primary constraint in agentic workflows. 80–98% token
reduction via code execution is required to achieve single-prompt-to-deployment autonomy at scale.

---

### III. Agentic Autonomy — Single Prompt to Deployment

**Gold standard: one prompt → agent loads skill → script executes → task complete.**

- Every Skill MUST be designed so an agent with no prior context can invoke it correctly
  from a single, plain-language prompt.
- Skills MUST include explicit `## When to Use` trigger conditions so agents self-select the
  correct skill without human guidance.
- Skills MUST include a `## Validation` checklist that agents execute autonomously to confirm
  success before reporting completion.
- Manual intervention steps MUST NOT appear inside a Skill's `## Instructions` section.
  If a step requires human decision, it belongs in `REFERENCE.md` as an optional escalation path.
- Skills MUST be idempotent: running the same skill twice MUST NOT corrupt state
  (use `--dry-run=client` patterns, `helm upgrade --install`, etc.).

**Rationale**: Autonomy is directly measured in the hackathon scoring rubric (15% weight).
Every manual step reduces the score and undermines the "teacher, not coder" paradigm.

---

### IV. Cross-Agent Portability (AAIF Standard)

**Every Skill MUST work identically on Claude Code AND Goose without modification.**

- Skills MUST be stored under `.claude/skills/<skill-name>/SKILL.md` — this path is read
  natively by both Claude Code and Goose.
- SKILL.md YAML frontmatter MUST conform to the AAIF/Claude Skills standard
  (`name`, `description` fields required; `allowed-tools` only for Claude-specific tooling).
- Scripts MUST use standard POSIX shell (`bash`) or Python 3 — no agent-specific APIs
  inside scripts.
- Skills MUST be validated against both agents before submission. Goose compatibility
  MUST be confirmed with `goose run` on each skill.
- Skills MUST NOT contain hardcoded references to Claude-only constructs in their
  execution paths.

**Rationale**: Portability is a scored criterion (5% weight) and a core AAIF principle.
Single-source skills are worth more than duplicated agent-specific implementations.

---

### V. Cloud-Native Architecture

**All services MUST follow cloud-native, stateless microservice principles.**

- Services MUST be containerized (Docker) and deployable on Kubernetes via Helm charts.
- Services MUST be stateless; all state MUST be externalized to PostgreSQL (Neon) or
  Dapr state store.
- Inter-service communication MUST use Kafka pub/sub topics (via Dapr bindings) for
  asynchronous events. Direct synchronous HTTP calls between services are permitted only
  for Dapr service invocation.
- Kafka topic naming convention: `<domain>.<event-type>` (e.g., `learning.progress-updated`,
  `code.execution-completed`, `exercise.assigned`, `struggle.detected`).
- All services MUST expose a `/health` endpoint returning HTTP 200 when ready.
- Kubernetes manifests MUST be generated by Skills; no hand-crafted YAML submitted
  without a corresponding Skill that produced it.
- Resource requests and limits MUST be defined on all Kubernetes pods.

**Rationale**: Architecture quality carries 20% of the evaluation weight. Correct Dapr pub/sub
patterns, Kafka event-driven design, and stateless principles are explicitly assessed by judges.

---

### VI. Spec-Driven Development (Spec-Kit Plus)

**All features MUST be specified before implementation begins.**

- Every LearnFlow component MUST have a corresponding spec in `specs/<feature>/spec.md`
  before any Skill is written for it.
- Implementation plans MUST live in `specs/<feature>/plan.md` and reference the spec.
- Task lists in `specs/<feature>/tasks.md` MUST be generated from the plan, not invented
  ad-hoc during implementation.
- Agents MUST receive specs as context when generating application code via Skills.
- The `AGENTS.md` file at repository root MUST be generated using the `agents-md-gen` skill
  and kept current as the primary source of truth for agent onboarding.
- High-level specs MUST translate cleanly into agentic instructions — verbose implementation
  detail inside specs is a violation (that detail belongs in Skills).

**Rationale**: Spec-Kit Plus usage carries 15% evaluation weight. Specs provide the stable
contract between human intent and agentic execution.

---

### VII. Security and Sandbox Integrity

**Code execution environments MUST enforce strict isolation.**

- The LearnFlow code execution sandbox MUST enforce: 5-second timeout, 50MB memory cap,
  no filesystem access (except `/tmp`), no network access, standard library imports only (MVP).
- Secrets and API keys MUST be stored in `.env` files (gitignored) and injected via
  Kubernetes Secrets or environment variables — never hardcoded in Skills, scripts,
  or application code.
- Container images MUST run as non-root users.
- All authentication MUST flow through Better Auth + Kong API Gateway JWT validation.
- No `--no-verify` git flags; no bypassing of pre-commit hooks without explicit user consent.

**Rationale**: Security violations are disqualifying regardless of feature completeness.
Student code execution is an especially high-risk surface requiring strict sandboxing.

---

### VIII. Observability and GitOps Delivery

**Every deployment MUST be traceable; every operational event MUST be observable.**

- All services MUST emit structured logs (JSON) to stdout; no log files inside containers.
- Prometheus metrics MUST be exposed on `/metrics` for each backend service.
- Argo CD MUST manage all Kubernetes deployments via GitOps (no `kubectl apply` in CI).
- GitHub Actions MUST handle CI (build, test, push image) and trigger Argo CD sync.
- Docusaurus documentation site MUST be deployed via the `docusaurus-deploy` Skill as
  the authoritative operational runbook.
- Commit history in `learnflow-app` MUST clearly reflect which Skill and agent built
  each component (see Principle I commit message convention).

**Rationale**: Operational readiness and documentation together carry 10% + 10% = 20%
of the evaluation weight. Observability is a prerequisite for autonomous agent-driven debugging.

---

## Technical Stack Standards

| Layer | Technology | Constraint |
|---|---|---|
| AI Agents | Claude Code + Goose | MUST use both; Claude Code Router permitted as supplement |
| Frontend | Next.js + Monaco Editor | MUST deploy on K8s via `nextjs-k8s-deploy` skill |
| Backend | FastAPI + OpenAI Agents SDK | MUST use Dapr sidecar; stateless per Principle V |
| Auth | Better Auth | JWT tokens validated by Kong Gateway |
| Service Mesh | Dapr (pub/sub + state + invocation) | MUST use pub/sub for all async events |
| Messaging | Apache Kafka on Kubernetes (Bitnami Helm) | Topics per Principle V naming convention |
| Database | Neon PostgreSQL | Migrations MUST run via `postgres-k8s-setup` skill |
| API Gateway | Kong on Kubernetes | MUST handle JWT auth and routing |
| AI Context | MCP Servers | MUST be wrapped via `mcp-code-execution` skill pattern |
| Orchestration | Minikube (local) / Cloud K8s (production) | All via Helm charts |
| CI/CD | GitHub Actions + Argo CD | GitOps pattern per Principle VIII |
| Documentation | Docusaurus | MUST be deployed via `docusaurus-deploy` skill |
| Monitoring | Prometheus + Grafana | MUST expose `/metrics` per Principle VIII |

**Cloud Deployment Target**: TODO(CLOUD_TARGET): Choose Azure, Google Cloud, or Oracle Cloud
before Phase 9 begins. Document choice as an ADR.

**Windows Development**: All development on Windows MUST be done inside WSL (Windows
Subsystem for Linux). No native Windows paths or tools in scripts.

---

## Development Workflow

### Phase Gate Requirements

Before any implementation phase begins, the following gates MUST pass:

1. **Spec Gate**: `specs/<feature>/spec.md` exists and has been reviewed.
2. **Plan Gate**: `specs/<feature>/plan.md` exists with architecture decisions documented.
3. **Skills Gate**: All required Skills for the phase exist in `skills-library/` with
   `SKILL.md` + `scripts/` and have been validated on both Claude Code and Goose.
4. **Constitution Check**: Implementation approach MUST not violate any principle above.
   Violations require justification in the plan's Complexity Tracking table.

### Skill Development Lifecycle

```text
1. Identify component need → write spec
2. Draft SKILL.md (≤200 token instructions, trigger conditions, validation checklist)
3. Write scripts/ (execution logic, minimal output)
4. Write REFERENCE.md (deep docs, optional loads)
5. Test: single prompt → agent runs skill → script executes → verifiable result
6. Validate on Claude Code AND Goose
7. Commit to skills-library with descriptive message
8. Use skill in learnflow-app build (agent generates application code)
9. Commit in learnflow-app with "Claude: ..." or "Goose: ..." message
```

### Required Skills (Minimum Viable Skills Library)

| Skill | Path | Status Gate |
|---|---|---|
| `agents-md-gen` | `.claude/skills/agents-md-gen/` | Phase 2 |
| `kafka-k8s-setup` | `.claude/skills/kafka-k8s-setup/` | Phase 3 |
| `postgres-k8s-setup` | `.claude/skills/postgres-k8s-setup/` | Phase 3 |
| `fastapi-dapr-agent` | `.claude/skills/fastapi-dapr-agent/` | Phase 4 |
| `mcp-code-execution` | `.claude/skills/mcp-code-execution/` | Phase 5 |
| `nextjs-k8s-deploy` | `.claude/skills/nextjs-k8s-deploy/` | Phase 4–5 |
| `docusaurus-deploy` | `.claude/skills/docusaurus-deploy/` | Phase 6 |

### Repository Structure

```text
skills-library/
├── README.md
├── .claude/skills/           # AAIF-compatible; works on Claude Code, Goose, Codex
│   ├── <skill-name>/
│   │   ├── SKILL.md          # ≤200 token instructions
│   │   ├── REFERENCE.md      # Deep docs (optional, on-demand load)
│   │   └── scripts/          # Execution logic (bash, Python)
└── docs/
    └── skill-development-guide.md

learnflow-app/
├── AGENTS.md                 # Generated by agents-md-gen skill
├── specs/                    # Spec-Kit Plus artifacts
├── .claude/skills/ → (symlink or copy from skills-library)
├── services/                 # FastAPI microservices
├── frontend/                 # Next.js application
├── k8s/                      # Helm charts and manifests (agent-generated)
└── docs/                     # Docusaurus site
```

---

## Evaluation & Scoring Alignment

The following scoring criteria from the hackathon rubric are binding constraints on all work:

| Criterion | Weight | Constitution Mapping |
|---|---|---|
| Skills Autonomy | 15% | Principles I, III |
| Token Efficiency | 10% | Principle II |
| Cross-Agent Compatibility | 5% | Principle IV |
| Architecture | 20% | Principle V |
| MCP Integration | 10% | Principle II, V |
| Documentation | 10% | Principle VIII |
| Spec-Kit Plus Usage | 15% | Principle VI |
| LearnFlow Completion | 15% | All principles |

A submission achieving less than gold standard on **Skills Autonomy** (Principles I + III) or
**Architecture** (Principle V) cannot win. These are the highest-weighted criteria and MUST
be prioritized above feature completeness.

---

## Governance

- This constitution supersedes all other development practices, personal preferences, and
  default agent behaviors for this project.
- Amendments require: (a) identifying the violated or missing principle, (b) proposing the
  change with rationale, (c) updating this file with a version bump, (d) propagating changes
  to all dependent templates.
- Version bumping policy:
  - **MAJOR**: Removal or redefinition of a non-negotiable principle.
  - **MINOR**: New principle added or material guidance expanded.
  - **PATCH**: Clarifications, wording fixes, non-semantic refinements.
- All PRs to `learnflow-app` and `skills-library` MUST include a Constitution Check
  confirming no principle is violated. PRs that violate constitution MUST NOT be merged
  without an amendment.
- Complexity MUST be justified: any deviation from the "simplest viable approach" requires
  a documented reason in the plan's Complexity Tracking table.
- ADR suggestions are made for architecturally significant decisions (cloud target,
  database schema strategy, Dapr component choices). Consent required before ADR creation.
- Reference `AGENTS.md` (generated via `agents-md-gen` skill) as the runtime onboarding
  guide for agents working in `learnflow-app`.

**Version**: 1.0.0 | **Ratified**: 2026-03-08 | **Last Amended**: 2026-03-08
