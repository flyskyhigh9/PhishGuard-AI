# PhishGuard AI - Project Context

## 1. Project Identity
- Project: PhishGuard-AI
- Event: Smart India Hackathon 2026
- Problem ID: SIH1454
- Team: Quantum Spark
- Theme: Blockchain & Cybersecurity
- Category: Software
- MVP purpose: SIH evaluation and demonstration, not production deployment.

## 2. Problem Statement
Build an intelligent system using AI/ML to detect phishing domains that imitate the look and feel of genuine websites. The MVP accepts a URL and returns an explainable phishing risk estimate, suspected impersonated brand when detectable, independent evidence signals, screenshot evidence when safe, analysis timing, and model/version metadata.

The system must clearly distinguish known threat-intelligence matches, heuristic detections, ML predictions, visual similarity, and metadata evidence. It must not pretend to be a production-grade national cybersecurity platform.

## 3. Strategic Objective
Traditional phishing defenses often depend on reactive blacklists. PhishGuard AI is designed to evaluate suspicious or previously unseen domains proactively by combining independent signals:

- address and metadata intelligence
- visual similarity against known legitimate brand references
- credential-taking intention
- threat-intelligence enrichment
- structured ML where validated labeled data exists
- optional AI-assisted explanation drafting when configured
- transparent risk scoring and explanation

The SIH hypothesis is that visual brand similarity plus credential-taking intention plus domain mismatch is stronger and more explainable than a blacklist-only detector.

## 4. Current Architecture
Current status: backend foundation, frontend dashboard, local demo fixture, URL-intelligence heuristic analyzer, brand Authorized-Domain suppression, live Threat Intelligence feeds (PhishTank, URLhaus, Kaggle local blocklist), and AI Web Search Reputation Engine (DuckDuckGo OSINT + NVIDIA AI reasoning) are runnable and integrated. Browser rendering, visual similarity, metadata enrichment, and trained ML are not implemented yet.

Layer 1 - Address & Metadata Intelligence:
- Normalize and validate URLs.
- Extract lexical URL/domain features.
- Detect suspicious keywords, punycode, IDN/homoglyph indicators, IP hosts, excessive path depth, entropy, and domain similarity to known brands.
- **Authorized Domain Suppression**: Suppresses false positives for genuine brand pages on official brand domains (e.g., paypal.com, amazon.com).
- **Threat Intelligence Feeds**: Live PhishTank lookups, URLhaus checks (abuse.ch), and in-process SQLite lookup against the Kaggle Malicious URLs dataset (`local_threat_urls`). Confirmed hits hard-elevate risk score to 95+.
- **AI Web Search Reputation Engine**: Scrapes search engine OSINT snippets (DuckDuckGo HTML via `beautifulsoup4`) and uses NVIDIA AI model (`openai/gpt-oss-20b`) reasoning to assess domain reputation and assign a 0–100 score.
- Enrich with DNS, SSL/TLS, WHOIS/domain age, ASN, and redirect data when available.
- Continue operating when enrichment fails.

Layer 2 - Visual AI:
- Safely render pages with Playwright under strict SSRF and browser restrictions.
- Capture screenshots when safe and technically possible.
- Extract limited DOM metadata, page title, visible text, redirect chain, forms, credential fields, and payment/OTP intent.
- Use pretrained vision embeddings for reference-brand similarity. Do not train a large vision model from scratch for MVP.

Layer 3 - Risk Scoring:
- Combine ML probability, visual similarity, brand mismatch, credential intention, lexical risk, metadata evidence, and threat intelligence.
- Centralize weights and thresholds in configuration.
- Return calibrated scores from 0-100 with classification:
  - 0-49: BENIGN
  - 50-84: SUSPICIOUS
  - 85-100: HIGH-RISK PHISHING

```mermaid
flowchart TD
    A["Submitted URL"] --> B["URL validation and SSRF guard"]
    B --> C["Address and lexical analyzer"]
    B --> D["Optional metadata enrichment"]
    B --> E["Safe browser renderer"]
    E --> F["Screenshot and DOM metadata"]
    F --> G["Credential intention detector"]
    F --> H["Visual similarity engine"]
    I["Brand reference database"] --> C
    I --> H
    J["Local and optional threat feeds"] --> K["Threat intelligence"]
    C --> L["Feature vector"]
    D --> L
    G --> L
    H --> L
    K --> L
    L --> M["ML inference when model is available"]
    L --> N["Transparent risk scoring"]
    M --> N
    N --> O["Persisted analysis result"]
    O --> P["API response and dashboard"]
```

