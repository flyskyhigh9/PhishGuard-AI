# PhishGuard AI - Technical Implementation Plan

## Repository State
Initial inspection on 2026-08-11 showed an empty repository containing only `.git`. No application code, documentation, dependencies, datasets, or tests existed before scaffolding.

## Implementation Phases

### Phase 0 - Repository Initialization
Status: in progress.

Deliverables:
- Project structure.
- `context.md`.
- `progress.md`.
- Baseline README.
- Architecture document.
- Technical implementation plan.
- Dependency and risk inventory.

### Phase 1 - Backend Foundation
Goal: make the backend runnable without implementing detection yet.

Deliverables:
- FastAPI app.
- Settings loader.
- SQLite connection.
- SQLAlchemy `Analysis` model.
- Pydantic schemas.
- Health endpoint.
- Model-info endpoint that honestly reports no trained model yet.
- Initial tests.
- Optional AI provider configuration/status endpoint without risk-scoring integration.

### Phase 2 - URL Intelligence and SSRF Guard
Goal: safely accept URLs and extract deterministic lexical features.

Deliverables:
- URL normalization.
- SSRF blocking for unsafe schemes, localhost, private IPs, link-local addresses, and metadata endpoints.
- Feature extraction for URL/domain complexity.
- Levenshtein, entropy, punycode, IDN/homoglyph, suspicious keyword detection.
- Unit tests.

### Phase 3 - Risk Engine Baseline
Goal: produce explainable heuristic results without fake ML.

Deliverables:
- Centralized weights and thresholds.
- Signal normalization.
- Evidence generation.
- Positive and negative evidence.
- `POST /api/v1/analyze` returning real heuristic signals and `ML: Not evaluated`.
- Persistence and history endpoints.

### Phase 4 - Demo Mode
Goal: deterministic local SIH demo.

Deliverables:
- Local benign, phishing-like, and brand-impersonation fixture pages.
- Local analysis path that does not require internet.
- Demo examples for low, suspicious, and high-risk outcomes.
- Clear labels showing fixture/demo data.

### Phase 5 - Browser Sandbox and Credential Detection
Goal: safely render pages and detect credential-taking intent.

Deliverables:
- Playwright integration.
- Safe navigation and redirect validation.
- Screenshot capture.
- DOM metadata extraction.
- Credential intention detector.
- Browser security tests.

### Phase 6 - Brand Reference and Visual Similarity
Goal: compare suspicious screenshots against known references.

Deliverables:
- Configurable brand profiles.
- Reference screenshot storage.
- Embedding generation.
- Cosine similarity.
- Brand-domain mismatch detection.
- Visual comparison UI data.

### Phase 7 - Metadata and Threat Intelligence
Goal: add optional enrichment without breaking offline demo.

Deliverables:
- DNS enrichment.
- SSL/TLS enrichment.
- WHOIS/domain age with graceful failure.
- Local threat dataset.
- Optional PhishTank/OpenPhish integration.

### Phase 8 - Frontend Dashboard
Goal: professional SOC-style UI.

Deliverables:
- URL input and analysis workflow.
- Risk score gauge.
- Evidence cards.
- Visual comparison.
- Explanation timeline.
- History page.
- Responsive design.

### Phase 9 - ML Pipeline
Goal: add learned scoring only when validated data exists.

Deliverables:
- Dataset versioning.
- Feature extraction pipeline.
- XGBoost training.
- Evaluation metrics beyond accuracy.
- Model artifact and schema.
- Honest model-info endpoint.

### Phase 10 - Evaluation and SIH Demo Polish
Goal: make the MVP demonstrable and measurable.

Deliverables:
- Safe benchmark fixtures.
- Precision, recall, F1, false positive rate, false negative rate.
- Demo script.
- Screenshots.
- Final README aligned with implemented features.

## Dependencies

