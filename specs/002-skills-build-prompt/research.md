# Research: Skills-Library Build Prompt

**Feature**: 002-skills-build-prompt
**Branch**: `002-skills-build-prompt`
**Date**: 2026-03-08

---

## Decision 1: Prompt Structure — System Prompt vs. User Turn Prompt

**Decision**: User-turn prompt (single message, self-contained)

**Rationale**: The build prompt must work across Claude Code (CLI), Goose (CLI), and any future AAIF-compatible agent. System prompt injection is agent-specific and not portable. A single self-contained user turn prompt is universally compatible — it can be pasted into any agent, sent via API, or invoked from a file. No agent configuration required.

**Alternatives considered**:
- System prompt injection: Rejected — Claude Code-specific, requires claude.json config
- Multi-turn dialogue: Rejected — defeats the "single prompt" autonomy requirement
- Spec-Kit Plus `/sp.implement` command: Valid for sessions that already have `tasks.md`; but the build prompt must work in a fresh repo with no Spec-Kit Plus infrastructure

---

## Decision 2: Spec Injection Pattern — Placeholder Block vs. Structured Sections

**Decision**: `<spec>[PASTE YOUR FULL SPEC DOCUMENT HERE]</spec>` XML-tag placeholder block

**Rationale**: XML tags are reliably parsed by Claude (documented in Anthropic prompting guides) and are recognized by Goose's instruction parser. The placeholder text `[PASTE YOUR FULL SPEC DOCUMENT HERE]` is visually obvious and machine-detectable. The tag wrapping isolates the spec document from the prompt rules, preventing cross-contamination of spec content into the instruction parsing.

**Alternatives considered**:
- JSON block: Rejected — spec documents are markdown, not JSON; conversion adds friction
- Separate file reference: Rejected — requires filesystem access conventions that vary by agent and session
- Inline heading (`## Spec:`): Rejected — ambiguous delimiter; model may confuse spec headings with prompt instruction headings

---

## Decision 3: Token Budget Enforcement — Inline Check vs. External Validation

**Decision**: Inline check after each skill using `wc -w` with explicit fail condition

**Rationale**: The build prompt must be self-validating. Embedding `wc -w .claude/skills/<name>/SKILL.md` with an explicit instruction to fix before continuing ensures the agent self-corrects within the same session. An external validation script (like the existing `verify.py`) is the right pattern for running the skills themselves but is overkill for a one-time SKILL.md word count check.

**Alternatives considered**:
- Post-build validation only: Rejected — fixing multiple violations at the end is harder than catching them per-skill during build
- Python token counter: Rejected — adds a dependency; `wc -w` is universally available and sufficient as an approximation
- Trust the agent: Rejected — token budget violations were observed in the prior implementation session (fastapi-dapr-agent 154, mcp-code-execution 168); inline enforcement is required

---

## Decision 4: Skill Build Order — Spec Order vs. Dependency Order vs. Fixed Canonical Order

**Decision**: Fixed canonical order: agents-md-gen → kafka-k8s-setup → postgres-k8s-setup → fastapi-dapr-agent → mcp-code-execution → nextjs-k8s-deploy → docusaurus-deploy → docs

**Rationale**: The common/ utilities (checks.sh, python_checks.py) are shared by all deployment skills. Building agents-md-gen first (no shared deps) allows AGENTS.md to be generated and committed after all skills are complete. Kafka before postgres because Kafka is the P1 MVP skill. Infrastructure skills (kafka, postgres) before service skills (fastapi-dapr) because services depend on infrastructure. MCP after fastapi because it's a pattern skill, not an infrastructure dependency. Deployment skills (nextjs, docusaurus) last because they depend on having something to deploy.

**Alternatives considered**:
- Pure spec order: Same as canonical order for the default 7-skill spec; acceptable but less explicit
- Parallel build with task manager: Rejected — adds agent orchestration complexity; sequential is simpler and sufficient for 7 skills

---

## Decision 5: Common Utilities — Inline Per Skill vs. Shared common/ Directory

**Decision**: Shared `common/` directory (`checks.sh` + `python_checks.py`) created in Phase 2 (Foundational), referenced by all scripts

**Rationale**: 5 of 7 skills share the same prerequisite checks (kubectl, helm, docker, minikube). Without a shared utility, the same 30-line check block would appear in 5 scripts, creating maintenance burden and inflating each script's complexity. The `common/` directory is not a SKILL.md-pattern directory — it's a library that scripts `source` or `import`. This is consistent with DRY principles and the existing implementation from 001-skills-library.

**Alternatives considered**:
- Inline checks per script: Rejected — creates 5x duplication; any fix must be applied 5 times
- No prerequisite checks: Rejected — FR-007 requires actionable error messages for missing prerequisites

---

## Decision 6: Reusability Architecture — 7-skill Specific vs. N-skill Generic

**Decision**: Spec-parameterized prompt; the 7-skill spec is the reference default; the `<spec>` block is the only thing that changes for a different skill set

**Rationale**: The Rules section (SKILL.md format, token budget, idempotency, edge cases) is universal to all Claude Code skills. The Repository Structure section is a template that the agent fills from the spec. The Execution Order section derives from the spec's skill list. Only the `<spec>` content changes between different uses. This architecture allows hackathon participants to reuse the build prompt for custom skills by substituting their own spec.

**Alternatives considered**:
- Two separate prompts (one per use case): Rejected — duplication defeats the reuse goal
- Dynamic prompt generator (script that generates the prompt from spec): Rejected — over-engineering; the substitution is simple enough to do manually

---

## Decision 7: Post-Build Validation — Agent Self-Check vs. External Script

**Decision**: Agent self-check using inline shell commands (`wc -w`, `ls -la`, `head -5`) within the build prompt's Final Verification section

**Rationale**: The build prompt must close the loop autonomously. An external verification script would need to be created as part of the build (chicken-and-egg), or pre-existing in the repo (requires setup before the prompt). Agent self-check using standard CLI commands is the cleanest approach — no extra dependencies, runs in the same session, reports directly.

**Alternatives considered**:
- Pre-existing verify.sh script in the repo: Rejected — requires repo setup before running the build prompt, which defeats the "fresh session" use case
- Post-build manual review: Rejected — violates autonomy principle

---

## Resolved: No NEEDS CLARIFICATION items

All technical decisions are resolved based on:
1. Prior implementation learnings (001-skills-library session — token violations caught)
2. Constitution principles (token budget, autonomy, portability)
3. AAIF documentation (`.claude/skills/` path, YAML frontmatter schema)
4. Prompt engineering best practices (XML tags for spec injection, inline validation)
