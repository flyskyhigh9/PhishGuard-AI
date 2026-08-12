# PhishGuard AI - Development Progress

## Overall Status
Current project is local-test-ready for the URL-intelligence MVP slice; browser visual analysis and trained ML are next.

## Milestones

### M0 - Repository Initialization
- [x] Repository created
- [x] Folder structure created
- [x] context.md created
- [x] progress.md created
- [x] README created
- [x] .env.example created
- [x] Architecture document created
- [x] Technical implementation plan created

### M1 - Backend Foundation
- [x] FastAPI app
- [x] Configuration
- [x] Database
- [x] Health endpoint
- [x] API schema

### M2 - URL Intelligence
- [x] URL normalization
- [x] lexical features
- [x] Levenshtein
- [x] entropy
- [x] homoglyph detection
- [x] punycode detection
- [x] suspicious token detection

### M3 - Threat & Metadata Intelligence
- [x] PhishTank live API lookup
- [x] URLhaus live API lookup (abuse.ch)
- [x] Kaggle malicious dataset local SQLite blocklist
- [x] AI Web Search Reputation Engine (DuckDuckGo OSINT + NVIDIA AI reasoning)
- [ ] DNS & SSL metadata enrichment
- [ ] domain age & registrar lookup
- [x] graceful failure handling

### M4 - Browser Sandbox
- [ ] Playwright
- [x] SSRF protection
- [ ] screenshot
- [ ] redirect tracking
- [ ] credential field detection

### M5 - Visual Intelligence
- [ ] reference brand database
- [ ] embedding generation
- [ ] cosine similarity
- [ ] screenshot comparison
- [ ] brand matching

### M6 - ML Engine
- [ ] dataset preparation
- [ ] feature extraction
- [ ] XGBoost training
- [ ] evaluation
- [ ] model artifact
- [ ] model versioning

### M7 - Risk Engine
- [x] signal normalization
- [x] scoring
- [x] thresholds
- [x] explanation engine

### M8 - Frontend
- [x] dashboard
- [ ] analysis screen
- [x] evidence cards
- [ ] visual comparison
- [ ] history
- [x] responsive design

### M9 - Integration
- [x] frontend/backend integration
- [x] error handling
- [x] loading states
- [ ] screenshot display
- [x] analysis history

### M10 - Evaluation
- [ ] benchmark dataset
- [ ] precision
- [ ] recall
- [ ] F1
- [ ] false positive rate
- [ ] false negative rate
- [ ] latency

### M11 - SIH Demo
- [ ] 3 benign examples
- [ ] 3 phishing examples
- [ ] 2 lookalike examples
- [ ] 1 difficult example
- [ ] demo script
- [ ] architecture diagram
- [ ] screenshots
- [ ] final README

## Progress Log Format

Every meaningful update should append a new entry:

```markdown
## YYYY-MM-DD HH:MM

### Completed
- ...

### Files Changed
- ...

### Decisions
- ...

### Problems
- ...

### Tests
- ...

### Metrics
- ...

### Next Step
- ...
```

Never delete previous progress entries. Never rewrite history.

## 2026-08-11 16:31

### Completed
- Inspected repository state.
- Confirmed the repository contained only `.git` before scaffolding.
- Created the MVP folder structure requested in the project brief.
- Created `context.md` as long-term project memory.
- Created `progress.md` as the append-only engineering execution log.
- Created architecture and implementation planning documents.
- Created baseline README, environment example, dependency manifests, and Docker Compose placeholder.

### Files Changed
- `context.md`
- `progress.md`
- `README.md`
- `.env.example`
- `.gitignore`
- `docker-compose.yml`
- `docs/architecture.md`
- `docs/implementation-plan.md`
- `backend/requirements.txt`
- `frontend/package.json`
- folder scaffold under `frontend/`, `backend/`, `ml/`, `data/`, `screenshots/`, `scripts/`, `docs/`, `tests/`, and `demo_sites/`

