# Contract: kafka-k8s-setup

## scripts/deploy.sh

**Purpose**: Deploy Apache Kafka to Kubernetes using Bitnami Helm chart 32.4.3.

**Inputs**: None (all configuration is hardcoded/pinned in script)

**Environment Variables**: None required (Helm uses kubeconfig from `~/.kube/config`)

**Helm Command**:
```bash
helm upgrade --install kafka \
  oci://registry-1.docker.io/bitnamicharts/kafka \
  --version 32.4.3 \
  --namespace kafka --create-namespace \
  --set replicaCount=1 \
  --set controller.replicaCount=1
```

**Side Effects**:
- Creates namespace `kafka` if not exists
- Installs/upgrades Helm release `kafka` in namespace `kafka`

**Stdout (success)**: `✓ Kafka deployed to namespace 'kafka'`
**Stdout (failure)**: `✗ Helm install failed: <reason>`
**Exit Code**: `0` success, `1` failure
**Log File**: `/tmp/kafka-deploy.log` (full helm/kubectl output)

---

## scripts/verify.py

**Purpose**: Poll until all Kafka pods reach Running state; timeout after 300 seconds.

**Inputs**: None

**Environment Variables**:
- `KAFKA_WAIT_TIMEOUT` (optional, default: `300`) — seconds to wait before timeout

**Side Effects**: None (read-only kubectl queries)

**Stdout (success)**: `✓ Kafka ready — 2/2 pods running`
**Stdout (failure)**: `✗ Timeout: 1/2 pods running — check /tmp/kafka-deploy.log`
**Exit Code**: `0` all pods running, `1` timeout or error
