#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

LOG="/tmp/kafka-deploy.log"

check_kubectl
check_helm

echo "Deploying Kafka (chart 32.4.3)..." >> "$LOG"

helm upgrade --install kafka \
  oci://registry-1.docker.io/bitnamicharts/kafka \
  --version 32.4.3 \
  --namespace kafka \
  --create-namespace \
  --set replicaCount=1 \
  --set controller.replicaCount=1 \
  >> "$LOG" 2>&1

echo "✓ Kafka deployed to namespace 'kafka'"