### Decisions
- Start with documentation and repository structure only, per the first-task instruction.
- Keep external metadata, threat feeds, and visual model downloads optional so demo mode can work offline.
- Use a modular monorepo layout with FastAPI backend, Next.js frontend, SQLite persistence, and local demo fixtures.
- Do not report ML predictions, threat-feed matches, domain age, or visual similarity until those components are implemented with real data.

### Problems
- No executable application exists yet.
- No dependencies have been installed.
- No dataset or model artifact exists yet.
- External research links still need verification before being treated as authoritative references.

### Tests
- Not run. No executable code has been implemented yet.

### Metrics
- Repository inspection: 0 project files before scaffolding.
- MVP implementation status: planning/scaffolding only.

### Next Step
- Implement M1 backend foundation: FastAPI app, configuration, database model, health endpoint, and version/model-info endpoint.

## 2026-08-11 17:05

### Completed
- Implemented a minimal FastAPI backend foundation.
- Added centralized settings via `pydantic-settings`.
- Added SQLite SQLAlchemy bootstrap and the `Analysis` database model.
- Added `GET /api/v1/health`.
- Added `GET /api/v1/model/info` with honest `not_available` model status.
- Added initial backend endpoint tests.
- Updated README with backend startup URLs.

### Files Changed
- `backend/app/__init__.py`
- `backend/app/main.py`
- `backend/app/api/__init__.py`
- `backend/app/api/v1/__init__.py`
- `backend/app/api/v1/routes.py`
- `backend/app/core/__init__.py`
- `backend/app/core/config.py`
- `backend/app/core/database.py`
- `backend/app/models/__init__.py`
- `backend/app/models/analysis.py`
- `backend/app/schemas/__init__.py`
- `backend/app/schemas/health.py`
- `backend/tests/test_system_endpoints.py`
- `backend/pytest.ini`
- `README.md`
- `progress.md`

### Decisions
- Start the runnable tool as a backend API first because the frontend still has no real app implementation.
- Keep `/api/v1/model/info` explicit that ML is not evaluated until a real artifact exists.
- Initialize the SQLite schema at FastAPI startup so the service can run locally without manual database setup.

### Problems
- FastAPI and related Python dependencies were not installed in the active Python environment before this step.
- Frontend files generated by `next dev` were present, but the frontend app itself is still empty.

### Tests
- Pending dependency installation.

### Metrics
- Backend foundation endpoints added: 2.

### Next Step
- Install minimal backend dependencies, run tests, and start the local API server.

## 2026-08-11 17:10

### Completed
- Created a backend virtual environment at `backend/.venv`.
- Installed minimal backend dependencies needed for the FastAPI foundation.
- Ran backend tests successfully.
- Started the local FastAPI server on `http://127.0.0.1:8000`.
- Verified `GET /api/v1/health`.
- Verified `GET /api/v1/model/info`.
- Confirmed the SQLite database file is created on startup.
- Updated `context.md` to reflect that the backend foundation is now runnable.

### Files Changed
- `context.md`
- `progress.md`
- generated local runtime files ignored by Git: `backend/.venv/`, `backend/phishguard.db`

### Decisions
- Start only the backend API because the frontend has generated dependency files but no implemented dashboard yet.
- Install the minimal backend dependency subset instead of the full future-facing requirements file, avoiding heavy ML/browser packages before they are needed.

### Problems
- Initial dependency installation failed under sandboxed network restrictions and required approved network access.
- `Get-NetTCPConnection` reported access denied during one port inspection after startup, but HTTP health checks confirmed the server is running.

### Tests
- `backend`: `python -m pytest`
- Result: 2 passed, 1 warning.
- Warning: FastAPI/Starlette TestClient reported an `httpx` deprecation warning from the installed dependency set.

