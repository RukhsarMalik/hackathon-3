#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../common/checks.sh"

IMAGE_NAME="${1:?Usage: deploy.sh <image-name> [namespace]}"
NAMESPACE="${2:-frontend}"
LOG="/tmp/nextjs-deploy.log"

check_kubectl

# Create namespace idempotently
kubectl create namespace "$NAMESPACE" --dry-run=client -o yaml | kubectl apply -f - >> "$LOG" 2>&1

# Apply deployment
kubectl apply -f - >> "$LOG" 2>&1 << MANIFEST
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: $NAMESPACE
  labels:
    app: frontend
spec:
  replicas: 1
  selector:
    matchLabels:
      app: frontend
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: $IMAGE_NAME
        imagePullPolicy: Never
        ports:
        - containerPort: 3000
        resources:
          requests:
            cpu: 200m
            memory: 256Mi
          limits:
            cpu: 1000m
            memory: 1Gi
---
apiVersion: v1
kind: Service
metadata:
  name: frontend
  namespace: $NAMESPACE
spec:
  selector:
    app: frontend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 3000
    nodePort: 30090
  type: NodePort
MANIFEST

echo "✓ Frontend deployed to namespace '$NAMESPACE'"
