#!/usr/bin/env python3
"""Verify a generated MCP client script meets the token-efficiency contract."""
import argparse
import ast
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--script", required=True, help="Path to generated MCP client script")
args = parser.parse_args()

script_path = Path(args.script)

if not script_path.exists():
    print(f"✗ Script not found: {script_path}")
    sys.exit(1)

content = script_path.read_text()

# Check 1: pattern compliance marker
if "# ---- Filter/aggregate here" not in content:
    print("✗ Pattern non-compliant: missing '# ---- Filter/aggregate here' marker")
    sys.exit(1)

# Check 2: no raw result printing (should filter before print)
lines_after_marker = content.split("# ---- Filter/aggregate here")[1] if "# ---- Filter/aggregate here" in content else ""
if "result.content" in lines_after_marker and "items" not in lines_after_marker:
    print("✗ Pattern non-compliant: raw result printed without filtering")
    sys.exit(1)

# Check 3: count print() statements after filter — proxy for output line count
print_count = lines_after_marker.count("print(")
if print_count > 5:
    print(f"✗ Output too verbose: ~{print_count} print statements — reduce to ≤5")
    sys.exit(1)

# Check 4: uses mcp library
if "from mcp import" not in content and "import mcp" not in content:
    print("✗ Script does not import the mcp library — use: from mcp import ClientSession")
    sys.exit(1)

print(f"✓ MCP client verified — ~{print_count} lines output (token-efficient)")