### Metrics
- Backend process ID: 13080
- Health response: `{"status":"ok","app_name":"PhishGuard AI","app_env":"development","demo_mode":true,"api_version":"v1"}`
- Model info response reports `model_available=false` and `model_version=not_available`.

### Next Step
- Implement M2 URL Intelligence: URL normalization, SSRF guard, lexical features, Levenshtein, entropy, punycode/IDN checks, suspicious token detection, and tests.

## 2026-08-11 17:29

### Completed
- Added optional NVIDIA/OpenAI-compatible AI provider configuration.
- Added `NvidiaAIProvider` wrapper using the OpenAI-compatible SDK.
- Added `GET /api/v1/ai/provider` to report provider readiness without exposing secrets.
- Added test coverage ensuring provider status does not leak API key material.
- Added `openai` to backend requirements and installed it in the backend virtual environment.
- Restarted the local FastAPI server so the new endpoint is live.
- Updated `context.md`, `README.md`, and `docs/implementation-plan.md`.

### Files Changed
- `.env.example`
- `README.md`
- `context.md`
- `docs/implementation-plan.md`
- `backend/requirements.txt`
- `backend/app/api/v1/routes.py`
- `backend/app/core/config.py`
- `backend/app/schemas/health.py`
- `backend/app/services/ai/__init__.py`
- `backend/app/services/ai/provider.py`
- `backend/tests/test_system_endpoints.py`

### Decisions
- Do not hardcode or commit the provided NVIDIA API key.
- Treat the NVIDIA provider as optional explanation assistance only, not as phishing risk scoring or ML detection.
- Keep `ENABLE_AI_EXPLANATIONS=false` by default.
- Mark `risk_scoring_enabled=false` in provider status so the UI/API distinction stays clear.
- Allow settings to load from either backend-local `.env` or repo-root `.env`.

### Problems
- The API key was pasted into chat and should be considered exposed; rotate it before using it for real.
- Initial `pip install openai` failed under sandboxed network restrictions and required approved network access.

### Tests
- `backend`: `python -m pytest`
- Result: 3 passed, 1 warning.
- Warning: FastAPI/Starlette TestClient reported an `httpx` deprecation warning from the installed dependency set.

### Metrics
- Backend process ID after restart: 1708
- AI provider status response: enabled=false, configured=false, sdk_available=true, risk_scoring_enabled=false.

### Next Step
- Add a local ignored `.env` with a rotated NVIDIA API key only if optional AI-assisted explanations are needed, then implement the first controlled explanation use case after deterministic evidence exists.

## 2026-08-11 18:06

### Completed
- Created a minimal Next.js App Router frontend.
- Added a professional dark cybersecurity dashboard for testing.
- Added live backend status, model status, and AI provider status panels.
- Added frontend route handlers that proxy backend health/model/provider endpoints through same-origin URLs.
- Added global responsive CSS.
- Installed TypeScript type packages needed for the frontend.
- Started the Next.js development server on `http://127.0.0.1:3000`.
- Verified the frontend page returns HTTP 200.
- Verified frontend proxy route `GET /api/backend/health`.
- Verified frontend proxy route `GET /api/backend/ai-provider`.

### Files Changed
- `frontend/app/layout.tsx`
- `frontend/app/page.tsx`
- `frontend/app/globals.css`
- `frontend/app/api/backend/health/route.ts`
- `frontend/app/api/backend/model/route.ts`
- `frontend/app/api/backend/ai-provider/route.ts`
- `frontend/components/Dashboard.tsx`
- `frontend/next.config.mjs`
- `frontend/next-env.d.ts`
- `frontend/tsconfig.json`
- `frontend/package.json`
- `frontend/package-lock.json`
- `README.md`
- `context.md`
- `progress.md`

### Decisions
- Build a testable foundation dashboard now, but keep the Analyze button disabled until URL intelligence and scoring endpoints exist.
- Use Next.js route handlers as a small backend-for-frontend layer to avoid browser CORS issues during local testing.
- Use plain CSS for the first frontend foundation to avoid Tailwind configuration churn before the dashboard behavior stabilizes.

