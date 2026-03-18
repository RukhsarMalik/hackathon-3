# Contract: docusaurus-deploy

## scripts/build.sh

**Purpose**: Run Docusaurus static build and package as Docker image loaded into Minikube.

**Inputs**:
- `$1` = `<docs-dir>` (optional, default: `./docs`) — path to Docusaurus project

**Environment Variables**: None required

**Steps**:
1. `cd <docs-dir> && npm run build` (output to `/tmp/docusaurus-build.log`)
2. `docker build -t docusaurus-site:latest <docs-dir>` (using Nginx base image)
3. `minikube image load docusaurus-site:latest`

**Dockerfile** (embedded in script as heredoc):
```dockerfile
FROM nginx:alpine
COPY build/ /usr/share/nginx/html
EXPOSE 80
USER nginx
```

**Stdout (success)**: `✓ Docusaurus built and image loaded — docs-site:latest ready`
**Stdout (failure)**: `✗ Build failed — see /tmp/docusaurus-build.log`
**Exit Code**: `0` success, `1` failure
**Log File**: `/tmp/docusaurus-build.log` (full npm build output)

---

## scripts/deploy.sh

**Purpose**: Apply Kubernetes manifests for the Docusaurus site (namespace `docs`).

**Inputs**: None (all configuration hardcoded for docs deployment)

**Embedded K8s Manifests**:
- Deployment: `docusaurus-site:latest`, `imagePullPolicy: Never`, namespace `docs`
- Service: NodePort on port 80 (Minikube accessible)
- Resource limits: `requests: {cpu: 50m, memory: 64Mi}`, `limits: {cpu: 200m, memory: 256Mi}`

**Stdout (success)**: `✓ Docs deployed to namespace 'docs'`
**Stdout (failure)**: `✗ Deploy failed: <kubectl error>`
**Exit Code**: `0` success, `1` failure

---

## scripts/verify.py

**Purpose**: Confirm Docusaurus pod is Running and documentation site returns HTTP 200.

**Inputs**: None

**Steps**:
1. Poll pod status in namespace `docs` until Running (timeout 120 seconds)
2. Get URL: `minikube service docusaurus --url -n docs`
3. `curl -s -o /dev/null -w "%{http_code}" <url>` → must be `200`

**Stdout (success)**: `✓ Docs live at http://192.168.49.2:30090 — HTTP 200`
**Stdout (failure)**: `✗ Docs not accessible: <reason>`
**Exit Code**: `0` HTTP 200, `1` otherwise
