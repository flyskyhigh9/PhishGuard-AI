# PhishGuard AI

Intelligent Multi-Modal Phishing Domain Detection System for Smart India Hackathon 2026 problem SIH1454.

Team: Quantum Spark  
Theme: Blockchain & Cybersecurity  
Status: local URL-intelligence MVP slice running

## Overview
PhishGuard AI is an MVP concept for detecting phishing and brand-impersonation websites using multiple independent signals:

- URL and domain lexical analysis
- optional domain metadata enrichment
- safe browser rendering and screenshots
- visual similarity to known brand references
- credential-taking intention detection
- local and optional external threat intelligence
- optional AI-assisted explanation drafting
- transparent scoring and explanation

The MVP is intended for SIH evaluation and demonstration. It is not a production national cybersecurity platform.

## Current State
Implemented:
- Project folder structure
- Long-term project context
- Progress log
- Architecture document
- Technical implementation plan
- Dependency and risk inventory
- Backend foundation with health and model-info endpoints
- Optional NVIDIA/OpenAI-compatible AI provider configuration and status endpoint
- Frontend foundation dashboard connected to backend status endpoints
- URL intelligence analyzer with SSRF guard, lexical features, brand matching, heuristic scoring, persistence, history API, and dashboard Analyze flow
- Safe local phishing-like fixture for deterministic testing

Not implemented yet:
- Browser sandbox integration in the analyzer
- Visual screenshot comparison and embedding model
- ML model
- Threat intelligence feeds
- Domain metadata enrichment
- Frontend history page

## Planned Tech Stack
- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI
- Database: SQLite for MVP
- ORM: SQLAlchemy
- Browser automation: Playwright
- Visual embeddings: pretrained torchvision model, if feasible
- Structured ML: XGBoost only with validated labeled data
- Tests: pytest for backend, frontend test tooling later
- Optional AI provider: NVIDIA OpenAI-compatible endpoint for assisted explanation drafting only

## Repository Structure
```text
frontend/      Next.js dashboard
backend/       FastAPI backend
ml/            dataset, training, evaluation, and artifacts
data/          brand profiles, references, and sample data
screenshots/   captured analysis screenshots
scripts/       setup and utility scripts
docs/          architecture and implementation docs
tests/         cross-cutting tests
demo_sites/    deterministic local SIH demo fixtures
```

## Documentation
- `context.md` - long-term architecture and project memory
- `progress.md` - append-only development progress log
- `docs/architecture.md` - system architecture
- `docs/implementation-plan.md` - phases, dependencies, risks, offline/network/API-key matrix

## Environment Variables
See `.env.example`.

No API key is mandatory for the MVP. External threat feeds and metadata providers must remain optional.

Optional NVIDIA/OpenAI-compatible provider:
- `ENABLE_AI_EXPLANATIONS=true`
- `NVIDIA_API_KEY=<rotated local key>`
- `NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1`
- `NVIDIA_MODEL=openai/gpt-oss-20b`

This provider is for optional explanation drafting only. It is not used for phishing risk scoring.

## Running Locally
Install backend dependencies:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_backend.ps1
```

Install frontend dependencies:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_frontend.ps1
```

Backend:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_backend.ps1
```

Health check:

```text
http://127.0.0.1:8000/api/v1/health
```

Model info:

```text
http://127.0.0.1:8000/api/v1/model/info
```

AI provider status:

```text
http://127.0.0.1:8000/api/v1/ai/provider
```

AI live probe:

```text
http://127.0.0.1:8000/api/v1/ai/probe
```

The probe performs a real external NVIDIA API call when network access is available. If local network policy blocks sockets, the dashboard reports the live failure instead of showing a fake success.

Frontend:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_frontend.ps1
```

Dashboard:

```text
http://127.0.0.1:3000
```

Safe phishing-like local fixture:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_demo_sites.ps1
```

```text
http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/?session=secure-login&verify=account-update
```

This fixture is for visual/demo testing only. It blocks form submission and does not store data.

Run all current checks:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\test_all.ps1
```

## Security Model
Every submitted URL is untrusted. The planned system must include:

- strict URL validation
- SSRF protection
- private IP and metadata endpoint blocking
- redirect validation
- browser timeouts
- disabled downloads
- no credential entry
- no form submission
- structured logging
- rate limiting

## Limitations
- Current detection is heuristic URL intelligence only.
- No model has been trained.
- No benchmark results exist.
- No visual similarity score should be claimed until implemented.
- No threat-feed match should be claimed without a real feed/local match.
- Playwright is installed, and system Chrome works for smoke screenshots. The bundled Playwright Chromium install may require permission to write under the user profile.

## Next Step
Implement browser sandbox integration using system Chrome/Playwright: safe rendering, screenshot capture, redirect tracking, DOM credential-field detection, and screenshot display in the dashboard.
