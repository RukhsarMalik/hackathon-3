#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

LOG="/tmp/postgres-deploy.log"

check_kubectl
check_helm
require_env "POSTGRES_PASSWORD" "set a secure password, e.g.: export POSTGRES_PASSWORD=mysecretpassword"

echo "Deploying PostgreSQL (chart 18.5.1, PostgreSQL 16)..." >> "$LOG"

helm upgrade --install postgres \
  oci://registry-1.docker.io/bitnamicharts/postgresql \
  --version 18.5.1 \
  --namespace postgres \
  --create-namespace \
  --set auth.postgresPassword="$POSTGRES_PASSWORD" \
  >> "$LOG" 2>&1

echo "✓ PostgreSQL deployed to namespace 'postgres'"
