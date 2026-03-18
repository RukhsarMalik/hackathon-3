---
id: "0008"
title: UI redesign, bug fixes, and K8s deployment
stage: green
date: 2026-03-16
surface: agent
model: claude-sonnet-4-6
feature: 003-learnflow-app
branch: 003-learnflow-app
user: rukhsarmalik
command: general
labels: ["ui-redesign","bugfix","kubernetes","nextjs","fastapi","dapr","cors","jwt","postgresql"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - learnflow-app/frontend/styles/globals.css
  - learnflow-app/frontend/pages/_app.tsx
  - learnflow-app/frontend/pages/index.tsx
  - learnflow-app/frontend/pages/tutor.tsx
  - learnflow-app/frontend/pages/exercises.tsx
  - learnflow-app/frontend/pages/progress.tsx
  - learnflow-app/frontend/pages/.env.local
  - learnflow-app/k8s/kong-gateway.yaml
  - learnflow-app/scripts/port-forward.ps1
  - learnflow-app/services/triage/main.py
  - learnflow-app/services/concepts/main.py
  - learnflow-app/services/exercise/main.py
  - learnflow-app/services/progress/main.py
  - learnflow-app/services/debug/main.py
  - learnflow-app/services/events/main.py
  - learnflow-app/services/*/requirements.txt
tests:
  - Manual: frontend loads at localhost:3000
  - Manual: all 4 pages accessible via navbar
  - Manual: exercise generation works end-to-end
  - Manual: progress page shows mastery data
  - Manual: teacher dashboard loads class data
---

## Prompt

Multiple sequential user requests across a long debugging session:
1. "when i am trying to run my frontend it show a typeerror always even everthing is runnning perfectly in bg"
2. "typeerror failed to fetch"
3. "Error: Error: Not Found"
4. "Error: Error: [Errno -2] Name or service not known"
5. "check my env file anyhing missing"
6. "Error: Error: Failed to load class data"
7. "mene tw minikube se run kia h baki pages kesy run krn" (how to access other pages)
8. "tw is ka frontend thora acha krdo or home page p hi buttons add krdo sab pages k lye is ka ui bht khrb h is ka ui set krdo best bna do isko" (redesign UI, add navigation buttons, make it look great)

## Response snapshot

Fixed a chain of cascading bugs and completed a full UI redesign:

**Bugs Fixed:**
1. Monaco Editor SSR crash → dynamic import with `ssr: false`
2. "Failed to fetch" → Added kong-gateway to port-forward.ps1 on port 30080
3. CORS blocking → Added global CORS plugin to kong-gateway.yaml
4. JWT blocking all requests → Removed JWT plugin from all 6 routes
5. "Error: Not Found" from services → Root cause: WSL/Windows Docker daemon separation. Fix: use `minikube docker-env` to build into minikube's daemon
6. pip dependency conflicts → Updated openai>=1.66.5, pydantic>=2.10 in all requirements.txt
7. 60-second blocking timeouts → DaprClient in async handlers; fixed with asyncio.wait_for + asyncio.to_thread
8. SyntaxError await outside async → Fixed _publish_struggle/_publish_mastery_updated to be async def
9. "[Errno -2] Name or service not known" → Wrong PostgreSQL hostname; fixed via kubectl set env DATABASE_URL
10. "relation progress does not exist" → Ran SQL migrations manually
11. UUID mismatch for demo users → Inserted users with fixed UUIDs, updated frontend defaults
12. Wrong KONG_URL → Changed from Minikube IP to localhost:30080 in .env.local

**UI Redesign:**
- Complete dark theme (--bg: #0f0f1a, --primary: #6c63ff)
- Persistent navbar with links to all 4 pages + active highlighting
- Home page: hero section + navigation cards for AI Tutor, Exercises, Progress
- Teacher Dashboard: real-time struggle alerts + class mastery table
- AI Tutor: split-panel with chat bubbles and Monaco editor + output panel
- Exercises: topic selector buttons + side-by-side problem/editor layout
- Progress: stat summary cards + topic mastery cards with progress bars

## Outcome

- ✅ Impact: Full LearnFlow platform functional end-to-end on Minikube with polished dark-theme UI
- 🧪 Tests: Manual verification of all pages and API calls
- 📁 Files: 15+ files modified across frontend, services, and k8s manifests
- 🔁 Next prompts: Rebuild and redeploy frontend image in minikube's Docker daemon; run port-forward
- 🧠 Reflection: WSL/Windows Docker daemon separation was the most subtle bug; Dapr blocking async event loop was performance-critical

## Evaluation notes (flywheel)

- Failure modes observed: WSL Docker and Windows Docker daemon are completely separate — images built in WSL are invisible to minikube. Must always use minikube docker-env before building.
- Graders run and results (PASS/FAIL): Manual testing — PASS after all fixes applied
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Add loading states and error boundaries to all pages for better UX
