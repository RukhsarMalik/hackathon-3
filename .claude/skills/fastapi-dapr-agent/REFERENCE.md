# Reference: fastapi-dapr-agent

## Scaffold File Reference

`scaffold.py --name triage-service` generates `services/triage/` with:

| File | Purpose |
|---|---|
| `main.py` | FastAPI app with /health + Dapr pub/sub handler |
| `requirements.txt` | fastapi, uvicorn, dapr, openai |
| `Dockerfile` | python:3.11-slim, non-root user (appuser) |
| `dapr/pubsub.yaml` | Dapr pubsub.kafka component |
| `k8s/deployment.yaml` | K8s Deployment with Dapr annotations |
| `k8s/service.yaml` | ClusterIP Service on port 8000 |

## Dapr Annotations (in deployment.yaml)

```yaml
annotations:
  dapr.io/enabled: "true"
  dapr.io/app-id: "triage-service"
  dapr.io/app-port: "8000"
```

## Dapr Component Reference

### pub/sub (Kafka)
```yaml
spec:
  type: pubsub.kafka
  metadata:
  - name: brokers
    value: "kafka.kafka.svc.cluster.local:9092"
  - name: consumerGroup
    value: "triage-service"
```

### State Store (PostgreSQL)
```yaml
spec:
  type: state.postgresql
  metadata:
  - name: connectionString
    value: "host=postgres-postgresql.postgres.svc.cluster.local ..."
```

## Agent Service Pattern (FastAPI + OpenAI SDK)

```python
from openai import OpenAI
from fastapi import FastAPI

client = OpenAI()
app = FastAPI()

@app.post("/triage")
async def triage(query: dict):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": query["message"]}]
    )
    return {"response": response.choices[0].message.content}
```

## LearnFlow Agent Services

| Service | Dapr App-ID | Primary Topic |
|---|---|---|
| triage-service | triage-service | learning.query-received |
| concepts-service | concepts-service | learning.concept-requested |
| debug-service | debug-service | code.error-detected |
| exercise-service | exercise-service | exercise.requested |
| progress-service | progress-service | learning.progress-updated |

## Resource Sizing Guide

| Environment | CPU Request | CPU Limit | Memory Request | Memory Limit |
|---|---|---|---|---|
| Minikube (dev) | 100m | 500m | 128Mi | 512Mi |
| Production | 200m | 1000m | 256Mi | 1Gi |
