---
name: mcp-code-execution
description: >
  Generate a Python MCP client script that wraps MCP server calls for token efficiency.
  Filters results in-script; returns ≤5-line summary to agent (80-98% token reduction).
  Use when: "wrap MCP calls", "MCP code execution pattern", "optimize MCP token usage",
  "create MCP client script", "reduce MCP context bloat"
allowed-tools: Bash, Write
---

# MCP Code Execution Pattern

## When to Use
- Wrapping any MCP server tool call in a script
- User says "wrap MCP calls", "MCP code execution", "create MCP client"

## Instructions
1. Generate: `python .claude/skills/mcp-code-execution/scripts/mcp_client.py --server <name> --op <operation> --output <path>`
2. Verify: `python .claude/skills/mcp-code-execution/scripts/verify.py --script <path>`
3. Confirm "✓ MCP client script generated and verified"

## Validation Checklist
- [ ] Generated script exists and calls MCP server programmatically
- [ ] Output filtered to ≤5 lines
- [ ] verify.py confirms compliance

See [REFERENCE.md](./REFERENCE.md) for token math and integration patterns.
