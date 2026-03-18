#!/bin/bash
# Preflight check — verifies all tools needed for skills are installed and running
# Usage: bash .claude/skills/common/preflight.sh

PASS=0
FAIL=0
MISSING=()

check() {
    local name="$1"
    local cmd="$2"
    if eval "$cmd" &>/dev/null 2>&1; then
        echo "  ✓ $name"
        ((PASS++))
    else
        echo "  ✗ $name"
        MISSING+=("$name")
        ((FAIL++))
    fi
}

echo "Checking prerequisites for skills-library..."
echo ""
check "kubectl (cluster reachable)"  "kubectl cluster-info"
check "helm 3.x"                     "helm version"
check "docker daemon"                "docker info"
check "minikube running"             "minikube status | grep -q 'host: Running'"
check "python3"                      "python3 --version"
check "claude"                       "claude --version"
check "goose"                        "goose --version"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✓ All $PASS checks passed — ready for hackathon"
    exit 0
else
    echo "✗ $FAIL check(s) failed: ${MISSING[*]}"
    echo "  Fix the above before running skills."
    exit 1
fi