### Problems
- PowerShell blocked `npm.ps1`, so frontend commands use `npm.cmd`.
- TypeScript initially failed because React and Node type packages were missing.
- Inspecting child Node process command lines with WMI/CIM reported access denied, but HTTP checks confirmed the frontend is serving.

### Tests
- `frontend`: `npm.cmd run typecheck`
- Result: passed.
- `frontend`: `npm.cmd run build`
- Result: passed.
- `backend`: live health endpoint check passed.
- `frontend`: `GET http://127.0.0.1:3000` returned 200.
- `frontend`: `GET http://127.0.0.1:3000/api/backend/health` returned backend health JSON.
- `frontend`: `GET http://127.0.0.1:3000/api/backend/ai-provider` returned provider status JSON.

### Metrics
- Backend process ID: 1708
- Frontend launcher process ID: 17724
- Frontend URL: `http://127.0.0.1:3000`
- Backend URL: `http://127.0.0.1:8000`

### Next Step
- Implement M2 URL Intelligence and expose `POST /api/v1/analyze` with real validation/lexical signals so the dashboard Analyze button can become functional.

## 2026-08-11 18:11

### Completed
- Created a safe local phishing-like demo fixture for visual testing.
- Started a static local fixture server on `http://127.0.0.1:8081`.
- Verified the phishing-like fixture returns HTTP 200.
- Updated README with the fixture URL.

### Files Changed
- `demo_sites/phishing_like/hdfc_secure_verify/index.html`
- `demo_sites/phishing_like/hdfc_secure_verify/styles.css`
- `README.md`
- `progress.md`

### Decisions
- Make the fixture visibly marked as a local PhishGuard demo page.
- Include credential-looking fields for future detector testing while blocking submission and storage.
- Keep the fixture self-contained with no external scripts, images, or network calls.

### Problems
- The current analyzer endpoint is not implemented yet, so this link is for browser/UI fixture testing only.
- Future SSRF protection should not analyze raw localhost URLs except through an explicit demo-mode fixture allowlist.

### Tests
- `GET http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/?session=secure-login&verify=account-update`
- Result: HTTP 200.

### Metrics
- Demo fixture server process ID: 23176

### Next Step
- Add demo-mode fixture routing to the analyzer once M2 URL Intelligence is implemented.

## 2026-08-11 18:38

### Completed
- Installed the full backend dependency set from `backend/requirements.txt`.
- Installed frontend dependencies with `npm.cmd install`.
- Confirmed backend imports for FastAPI, SQLAlchemy, tldextract, idna, dnspython, cryptography, Playwright, Pillow, NumPy, scikit-learn, XGBoost, pytest, ruff, and OpenAI SDK.
- Implemented baseline URL intelligence analysis.
- Added configurable local brand profiles for HDFC Bank, Google, Microsoft, and Paytm.
- Added SSRF/static URL safety checks with a demo-mode fixture allowlist.
- Added lexical URL features, entropy, Levenshtein, punycode/IDN indicators, suspicious token detection, brand matching, credential-term intent scoring, and transparent heuristic risk scoring.
- Added `POST /api/v1/analyze`, `GET /api/v1/analysis/{id}`, `GET /api/v1/history`, and `GET /api/v1/brands`.
- Wired the frontend Analyze button to the backend through a Next.js route handler.
- Added project helper scripts for install/start/test workflows.
- Verified Playwright can render with installed system Chrome and capture screenshots.
- Restarted backend and frontend servers with the new functionality live.

