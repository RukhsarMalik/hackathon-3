#!/usr/bin/env python3
"""Scaffold a FastAPI + Dapr microservice with all required files."""
import argparse
import os
import sys
from pathlib import Path

MAIN_PY = '''\
from fastapi import FastAPI
from dapr.clients import DaprClient
import uvicorn
import logging

logger = logging.getLogger(__name__)
app = FastAPI(title="{name}-service")


@app.get("/health")
def health():
    return {{"status": "ok", "service": "{name}-service"}}


@app.post("/events/{{topic}}")
async def handle_event(topic: str, data: dict):
    """Dapr pub/sub event handler."""
    logger.info(f"Received event on {{topic}}: {{data}}")
    # TODO: implement event handling logic
    return {{"status": "received"}}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''

REQUIREMENTS_TXT = """\
fastapi==0.115.0
uvicorn[standard]==0.32.0
dapr==1.14.0
openai==1.55.0
httpx==0.27.0
"""

DOCKERFILE = '''\
FROM python:3.11-slim

WORKDIR /app

RUN useradd -m -u 1000 appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

USER appuser

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
'''

DAPR_PUBSUB = '''\
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub
  namespace: default
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "kafka.kafka.svc.cluster.local:9092"
  - name: consumerGroup
    value: "{name}-service"
  - name: authRequired
    value: "false"
'''

K8S_DEPLOYMENT = '''\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}-service
  namespace: default
  labels:
    app: {name}-service
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {name}-service
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: {name}-service
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "{name}-service"
        dapr.io/app-port: "8000"
    spec:
      containers:
      - name: {name}-service
        image: {name}-service:latest
        imagePullPolicy: Never
        ports:
        - containerPort: 8000
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
        env:
        - name: SERVICE_NAME
          value: "{name}-service"
'''

K8S_SERVICE = '''\
apiVersion: v1
kind: Service
metadata:
  name: {name}-service
  namespace: default
spec:
  selector:
    app: {name}-service
  ports:
  - protocol: TCP
    port: 8000
    targetPort: 8000
  type: ClusterIP
'''


def scaffold(name: str, output_dir: Path):
    base = output_dir / name
    (base / "dapr").mkdir(parents=True, exist_ok=True)
    (base / "k8s").mkdir(parents=True, exist_ok=True)

    files = {
        base / "main.py": MAIN_PY.format(name=name),
        base / "requirements.txt": REQUIREMENTS_TXT,
        base / "Dockerfile": DOCKERFILE,
        base / "dapr" / "pubsub.yaml": DAPR_PUBSUB.format(name=name),
        base / "k8s" / "deployment.yaml": K8S_DEPLOYMENT.format(name=name),
        base / "k8s" / "service.yaml": K8S_SERVICE.format(name=name),
    }

    for path, content in files.items():
        path.write_text(content)

    return len(files)


def main():
    parser = argparse.ArgumentParser(description="Scaffold FastAPI + Dapr microservice")
    parser.add_argument("--name", required=True, help="Service name (e.g., triage-service)")
    parser.add_argument("--output-dir", default="./services", help="Output directory (default: ./services)")
    args = parser.parse_args()

    name = args.name.replace("-service", "")  # normalize: triage-service → triage
    output_dir = Path(args.output_dir)

    count = scaffold(name, output_dir)
    print(f"✓ {name}-service scaffold complete — {count} files created")


if __name__ == "__main__":
    main()
