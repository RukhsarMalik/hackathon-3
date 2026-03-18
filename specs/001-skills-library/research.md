# Research: Skills Library — Hackathon III

**Branch**: `001-skills-library` | **Date**: 2026-03-08 | **Phase**: 0

---

## 1. SKILL.md YAML Frontmatter Schema

**Decision**: Use the official Claude Code Skills YAML schema with `name`, `description`,
and `allowed-tools` as the core fields.

**Rationale**: The official schema is intentionally minimal — only `description` is truly
required for auto-invocation. `name` provides the slash-command handle; `allowed-tools`
restricts which tools Claude can use during skill execution.

**Full field reference**:

| Field | Required | Type | Notes |
|---|---|---|---|
| `name` | Recommended | string | Lowercase, hyphens, max 64 chars; becomes `/slash-command` |
| `description` | Recommended | string | Max 1024 chars; used by agent to auto-select skill |
| `allowed-tools` | Optional | comma-list | Restricts Claude tools (e.g., `Bash, Read, Write`) |
| `argument-hint` | Optional | string | Shown in autocomplete (e.g., `[service-name]`) |
| `model` | Optional | string | Override model for this skill |
| `context` | Optional | string | `fork` for subagent execution |
| `user-invocable` | Optional | boolean | Default `true`; set `false` to hide from `/` menu |
| `disable-model-invocation` | Optional | boolean | Prevent auto-trigger; manual only |

**Used in this project**: `name`, `description`, `allowed-tools`, `argument-hint` (where useful)

**Goose compatibility**: Goose natively reads `.claude/skills/` and parses the same YAML
frontmatter. No additional fields needed for Goose. Both Claude Code and Goose honor `name`
and `description` for skill discovery.

---

## 2. Helm Chart Versions (Pinned)

**Decision**: Pin all Bitnami charts to specific versions using OCI registry.

| Service | Chart | Chart Version | App Version | Registry |
|---|---|---|---|---|
| Kafka | bitnami/kafka | **32.4.3** | Kafka 3.x | `oci://registry-1.docker.io/bitnamicharts/kafka` |
| PostgreSQL | bitnami/postgresql | **18.5.1** | PostgreSQL 16 | `oci://registry-1.docker.io/bitnamicharts/postgresql` |
| Dapr | dapr/dapr | **1.17** | Dapr 1.17 | `https://dapr.github.io/helm-charts/` |

**Rationale**:
- Pinned versions ensure reproducible deployments across hackathon sessions
- OCI-based Bitnami charts require no `helm repo add` (Helm 3.8+ native)
- Kafka KRaft mode (no ZooKeeper) preferred in chart 32.x for simpler single-node setup
- PostgreSQL 16 is current LTS; chart 18.5.1 includes latest security patches

**Alternatives considered**:
- Floating `latest` tag: Rejected — breaks reproducibility; chart updates can change APIs
- Bitnami repo (`helm repo add bitnami https://charts.bitnami.com/bitnami`): Still works but
  OCI is cleaner (no mutable repo state)

**Installation commands**:
```bash
# Kafka (KRaft mode, single broker)
helm upgrade --install kafka \
  oci://registry-1.docker.io/bitnamicharts/kafka \
  --version 32.4.3 \
  --namespace kafka --create-namespace \
  --set replicaCount=1 \
  --set controller.replicaCount=1

# PostgreSQL
helm upgrade --install postgres \
  oci://registry-1.docker.io/bitnamicharts/postgresql \
  --version 18.5.1 \
  --namespace postgres --create-namespace \
  --set auth.postgresPassword=$POSTGRES_PASSWORD

# Dapr
helm repo add dapr https://dapr.github.io/helm-charts/
helm repo update
helm upgrade --install dapr dapr/dapr \
  --version=1.17 \
  --namespace dapr-system --create-namespace \
  --wait
```

---

## 3. Python MCP Client Library

**Decision**: Use the official `mcp` Python package v1.26.0.

