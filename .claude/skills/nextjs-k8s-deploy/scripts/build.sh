#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

IMAGE_NAME="${1:?Usage: build.sh <image-name> <app-dir>}"
APP_DIR="${2:?Usage: build.sh <image-name> <app-dir>}"
LOG="/tmp/nextjs-build.log"

check_docker
check_minikube_running

echo "Building $IMAGE_NAME from $APP_DIR..." >> "$LOG"
docker build -t "$IMAGE_NAME" "$APP_DIR" >> "$LOG" 2>&1

echo "Loading $IMAGE_NAME into Minikube..." >> "$LOG"
minikube image load "$IMAGE_NAME" >> "$LOG" 2>&1

echo "✓ Image $IMAGE_NAME built and loaded into Minikube"