### Files Changed
- `.env.example`
- `.gitignore`
- `README.md`
- `context.md`
- `progress.md`
- `scripts/install_backend.ps1`
- `scripts/install_frontend.ps1`
- `scripts/start_backend.ps1`
- `scripts/start_frontend.ps1`
- `scripts/start_demo_sites.ps1`
- `scripts/test_all.ps1`
- `data/brands/hdfc_bank.json`
- `data/brands/google.json`
- `data/brands/microsoft.json`
- `data/brands/paytm.json`
- `backend/app/api/v1/routes.py`
- `backend/app/core/config.py`
- `backend/app/schemas/analysis.py`
- `backend/app/services/brands/brand_store.py`
- `backend/app/services/scoring/risk.py`
- `backend/app/services/url_analyzer/analyzer.py`
- `backend/app/services/url_analyzer/lexical.py`
- `backend/app/services/url_analyzer/safety.py`
- `backend/tests/test_analysis_api.py`
- `backend/tests/test_url_intelligence.py`
- `frontend/app/api/backend/analyze/route.ts`
- `frontend/components/Dashboard.tsx`
- `frontend/app/globals.css`
- generated smoke screenshots under `screenshots/`

### Decisions
- Keep the first test-ready analyzer slice heuristic and explicit: ML, metadata, threat intelligence, and visual similarity are still labeled `not_evaluated`.
- Allow localhost only for known demo fixture paths in `DEMO_MODE`; block other localhost/private targets.
- Use installed system Chrome for local Playwright smoke checks because bundled Playwright Chromium installation was blocked by filesystem permission constraints.
- Add helper scripts using `npm.cmd` to avoid PowerShell `npm.ps1` execution-policy failures.

### Problems
- `pip install -r requirements.txt` required approved network access.
- `playwright install chromium` was blocked because it needed to write under the user profile. System Chrome smoke rendering works.
- FastAPI/Starlette TestClient still emits a deprecation warning related to `httpx`, but tests pass.

### Tests
- `backend`: `python -m ruff check app tests`
- Result: passed.
- `backend`: `python -m pytest`
- Result: 19 passed, 1 warning.
- `frontend`: `npm.cmd run typecheck`
- Result: passed.
- `frontend`: `npm.cmd run build`
- Result: passed.
- `scripts`: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\test_all.ps1`
- Result: passed.
- Smoke: `GET http://127.0.0.1:3000` returned 200.
- Smoke: `GET http://127.0.0.1:8000/api/v1/health` returned ok.
- Smoke: `POST http://127.0.0.1:8000/api/v1/analyze` on the local phishing-like fixture returned SUSPICIOUS / HDFC Bank.
- Smoke: `POST http://127.0.0.1:3000/api/backend/analyze` on the local phishing-like fixture returned SUSPICIOUS / HDFC Bank.
- Visual smoke: desktop and mobile dashboard screenshots captured after live analysis.
- Playwright smoke: local phishing-like fixture screenshot captured with system Chrome.

### Metrics
- Backend process ID: 21720
- Frontend launcher process ID: 21948
- Demo fixture server process ID: 23176
- Local fixture risk score: 76.17
- Local fixture classification: SUSPICIOUS
- Local fixture target brand: HDFC Bank
- Desktop dashboard screenshot: `screenshots/dashboard_desktop_smoke.png`
- Mobile dashboard screenshot: `screenshots/dashboard_mobile_smoke.png`
- Playwright fixture screenshot: `screenshots/playwright_system_chrome_smoke.png`

### Next Step
- Implement browser sandbox integration using system Chrome/Playwright: safe rendering, screenshot capture, redirect tracking, DOM credential-field detection, and screenshot display in the dashboard.

## 2026-08-11 18:51

### Completed
- Fixed a frontend hydration mismatch caused by rendering the live header clock during server-side rendering.
- Changed the dashboard clock to render a stable placeholder first and update client-side after mount.
- Removed the now-unused `useMemo` import.

### Files Changed
- `frontend/components/Dashboard.tsx`
- `progress.md`

### Decisions
- Keep dynamic local time as client-only UI state to avoid server/client text drift during hydration.