**Rationale**: Actively maintained, Python 3.10+ compatible, supports both stdio and
streamable-HTTP transports. This is the reference implementation from Anthropic.

**Installation**: `pip install "mcp[cli]"` or `uv add "mcp[cli]"`

**Core import pattern**:
```python
from mcp import ClientSession
from mcp.client.stdio import stdio_client          # for stdio-based MCP servers
from mcp.client.streamable_http import streamable_http_client  # for HTTP-based servers
```

**Code execution pattern** (minimal context output):
```python
import asyncio
from mcp import ClientSession
from mcp.client.stdio import stdio_client

async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("tool_name", {"param": "value"})
            # Filter here — only print summary:
            items = result.content  # Full data stays in script
            print(f"✓ {len(items)} items processed")  # Only this enters context

asyncio.run(run())
```

**Alternatives considered**:
- Direct subprocess MCP calls: More brittle, no error handling, not idiomatic
- OpenAI function-calling style: Different paradigm, not MCP-native

---

## 4. Minikube Local Image Loading

**Decision**: Use `minikube image load <image-name>` + `imagePullPolicy: Never`.

**Command**:
```bash
# Build the image
docker build -t my-app:latest ./app-dir

# Load into Minikube's internal image registry
minikube image load my-app:latest

# In Kubernetes deployment manifest:
# spec.containers[].imagePullPolicy: Never
```

**Rationale**: No external registry required; images persist in Minikube cluster across
pod restarts (within same Minikube session); official Minikube documentation pattern.

**Alternative**: `eval $(minikube docker-env)` + docker build: Builds directly in Minikube's
Docker. Also valid but requires env setup before every build session; `minikube image load`
is more portable for CI/script use.

---

## 5. Dapr v1.17 Key Facts

**Version**: 1.17 (released 2026-02-27) — current stable

**Relevant for LearnFlow skills**:
- Pub/Sub component for Kafka: use `pubsub.kafka` component type
- State store: use `state.postgresql` component type (for Neon PostgreSQL)
- Dapr app annotation set: `dapr.io/enabled: "true"`, `dapr.io/app-id`, `dapr.io/app-port`

**fastapi-dapr-agent scaffold will generate**:
```yaml
# dapr/pubsub.yaml (Kafka pub/sub component)
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "kafka.kafka.svc.cluster.local:9092"
  - name: consumerGroup
    value: "<service-name>"
```

---

## 6. Goose Skills Directory Compatibility

**Decision**: Use `.claude/skills/` exclusively — confirmed Goose native path.

**Confirmed behavior**: Goose reads skills from multiple directories in priority order.
`.claude/skills/` (project-level) is in the priority list and is natively discovered.

**Priority order** (later = higher priority):
1. `~/.claude/skills/` (global)
2. `~/.config/agents/skills/` (global portable)
3. `~/.config/goose/skills/` (global Goose-specific)
4. `./.claude/skills/` ← **our path** (project-level, shared with Claude Code)
5. `./.goose/skills/` (project-level Goose-specific)
6. `./.agents/skills/` (project-level portable)

**Implication**: No duplication needed. Single `.claude/skills/` directory works for both
Claude Code and Goose. Cross-agent compatibility is achieved at zero extra cost.

---

## Resolutions Summary

| Unknown | Resolution |
|---|---|
| SKILL.md frontmatter schema | Use `name` + `description` + `allowed-tools`; optional `argument-hint` |
| Helm chart versions | Kafka: 32.4.3, PostgreSQL: 18.5.1, Dapr: 1.17 (all pinned) |
| Python MCP library | `mcp` v1.26.0 — `from mcp import ClientSession` |
| Minikube image strategy | `minikube image load` + `imagePullPolicy: Never` |
| Dapr version | 1.17 (current stable, released 2026-02-27) |
| Goose path compatibility | `.claude/skills/` is natively read by Goose — no duplication needed |
