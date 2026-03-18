# Contract: agents-md-gen

## scripts/generate.py

**Purpose**: Inspect repository structure and write `AGENTS.md` at repository root.

**Inputs**:
- Positional `[path]` (optional, default: current working directory)

**Environment Variables**: None required

**Side Effects**:
- Writes `AGENTS.md` at `<path>/AGENTS.md`
- Preserves content between `<!-- CUSTOM START -->` and `<!-- CUSTOM END -->` markers on re-run

**Stdout (success)**: `✓ AGENTS.md generated — 5 sections`
**Stdout (failure)**: `✗ Error: <reason>`
**Exit Code**: `0` success, `1` failure
**Log File**: None (output is minimal by design)

**Sections written to AGENTS.md**:
1. Repository Purpose (from README.md first paragraph)
2. Directory Structure (2-level tree of top-level directories)
3. Key Conventions (detected from .editorconfig, package.json, pyproject.toml if present)
4. Skills Available (list from .claude/skills/ directory)
5. Getting Started (generic agent onboarding instructions)