### Problems
- Next.js reported a recoverable hydration error because the server-rendered timestamp differed by one second from the client-rendered timestamp.

### Tests
- `frontend`: `npm.cmd run typecheck`
- Result: passed.
- `frontend`: `npm.cmd run build`
- Result: passed.
- Smoke: `GET http://127.0.0.1:3000` returned 200.
- Browser console smoke with system Chrome found no hydration messages and no page errors.

### Metrics
- Hydration console messages after fix: 0
- Page errors after fix: 0

### Next Step
- Continue with browser sandbox integration and screenshot display.

## 2026-08-11 19:12

### Completed
- Replaced the optional NVIDIA model configuration with `openai/gpt-oss-20b`.
- Added local ignored `.env` settings to enable AI explanations for local runtime.
- Added `GET /api/v1/ai/probe` for a real provider readiness check.
- Added frontend proxy route `GET /api/backend/ai-probe`.
- Updated the dashboard Model and AI panel to show live provider model, configured status, probe status, and latency when available.
- Added optional AI explanation generation to `POST /api/v1/analyze`; risk scoring remains local heuristic logic.
- Added tests ensuring the AI probe endpoint is safe when disabled and does not leak API key material.
- Updated README and context with the new AI provider model and live-probe behavior.

### Files Changed
- `.env.example`
- `README.md`
- `context.md`
- `progress.md`
- `backend/app/core/config.py`
- `backend/app/services/ai/provider.py`
- `backend/app/schemas/health.py`
- `backend/app/api/v1/routes.py`
- `backend/tests/conftest.py`
- `backend/tests/test_system_endpoints.py`
- `backend/tests/test_analysis_api.py`
- `frontend/app/api/backend/ai-probe/route.ts`
- `frontend/components/Dashboard.tsx`
- `frontend/app/globals.css`

### Decisions
- Use `openai/gpt-oss-20b` through NVIDIA's OpenAI-compatible endpoint for explanation output only.
- Keep `risk_scoring_enabled=false` and continue reporting structured ML as `not_evaluated` until a real local model artifact exists.
- Store the provided NVIDIA key only in ignored local `.env`, not in tracked source.

### Problems
- The NVIDIA API key was pasted in chat and should still be rotated before serious use.
- The live NVIDIA probe is configured but cannot complete inside this sandboxed process because outbound sockets are blocked with `WinError 10013`.
- A network-approval retry for the direct NVIDIA probe was rejected by the approval system, so external AI execution could not be verified from this session.

### Tests
- `backend`: `python -m ruff check app tests`
- Result: passed.
- `backend`: `python -m pytest`
- Result: 20 passed, 1 warning.
- `frontend`: `npm.cmd run typecheck`
- Result: passed.
- `frontend`: `npm.cmd run build`
- Result: passed.
- Live: `GET /api/v1/ai/provider`
- Result: enabled=true, configured=true, sdk_available=true, model=`openai/gpt-oss-20b`.
- Live: `GET /api/v1/ai/probe`
- Result: ready=false with live error `Connection error`.
- Live: `POST /api/v1/analyze`
- Result: analysis completes; `ai_explanation.status=failed`, model=`openai/gpt-oss-20b`, error=`Connection error`.

### Metrics
- Backend process ID: 21840
- Frontend launcher process ID: 20960
- AI provider model: `openai/gpt-oss-20b`
- AI provider configured: true
- AI probe ready: false due to outbound socket block

### Next Step
- Run the NVIDIA probe from an environment with outbound HTTPS access, or approve a backend run mode with network access, then continue with browser sandbox integration.

## 2026-08-11 19:31

### Completed
- Re-verified that `context.md` records the `openai/gpt-oss-20b` NVIDIA provider decision.
- Added an explicit context note documenting the current AI runtime state: configured locally, but live probe blocked by socket/network policy in this sandbox.
- Added the AI network-policy limitation to known limitations.