## 5. Technical Decisions
| Area | Chosen Technology | Reason | Alternatives Rejected | Current Status |
| --- | --- | --- | --- | --- |
| Backend API | Python + FastAPI | Fast iteration, strong validation, easy ML integration | Django, Flask-only service | Foundation implemented |
| Persistence | SQLite + SQLAlchemy | Simple local MVP persistence without external infrastructure | Postgres, MongoDB | Foundation implemented |
| Frontend | Next.js + TypeScript + CSS | Professional dashboard, typed API integration, quick SIH demo UI | Plain HTML, heavy UI frameworks | Foundation dashboard implemented |
| Background work | FastAPI BackgroundTasks | Enough for early MVP analysis jobs | Redis/Celery, queues | Planned |
| Browser rendering | Playwright Chromium | Deterministic screenshots and DOM extraction with safety controls | Selenium, uncontrolled browser automation | Planned |
| Visual model | Pretrained ResNet/EfficientNet embeddings | Good MVP baseline without training a custom vision model | Training a large custom vision model | Planned |
| Structured ML | XGBoost only with validated labels | Strong tabular baseline with explainable feature importance | Fake labels, black-box claims | Planned |
| Threat intelligence | Local dataset first, optional PhishTank/OpenPhish | Keeps core demo working offline while allowing enrichment | Mandatory paid APIs | Planned |
| Demo mode | Local fixture sites | Deterministic judge demo without internet dependency | Live malicious sites | Planned |
| Deployment | Local dev first, optional Docker later | Avoid infrastructure overhead before MVP works | Kubernetes, microservice sprawl | Planned |
| Optional AI provider | NVIDIA OpenAI-compatible API with `openai/gpt-oss-20b` | Allows assisted explanation drafting without making LLMs the detector | Mandatory LLM scoring, hardcoded API keys | Provider configuration, status endpoint, probe endpoint, and optional explanation path implemented |
| URL intelligence | Deterministic Python services | Provides testable lexical, brand, SSRF, and explainability signals before browser/ML work | Fake ML scores, blacklist-only MVP | Implemented baseline |

Current AI provider runtime note:
- The backend is configured for NVIDIA `openai/gpt-oss-20b` through the OpenAI-compatible SDK.
- The provider status endpoint reports enabled/configured/SDK available when local `.env` contains a key.
- The live probe currently fails inside this sandbox with a socket permission error (`WinError 10013` / connection error), so the UI must show that real failure rather than a fake AI-ready state.
- This provider remains explanation-only. It must not influence phishing risk scoring.

## 6. ML Design
Current status: not implemented.

Planned datasets:
- Public phishing and benign URL datasets with clear licensing.
- Local safe fixtures for deterministic tests.
- Brand reference screenshots generated from legitimate sites or curated assets where permitted.

Planned features:
- URL/domain lexical features: length, entropy, digits, hyphens, special characters, subdomain count, suspicious tokens, punycode, homoglyph/IDN indicators, IP-host flag.
- Brand similarity features: Levenshtein distance, normalized edit distance, token overlap, authorized-domain mismatch.
- Metadata features: domain age, SSL validity, certificate age, DNS availability, redirect count.
- Page intent features: password fields, username/email inputs, OTP/payment fields, login terminology.
- Visual features: embedding cosine similarity, dominant color similarity, basic structural similarity.
- Threat features: local feed match, optional external feed match.

Training methodology:
- Use a reproducible pipeline under `ml/`.
- Split into train/validation/test sets.
- Avoid leakage between near-duplicate domains where possible by grouping by domain family.
- Report precision, recall, F1, ROC-AUC, confusion matrix, false positive rate, and false negative rate.
- Save model artifact, feature schema, training metadata, dataset version, and timestamp.

Limitations:
- No ML score should be reported until a real model artifact exists.
- XGBoost must not be trained on invented labels.
- Accuracy alone is not meaningful enough for cybersecurity evaluation.
- The optional NVIDIA LLM provider is not a phishing classifier and must not be used to create risk scores.

