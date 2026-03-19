# Reference: docusaurus-deploy

## docusaurus.config.js Reference

```javascript
module.exports = {
  title: 'LearnFlow Documentation',
  tagline: 'AI-Powered Python Tutoring Platform',
  url: 'http://localhost',
  baseUrl: '/',
  organizationName: 'learnflow',
  projectName: 'learnflow-docs',
  themeConfig: {
    navbar: {
      title: 'LearnFlow',
      items: [
        { to: '/docs/skills', label: 'Skills', position: 'left' },
        { to: '/docs/api', label: 'API', position: 'left' },
        { to: '/docs/architecture', label: 'Architecture', position: 'left' },
      ],
    },
  },
  presets: [['classic', { docs: { sidebarPath: './sidebars.js' } }]],
};
```

## Recommended Navigation Structure

```
docs/
├── intro.md                    # LearnFlow overview
├── skills/
│   ├── overview.md             # Skills library guide
│   ├── kafka-k8s-setup.md      # Copied from REFERENCE.md
│   ├── postgres-k8s-setup.md
│   └── ...
├── api/
│   ├── triage-service.md       # OpenAPI spec
│   └── ...
└── architecture/
    ├── overview.md             # System diagram
    ├── kafka-topics.md         # Topic reference
    └── dapr-components.md
```

## K8s Manifest (Embedded in deploy.sh)

The Nginx deployment uses:
- `imagePullPolicy: Never` (Minikube local image)
- Non-root `nginx` user
- NodePort 30090 (accessible via `minikube service docusaurus --url -n docs`)
- Resource limits: 50m/200m CPU, 64Mi/256Mi memory

## Custom Dockerfile Options

Replace the Nginx base with a custom server:
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY build/ ./
RUN npm install -g serve
EXPOSE 3000
CMD ["serve", "-s", ".", "-l", "3000"]
```

Update port in deploy.sh's Service manifest accordingly.

## Adding New Pages

1. Create `docs/<category>/<page>.md`
2. Add to `sidebars.js` under appropriate category
3. Re-run `build.sh` and `deploy.sh`

## SSL/TLS with cert-manager

For HTTPS (production):
```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.16.0/cert-manager.yaml
# Then add Ingress with cert-manager annotation
```