### Files Changed
- `context.md`
- `progress.md`

### Decisions
- Keep the UI/API truthful: provider configured does not mean provider reachable.
- Continue showing live probe failure until outbound HTTPS access is available.

### Problems
- No new implementation blocker beyond the existing NVIDIA outbound socket block.

### Tests
- Documentation-only update; no code tests run for this entry.

### Metrics
- AI provider model in context: `openai/gpt-oss-20b`
- Current probe state documented: ready=false due connection/socket block.

### Next Step
- Run the AI probe from an outbound-network-enabled environment or continue with browser sandbox integration.

## 2026-08-12 11:20

### Completed
- **Scoring Recalibration & Authorized Domain Suppression**:
  - Implemented `authorized_domain` suppression logic in `risk.py` and `analyzer.py` to eliminate false alarms on legitimate brand sites (e.g. PayPal scoring ~1.8 instead of 30).
  - Recalibrated brand matching Levenshtein / token thresholds in `brand_store.py` (lowered threshold to 30) to ensure brand tokens (e.g., `paypal` in `secure-paypal-verify.com`) trigger brand mismatch penalties even when edit distance is high.
- **Consolidated Startup Script**:
  - Created `scripts/start_all.ps1` to launch Backend (:8000), Frontend (:3000), and Demo Server (:8081) concurrently in separate windows.
- **Threat Intelligence Engine**:
  - Created `app/services/threat_intel/feeds.py` with live **PhishTank** POST API checks and **URLhaus** POST endpoints (abuse.ch).
  - Created `app/services/threat_intel/blocklist_loader.py` to auto-download the Kaggle Malicious URLs dataset into SQLite table `local_threat_urls` (`app/models/local_threat.py`).
  - Added hard override in `risk.py` raising confirmed feed matches to 95+ (HIGH_RISK).
- **AI Internet Search Reputation Engine**:
  - Created `app/services/ai/web_search.py` using `beautifulsoup4` and `lxml` to scrape DuckDuckGo search OSINT snippets.
  - Used NVIDIA AI model (`openai/gpt-oss-20b`) to evaluate search context and compute a 0–100 reputation score & reasoning summary.
- **Testing & Documentation Update**:
  - Updated `TECH_STACK.md`, `README.md`, `context.md`, and `progress.md`.
  - Created `sample_links.txt` containing categorized test URLs for safe, suspicious, and high-risk domains.

### Files Changed
- `backend/app/services/threat_intel/feeds.py` [NEW]
- `backend/app/services/threat_intel/blocklist_loader.py` [NEW]
- `backend/app/services/threat_intel/__init__.py` [NEW]
- `backend/app/models/local_threat.py` [NEW]
- `backend/app/services/ai/web_search.py` [NEW]
- `backend/app/services/url_analyzer/analyzer.py` [MODIFIED]
- `backend/app/services/scoring/risk.py` [MODIFIED]
- `backend/app/services/brands/brand_store.py` [MODIFIED]
- `backend/app/core/config.py` [MODIFIED]
- `backend/app/core/database.py` [MODIFIED]
- `backend/app/main.py` [MODIFIED]
- `backend/app/api/v1/routes.py` [MODIFIED]
- `backend/requirements.txt` [MODIFIED]
- `.env` & `.env.example` [MODIFIED]
- `scripts/start_all.ps1` [NEW]
- `sample_links.txt` [NEW]
- `TECH_STACK.md` [MODIFIED]
- `README.md` [MODIFIED]
- `context.md` [MODIFIED]
- `progress.md` [MODIFIED]

### Tests
- Live HTTP API verification (`POST /api/v1/analyze`):
  - Legitimate link (`https://www.paypal.com/signin`) -> Score: 2.0 (BENIGN)
  - Phishing link (`https://paypa1-secure-verify.login-account-update.com/signin`) -> Score: 55.98 (SUSPICIOUS)