## 7. Brand Reference System
Current status: initial JSON profiles are populated for HDFC Bank, Google, Microsoft, and Paytm.

Initial configurable brand profiles:
- SBI
- HDFC Bank
- ICICI Bank
- Axis Bank
- Paytm
- Google
- Microsoft
- Amazon
- Indian Government
- Generic login

Each brand profile should contain:
- brand_id
- display_name
- legitimate_domains
- reference_urls
- screenshot references
- embedding artifact references
- optional logo image
- keywords
- aliases

Reference update process:
1. Add or update a brand profile in `data/brands/`.
2. Capture or provide reference screenshots in `data/references/`.
3. Generate embeddings through the visual pipeline.
4. Store artifact metadata and model version.
5. Re-run brand matching tests.

## 8. Security Model
Treat every submitted URL as untrusted.

Required controls:
- URL scheme allowlist: `http` and `https` only.
- Reject `file:`, `javascript:`, `data:`, and other unsafe schemes.
- Block localhost, loopback, private IPv4, private IPv6, link-local ranges, and cloud metadata endpoints.
- Resolve DNS before browser navigation and validate resolved IPs.
- Validate redirects before following them.
- Enforce navigation timeout, response size limits, screenshot limits, and request size limits.
- Disable downloads.
- Do not submit forms, type credentials, click arbitrary links, execute files, or run shell commands from user input.
- Do not expose environment variables through the API.
- Use structured logging and rate limiting on the analysis endpoint.

Threat model:
- The analyzer could be abused as an SSRF tool.
- Submitted pages may attempt drive-by downloads, excessive resource loading, fingerprinting, or browser escapes.
- User-provided URLs may be malformed, encoded, deceptive, or intentionally slow.
- Phishing pages may block automation or return different content by region/user agent.

## 9. Current MVP Scope
In scope:
- Repository structure and project documentation.
- Runnable backend foundation.
- Runnable frontend foundation dashboard.
- URL intelligence analysis endpoint.
- Safe local phishing-like fixture.
- URL validation and SSRF protection.
- Lexical URL/domain feature extraction.
- Optional metadata enrichment with graceful failure.
- Safe screenshot capture.
- DOM credential-intention detection.
- Configurable brand reference profiles.
- Visual similarity baseline.
- Transparent scoring engine with configurable weights.
- API endpoints for analysis, history, brands, health, and model info.
- SQLite persistence.
- Professional cybersecurity dashboard.
- Deterministic demo mode using local fixtures.
- Unit and integration tests for core security and scoring paths.

Out of scope for MVP:
- Proxy rotation.
- CAPTCHA bypass.
- Credential submission.
- Exploit or malware execution.
- Autonomous internet-wide crawling.
- Automatic takedown requests.
- Browser extension.
- Kubernetes.
- Blockchain features.
- Mandatory LLM dependence.
- Production SOC integrations.
- CT streaming and newly registered domain monitoring.

## 10. Known Limitations
- Visual similarity can create false positives.
- Some websites block automated rendering.
- WHOIS/domain-age data may be unavailable, rate limited, or inconsistent.
- Dynamic websites may render differently by time, geography, cookies, or bot detection.
- Brand reference coverage will initially be limited.
- ML performance depends on dataset quality and leakage control.
- External threat feeds may be stale, unavailable, or require API keys.
- A valid SSL certificate does not prove a site is benign.
- A missing threat-feed match does not prove a site is safe.
- The MVP is an analytical estimate, not proof of malicious intent.
- The configured NVIDIA LLM provider may be blocked by local network policy even when the SDK and API key are configured.

## 11. Research References
References to maintain and verify during implementation:
- Official SIH1454 problem statement: "Intelligent system using AI/ML to detect phishing domains which imitate the look and feel of genuine websites."
- PhishIntention: research direction combining brand intention and credential-taking intention.
- PhishVLM / PhishLLM: visual-language approaches for phishing understanding.
- Public phishing URL/domain datasets with clear licenses.
- PhishTank API and downloadable phishing database.
- OpenPhish feed documentation.
- Certificate Transparency logs and CT monitoring concepts.
- Browser isolation and SSRF prevention guidance from OWASP and cloud-provider metadata protections.

## 12. Architecture Diagram
The authoritative MVP architecture diagram is maintained in section 4 above and should be updated whenever a major architecture decision changes.
