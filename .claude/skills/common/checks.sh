#!/bin/bash
# Shared prerequisite checks — sourced by all deploy.sh scripts
# Usage: source "$(dirname "$0")/../../common/checks.sh"

# WSL: add Windows tool wrappers to PATH if present
if [ -d "/tmp/learnflow-bin" ]; then
    export PATH="/tmp/learnflow-bin:$PATH"
fi

check_kubectl() {
    if ! command -v kubectl &>/dev/null; then
        echo "✗ kubectl not found — install kubectl and run: minikube start"
        exit 1
    fi
    if ! kubectl cluster-info &>/dev/null 2>&1; then
        echo "✗ kubectl cannot reach cluster — run: minikube start --cpus=4 --memory=8192"
        exit 1
    fi
}

check_helm() {
    if ! command -v helm &>/dev/null; then
        echo "✗ helm not found — install Helm 3.12+: https://helm.sh/docs/intro/install/"
        exit 1
    fi
}

check_docker() {
    if ! command -v docker &>/dev/null; then
        echo "✗ docker not found — install Docker 24+"
        exit 1
    fi
    if ! docker info &>/dev/null 2>&1; then
        echo "✗ docker daemon not running — start Docker Desktop or dockerd"
        exit 1
    fi
}

check_minikube_running() {
    if ! command -v minikube &>/dev/null; then
        echo "✗ minikube not found — install minikube 1.32+"
        exit 1
    fi
    local status
    status=$(minikube status --format='{{.Host}}' 2>/dev/null)
    if [ "$status" != "Running" ]; then
        echo "✗ minikube not running — run: minikube start --cpus=4 --memory=8192 --driver=docker"
        exit 1
    fi
}

check_python3() {
    if ! command -v python3 &>/dev/null; then
        echo "✗ python3 not found — install Python 3.11+"
        exit 1
    fi
}

require_env() {
    local var_name="$1"
    local description="$2"
    if [ -z "${!var_name}" ]; then
        echo "✗ Required environment variable $var_name is not set — $description"
        exit 1
    fi
}
