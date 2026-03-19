#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

DOCS_DIR="${1:-./docs}"
LOG="/tmp/docusaurus-build.log"

check_docker
check_minikube_running

echo "Building Docusaurus from $DOCS_DIR..." >> "$LOG"

# npm build
(cd "$DOCS_DIR" && npm run build) >> "$LOG" 2>&1

# Write Dockerfile to temp location
DOCKERFILE="$DOCS_DIR/Dockerfile.deploy"
cat > "$DOCKERFILE" << 'DOCKER'
FROM nginx:alpine
COPY build/ /usr/share/nginx/html
EXPOSE 80
USER nginx
DOCKER

echo "Building Docker image..." >> "$LOG"
docker build -t docusaurus-site:latest -f "$DOCKERFILE" "$DOCS_DIR" >> "$LOG" 2>&1

echo "Loading image into Minikube..." >> "$LOG"
minikube image load docusaurus-site:latest >> "$LOG" 2>&1

rm -f "$DOCKERFILE"
echo "✓ Docusaurus built and image loaded — docusaurus-site:latest ready"
