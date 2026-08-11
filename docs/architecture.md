# PhishGuard AI - Architecture

## Purpose
PhishGuard AI is an SIH 2026 MVP for explainable phishing and brand-impersonation detection. The system accepts a URL and combines independent evidence sources to estimate risk from 0-100.

The architecture intentionally avoids production-heavy infrastructure until the core detection hypothesis is proven.

## System Boundaries
Ingest:
- A single analyst-submitted URL.

Output:
- Risk score and classification.
- Likely impersonated brand when supported by evidence.
- Independent signal groups.
- Explanation with positive and negative evidence.
- Screenshot when safe and possible.
- Timestamp, duration, and model/version metadata.

Non-goals:
- Internet-wide crawling.
- Credential submission.
- CAPTCHA bypass.
- Exploit/malware execution.
- Automatic takedown.
- Production SOC orchestration.

## Logical Components

### API Layer
Planned module: `backend/app/api/`

Responsibilities:
- Request validation.
- Rate limiting.
- Analysis lifecycle endpoints.
- History and brand reference endpoints.
- Stable response schema.

Planned endpoints:
- `POST /api/v1/analyze`
- `GET /api/v1/analysis/{id}`
- `GET /api/v1/history`
- `GET /api/v1/brands`
- `POST /api/v1/brands`
- `POST /api/v1/brands/{brand_id}/references`
- `GET /api/v1/health`
- `GET /api/v1/model/info`

### Core Configuration
Planned module: `backend/app/core/`

Responsibilities:
- Centralize settings, thresholds, weights, timeouts, filesystem paths, and feature flags.
- Keep optional integrations disabled by default.

### Persistence
Planned modules: `backend/app/models/`, `backend/app/schemas/`

SQLite stores:
- Analysis metadata.
- Signal scores.
- Screenshot path.
- Model/version metadata.
- Status and timing.

### URL Analyzer
Planned module: `backend/app/services/url_analyzer/`

Responsibilities:
- Normalize URL.
- Extract scheme, hostname, registered domain, TLD, subdomain, path, query length, URL length, hostname length.
- Count subdomains, special characters, digits, hyphens.
- Detect suspicious keywords, `@`, URL encoding, IP-hosts, punycode, and IDN/homoglyph indicators.
- Calculate Levenshtein distance, normalized edit distance, token similarity, entropy, suspicious keyword score, and domain complexity score.

### Metadata Enrichment
Planned module: `backend/app/services/metadata/`

Optional responsibilities:
- DNS records.
- IP address and ASN when available.
- SSL/TLS certificate issuer, validity, and age.
- WHOIS registration date, expiration date, registrar, nameservers, and domain age.

Failure mode:
- Return `Unavailable` or `Not evaluated`; never block the core demo.

### Browser Sandbox
Planned module: `backend/app/services/browser/`

Responsibilities:
- Enforce SSRF protection before navigation and redirects.
- Launch isolated Chromium through Playwright.
- Disable downloads.
- Apply strict timeouts and size limits.
- Capture screenshot.
- Extract safe DOM metadata, visible text, page title, redirect chain, and form information.

Hard restrictions:
- No credential entry.
- No form submission.
- No arbitrary link clicking.
- No downloaded file execution.

### Credential Detector
Planned module: `backend/app/services/credentials/`

Responsibilities:
- Detect password, username/email, OTP, card/payment, login, sign-in, and authentication fields/text.
- Return `credential_form_detected` and `credential_intention_score`.

### Visual Intelligence
Planned module: `backend/app/services/visual/`

Responsibilities:
- Load brand reference screenshots and embeddings.
- Generate embeddings using a pretrained feature extractor.
- Compare suspicious screenshot with references by cosine similarity.
- Calculate supporting visual features such as dominant color similarity and basic layout similarity.

Constraint:
- Do not claim pixel similarity proves phishing.

### Brand System
Planned module: `backend/app/services/brands/`

Responsibilities:
- Load configurable brand profiles.
- Compare suspicious domains against authorized brand domains.
- Determine likely impersonated brand only when multiple signals support it.

### Threat Intelligence
Planned module: `backend/app/services/threat_intel/`

Responsibilities:
- Check local threat dataset.
- Optionally check PhishTank/OpenPhish when configured.
- Record feed name, matched URL/domain, timestamp, feed status, and confidence/reputation if available.

### Scoring Engine
Planned module: `backend/app/services/scoring/`

Responsibilities:
- Normalize signals.
- Combine signal groups using configurable weights.
- Apply classification thresholds.
- Generate positive and negative evidence.
- Preserve source labels: HEURISTIC, ML, THREAT_INTELLIGENCE, VISUAL, METADATA.

Initial MVP weights:
- ML score: 30%
- Visual similarity: 25%
- Brand mismatch: 15%
- Credential intention: 15%
- URL/domain lexical risk: 10%
- Threat intelligence: 5%

Until real ML exists, the ML component must be reported as `Not evaluated`.

## Data Flow

```mermaid
sequenceDiagram
    participant U as Analyst
    participant F as Frontend
    participant A as FastAPI
    participant S as SSRF Guard
    participant L as URL Analyzer
    participant M as Metadata
    participant B as Browser Sandbox
    participant V as Visual Engine
    participant C as Credential Detector
    participant T as Threat Intel
    participant R as Risk Engine
    participant DB as SQLite

    U->>F: Enter URL
    F->>A: POST /api/v1/analyze
    A->>S: Validate URL and destination
    S->>L: Allowed URL
    L-->>A: Lexical features
    A->>M: Optional enrichment
    M-->>A: Metadata or unavailable
    A->>B: Safe render request
    B-->>A: Screenshot, redirects, DOM metadata
    A->>V: Compare screenshot to references
    V-->>A: Visual score and closest reference
    A->>C: Inspect DOM/form metadata
    C-->>A: Credential intention
    A->>T: Check feeds
    T-->>A: Match/no match/unavailable
    A->>R: Combine signals
    R-->>A: Score, classification, explanation
    A->>DB: Persist analysis
    A-->>F: Explainable result
```

## Deployment Shape
MVP local development:
- FastAPI backend process.
- Next.js frontend process.
- SQLite database file.
- Local screenshot directory.
- Local demo fixture pages.

Future deployment:
- Docker Compose once Dockerfiles exist.
- Postgres can replace SQLite after MVP.
- Queue workers can replace BackgroundTasks if analysis latency or concurrency requires it.

## Offline Versus External Modes
Offline demo mode:
- URL lexical analysis.
- Local brand profiles.
- Local reference screenshots/embeddings.
- Local threat dataset.
- Local fixture sites.
- Scoring and explainability.

External enrichment mode:
- Live DNS/SSL/WHOIS.
- Live website rendering.
- PhishTank/OpenPhish feeds.
- Certificate Transparency in a later phase.
