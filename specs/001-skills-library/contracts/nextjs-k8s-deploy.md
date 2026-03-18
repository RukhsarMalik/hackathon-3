# Contract: nextjs-k8s-deploy

## scripts/build.sh

**Purpose**: Build Docker image for a Next.js app and load it into Minikube.

**Inputs**:
- `$1` = `<image-name>` (REQUIRED) — e.g., `learnflow-frontend:latest`
- `$2` = `<app-dir>` (REQUIRED) — path to Next.js project directory

**Environment Variables**: None (uses current Docker context; Minikube must be running)

**Steps**:
1. `docker build -t <image-name> <app-dir>` (output to `/tmp/nextjs-build.log`)
2. `minikube image load <image-name>`

**Stdout (success)**: `✓ Image learnflow-frontend:latest built and loaded into Minikube`
**Stdout (failure)**: `✗ Build failed — see /tmp/nextjs-build.log`
**Exit Code**: `0` success, `1` failure
**Log File**: `/tmp/nextjs-build.log` (full docker build output)

---

## scripts/deploy.sh

**Purpose**: Apply Kubernetes manifests for the Next.js frontend (idempotent).

**Inputs**:
- `$1` = `<image-name>` (REQUIRED) — must match what was loaded in build.sh
- `$2` = `<namespace>` (optional, default: `frontend`)

**Embedded Templates**: Deployment + Service manifest templates are embedded in the script
as heredocs; substituted with `$image_name` and `$namespace` before applying.

**K8s Deployment spec**:
- `imagePullPolicy: Never` (Minikube local image)
- Resource limits: `requests: {cpu: 200m, memory: 256Mi}`, `limits: {cpu: 1000m, memory: 1Gi}`
- Rolling update strategy: `maxSurge: 1`, `maxUnavailable: 0`

**Stdout (success)**: `✓ Frontend deployed to namespace 'frontend'`
**Stdout (failure)**: `✗ Deploy failed: <kubectl error>`
**Exit Code**: `0` success, `1` failure

---

## scripts/verify.py

**Purpose**: Confirm frontend pod is Running and `/health` route returns HTTP 200.

**Inputs**:
- Positional `[namespace]` (optional, default: `frontend`)

**Steps**:
1. Poll pod status until Running (timeout 120 seconds)
2. Get service URL: `minikube service frontend --url -n <namespace>`
3. `curl -s -o /dev/null -w "%{http_code}" <url>/health` → must be `200`

**Stdout (success)**: `✓ Frontend running — HTTP 200 at http://192.168.49.2:30080`
**Stdout (failure)**: `✗ Frontend not ready: pod CrashLoopBackOff` or `✗ /health returned 503`
**Exit Code**: `0` HTTP 200, `1` otherwise
