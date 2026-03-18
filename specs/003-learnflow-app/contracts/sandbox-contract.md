# Sandbox Contract: Code Execution

**Feature**: 003-learnflow-app
**Date**: 2026-03-10

---

## Overview

The code execution sandbox runs student-submitted Python code in a restricted subprocess. It enforces the safety constraints defined in the spec.

## Enforcement Contract

| Constraint | Value | Enforcement Mechanism |
|------------|-------|----------------------|
| Execution timeout | 5 seconds | `subprocess.run(timeout=5)` |
| Memory limit | 50MB | `resource.setrlimit(RLIMIT_AS, (50*1024*1024, 50*1024*1024))` in preexec_fn |
| Network access | Blocked | Network namespace isolation (no network calls succeed) |
| Filesystem write | `/tmp` only | Container-level mount restrictions |
| Imports | Standard library only | Import hook blocks non-stdlib modules |

## Input Contract

```json
{
  "code": "string (non-empty Python source)",
  "stdin_input": "string (optional, passed to subprocess stdin)"
}
```

## Output Contract (success)

```json
{
  "stdout": "string (≤ 10KB)",
  "stderr": "",
  "exit_code": 0,
  "elapsed_ms": 230
}
```

## Output Contract (failure)

```json
{
  "stdout": "",
  "stderr": "string",
  "exit_code": 1,
  "elapsed_ms": 150,
  "error_type": "RUNTIME_ERROR|SYNTAX_ERROR|SANDBOX_TIMEOUT|SANDBOX_MEMORY|SANDBOX_NETWORK"
}
```

## Error Messages (user-facing)

| Condition | User-facing message |
|-----------|---------------------|
| Timeout | `✗ Code execution timed out (5s limit) — check for infinite loops` |
| Memory exceeded | `✗ Memory limit exceeded (50MB) — check for large data structures` |
| Network blocked | `✗ Network access not allowed in code sandbox` |
| Syntax error | `✗ Syntax error: <line info>` |
| Runtime error | Pass full error to debug-service for hint generation |

## Standard Library Allowlist

Student code may import any module from the Python 3.11 standard library. The sandbox blocks:
- `subprocess` (no shell commands)
- `socket`, `urllib`, `http`, `requests` (no network)
- `os.system`, `os.popen` (no shell)
- Third-party packages (not installed in sandbox)

## Invocation (from exercise-service)

```python
result = sandbox.execute(code=student_code, stdin_input=test_input)
if result["exit_code"] == 0 and result["stdout"].strip() == expected_output:
    grade = "pass"
elif result["error_type"] in ("SANDBOX_TIMEOUT", "SANDBOX_MEMORY", "SANDBOX_NETWORK"):
    return error_response(result["error_type"])
else:
    grade = "fail"
```
