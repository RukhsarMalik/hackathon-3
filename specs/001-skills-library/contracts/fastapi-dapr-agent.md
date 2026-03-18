# Contract: fastapi-dapr-agent

## scripts/scaffold.py

**Purpose**: Generate a complete FastAPI + Dapr microservice directory tree.

**Inputs**:
- `--name <service-name>` (REQUIRED) — service name, e.g., `triage-service`
- `--output-dir <path>` (optional, default: `./services/<name>`)

**Environment Variables**: None required

**Generated Files** (all with `<service-name>` substituted):
```
services/<name>/
├── main.py                    # FastAPI app with /health, Dapr pub/sub handler
├── requirements.txt           # fastapi, uvicorn, dapr, openai
├── Dockerfile                 # python:3.11-slim, non-root user, port 8000
├── dapr/
│   └── pubsub.yaml            # Dapr pubsub.kafka component
└── k8s/
    ├── deployment.yaml        # Deployment with Dapr annotations + resource limits
    └── service.yaml           # ClusterIP service on port 8000
```

**Dapr annotations in deployment.yaml**:
```yaml
annotations:
  dapr.io/enabled: "true"
  dapr.io/app-id: "<name>"
  dapr.io/app-port: "8000"
```

**Resource limits in deployment.yaml**:
```yaml
resources:
  requests: { cpu: 100m, memory: 128Mi }
  limits:   { cpu: 500m, memory: 512Mi }
```

**Stdout (success)**: `✓ triage-service scaffold complete — 6 files created`
**Stdout (failure)**: `✗ Scaffold failed: <reason>`
**Exit Code**: `0` success, `1` failure

---

## scripts/verify.py

**Purpose**: Confirm all scaffold files exist and app is importable.

**Inputs**:
- `--name <service-name>` (REQUIRED)

**Checks**:
1. All 6 expected files exist
2. `python -c "import main"` succeeds in `services/<name>/` directory (syntax check)

**Stdout (success)**: `✓ triage-service scaffold verified — all 6 files present`
**Stdout (failure)**: `✗ Missing: dapr/pubsub.yaml, k8s/deployment.yaml`
**Exit Code**: `0` all files present + importable, `1` otherwise