### Backend Python
Planned:
- `fastapi`
- `uvicorn[standard]`
- `pydantic-settings`
- `openai`
- `sqlalchemy`
- `aiosqlite`
- `httpx`
- `python-multipart`
- `tldextract`
- `idna`
- `dnspython`
- `cryptography`
- `playwright`
- `pillow`
- `numpy`
- `scikit-learn`
- `xgboost`
- `pytest`
- `pytest-asyncio`
- `ruff`

Conditional/later:
- `torch`
- `torchvision`
- `opencv-python`
- WHOIS/RDAP library selected after testing reliability and license.

### Frontend Node
Planned:
- `next`
- `react`
- `react-dom`
- `typescript`
- `tailwindcss`
- `postcss`
- `autoprefixer`
- `lucide-react`
- `zod`
- `recharts` only if charts materially improve the dashboard.

### System Tools
Planned:
- Node.js.
- Python 3.11+.
- Playwright browser binaries.

## Dependency Risks
- Torch and torchvision are large and may slow installation.
- Playwright browser downloads require network access during setup.
- WHOIS libraries and registries can be inconsistent or rate limited.
- XGBoost requires a real labeled dataset and should not block earlier MVP phases.
- Live phishing feeds may require API keys, have usage limits, or change schemas.
- Frontend dependencies require npm registry access.

## Security Risks
- SSRF through direct hostnames, redirects, DNS rebinding, or encoded IP forms.
- Local file access through unsafe URL schemes.
- Browser automation abuse through downloads, popups, slow pages, large responses, or malicious scripts.
- False positives from visual similarity alone.
- False negatives for sites that block automation or geofence content.
- Leakage of environment variables or internal paths through API errors.
- Overclaiming model quality before evaluation.

## Dataset and Model Risks
- Public phishing datasets can be stale, duplicated, mislabeled, or license-restricted.
- Random train/test splits can leak near-duplicate campaigns.
- Benign datasets can underrepresent local Indian banking/government brands.
- Domain age and WHOIS availability vary by TLD and registrar.
- Visual references may drift as real brands redesign their sites.
- ML metrics are meaningless without a documented dataset version and split strategy.

## Offline Components
These can work without internet access after dependencies and local artifacts are present:
- URL parsing and lexical feature extraction.
- Suspicious keyword detection.
- Levenshtein and token similarity against local brand domains.
- Entropy and complexity scoring.
- Punycode and IDN checks.
- SSRF validation for literal IPs and blocked schemes.
- Local brand profile loading.
- Local demo fixture analysis.
- Local threat dataset matching.
- Risk scoring and classification.
- SQLite persistence.
- History page.
- Unit tests against fixtures.

## Components Requiring Network Access
These require network access or pre-cached data:
- DNS resolution for external domains.
- SSL/TLS certificate retrieval.
- WHOIS/RDAP/domain-age enrichment.
- Live website rendering.
- Redirect chain discovery for external sites.
- Reference screenshot capture from live legitimate brand sites.
- PhishTank/OpenPhish updates.
- npm/pip package installation.
- Playwright browser binary installation.
- Future Certificate Transparency monitoring.
- Optional NVIDIA/OpenAI-compatible AI provider calls.

## Components Requiring API Keys
Required for MVP:
- None.

Optional:
- NVIDIA API key for optional AI-assisted explanation drafting.
- PhishTank API key, if using authenticated API access.
- Commercial WHOIS/RDAP or domain intelligence providers, if selected later.
- Paid threat intelligence feeds, if added after MVP.

## Optional Components
- OpenPhish integration.
- Certificate Transparency enrichment.
- ASN enrichment.
- WHOIS/RDAP enrichment.
- Torch-based visual embeddings if installation is too heavy for the first demo.
- Recharts/charts in the frontend.
- Docker Compose execution.
- Redis/Celery queue.
- Postgres.

## Exact Next Implementation Step
Implement M1 backend foundation:
1. Create a minimal FastAPI app under `backend/app/main.py`.
2. Add configuration in `backend/app/core/config.py`.
3. Add SQLite database setup and `Analysis` model.
4. Add health and model-info endpoints.
5. Add tests proving the backend imports and health endpoint responds.
6. Update `progress.md` with the results.
