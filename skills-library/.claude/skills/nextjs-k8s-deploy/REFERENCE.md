# Reference: nextjs-k8s-deploy

## Dockerfile Template (Next.js Multi-Stage)

```dockerfile
# Stage 1: Build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Run
FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV production
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs
EXPOSE 3000
CMD ["node", "server.js"]
```

## imagePullPolicy Explanation

`imagePullPolicy: Never` tells Kubernetes to use the locally loaded image instead of
pulling from a registry. Required for images loaded via `minikube image load`.

## Rolling Update Strategy

The embedded deployment uses:
```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1        # allow 1 extra pod during update
    maxUnavailable: 0  # keep all current pods up until new ones ready
```

This ensures zero-downtime deployments when re-running `deploy.sh`.

## NodePort vs Ingress

Default: NodePort 30080 (accessible via `minikube service frontend --url`)

For Ingress (production-like):
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: frontend
  namespace: frontend
spec:
  rules:
  - host: learnflow.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend
            port:
              number: 80
```

Enable Ingress: `minikube addons enable ingress`

## Monaco Editor Environment Variables

```yaml
env:
- name: NEXT_PUBLIC_API_URL
  value: "http://kong.default.svc.cluster.local:8000"
- name: NEXT_PUBLIC_MONACO_THEME
  value: "vs-dark"
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| ImagePullBackOff | Forgot `minikube image load` — run build.sh again |
| CrashLoopBackOff | Check logs: `kubectl logs -n frontend <pod>` |
| /health returns 404 | Add /health route to Next.js app |
