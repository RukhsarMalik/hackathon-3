# Reference: mcp-code-execution

## Token Math: Why This Pattern Matters

| Approach | Tokens Before Conversation | Notes |
|---|---|---|
| Direct MCP (1 server, 5 tools) | ~10,000 tokens | Loaded at startup |
| Direct MCP (5 servers, 25 tools) | ~50,000 tokens | 25% context consumed |
| Direct MCP call result | ~25,000 tokens | Large datasets enter context |
| **Skills + scripts** | **~110 tokens** | SKILL.md + final output only |
| **Result: 80-98% reduction** | | |

## Pattern Walkthrough

**Before (inefficient):**
```python
# Direct MCP call — ENTIRE result enters agent context
TOOL CALL: gdrive.getSheet(sheetId: 'abc123')
→ returns 10,000 rows into context  # BAD
```

**After (efficient):**
```python
# mcp_client.py — filtering happens INSIDE the script
all_rows = await gdrive.get_sheet(sheet_id='abc123')
pending = [r for r in all_rows if r['status'] == 'pending']
print(f"✓ {len(pending)} pending rows")  # Only this enters context
```

## MCP SDK Reference

```python
# Stdio-based MCP server
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

params = StdioServerParameters(command="mcp-server", args=[])
async with stdio_client(params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        result = await session.call_tool("tool-name", {"param": "value"})

# HTTP-based MCP server
from mcp.client.streamable_http import streamable_http_client
async with streamable_http_client("http://localhost:8080") as (read, write):
    ...
```

## Aggregation Patterns

```python
# Pattern 1: Count summary
items = result.content
print(f"✓ Found {len(items)} items")

# Pattern 2: Top-N
for item in items[:3]:
    print(f"  - {item.text[:80]}")

# Pattern 3: Filter then summarize
errors = [i for i in items if 'error' in i.text.lower()]
print(f"✓ {len(errors)}/{len(items)} items have errors")
```

## Supported MCP Servers (built-in config)

| Server | Command | Type |
|---|---|---|
| `kubernetes` | `mcp-kubernetes` | stdio |
| `gdrive` | `mcp-gdrive` | stdio |
| `github` | `mcp-github` | stdio |
| `filesystem` | `mcp-filesystem` | stdio |

For other servers, pass the server command directly via `--server <command>`.
