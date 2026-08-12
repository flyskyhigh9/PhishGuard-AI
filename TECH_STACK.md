# Tech Stack Description - PhishGuard AI

This document provides a comprehensive overview of the technology stack, components, and project structure used in the PhishGuard AI MVP.

---

## 1. Frontend Technology Stack

The frontend is a modern, responsive web application designed as a security analyst console for investigating phishing domains.

*   **Framework:** **Next.js** (App Router architecture)
*   **Language:** **TypeScript** for type safety and clean component signatures.
*   **Styling:** **Tailwind CSS** for rich, dark-mode-first aesthetic layouts.
*   **Icons:** **Lucide React** for dynamic interface iconography.
*   **API Proxies:** Next.js **Route Handlers** (e.g., `/app/api/backend/*`) act as API proxies routing queries to the backend. This prevents CORS issues and protects environment credentials in transit.
*   **Environment Config:** `.env` and `.env.local` to specify environment-specific variables like `BACKEND_API_URL`.

---

## 2. Backend Technology Stack

The backend is an asynchronous Python service that manages phishing analysis logic, heuristics engines, database persistence, and API endpoints.

*   **Runtime:** **Python 3.10+** (managed via virtual environment `.venv`).
*   **Web Framework:** **FastAPI** for high-performance, asynchronous REST APIs with auto-generated OpenAPI/Swagger documentation.
*   **Web Server:** **Uvicorn** (ASGI server) supporting hot-reloading for development.
*   **Database & ORM:** **SQLite** database (`phishguard.db`) mapped via **SQLAlchemy** (asynchronous operations facilitated by **aiosqlite**). Includes `analyses` history table and `local_threat_urls` Kaggle blocklist table.
*   **Data Validation:** **Pydantic** & **Pydantic Settings** for environment-based configuration management.
*   **Heuristic & Threat Intel Engine:**
    *   `tldextract` for accurate domain/TLD extraction.
    *   Levenshtein distance & brand token tokenizers for lexical brand similarity matching.
    *   **PhishTank API** integration for live crowd-sourced phishing lookups.
    *   **URLhaus API** integration (abuse.ch) for real-time malware URL and host checks.
    *   **Local Kaggle Blocklist**: SQLite-backed dataset loader for offline threat intelligence.
*   **AI Web Search Reputation Engine:**
    *   `beautifulsoup4` & `lxml` for extracting search engine OSINT snippets (DuckDuckGo HTML).
    *   NVIDIA AI Provider (`openai/gpt-oss-20b`) for evaluating OSINT reputation context and outputting calibrated risk scores & reasoning summaries.
*   **Testing & Quality Assurance:** **Pytest**, **Pytest-asyncio**, and **Ruff** (for linting and formatting).

---

## 3. Demo Sites Sandbox

To simulate phishing sites safely for testing:
*   **Static Host:** **Python `http.server`** runs on port `8081` binding strictly to `127.0.0.1`.
*   **Directory:** Serves mock files (HTML, CSS) inside the `demo_sites/` directory representing phishing and benign pages.

---

## 4. Project Directory Structure

```text
SIH/
├── backend/               # FastAPI Backend Service
│   ├── app/               # Application source code
│   │   ├── api/           # API routes (v1 endpoints)
│   │   ├── core/          # App settings & database initialization
│   │   ├── models/        # Database models (SQLite schemas)
│   │   ├── schemas/       # Pydantic serialization schemas
│   │   └── services/      # Business logic (URL analysis, brand stores, scoring)
│   ├── tests/             # Pytest backend tests
│   └── requirements.txt   # Python dependencies
│
├── frontend/              # Next.js Frontend Console
│   ├── app/               # App Router pages and proxy routes
│   ├── components/        # React components (Console, UI, Cards)
│   ├── public/            # Static assets
│   └── package.json       # Node dependencies
│
├── demo_sites/            # Local sandboxed phishing & benign mockup pages
├── data/                  # Static dataset references (brand configuration profiles)
├── docs/                  # Architecture & implementation guides
└── scripts/               # PowerShell automation scripts for installing & running services
```

---

## 5. Development Launch Guide

Below are the commands used to run the stack locally:

### Consolidated Full-Stack Launch (Recommended)
Launches Backend, Frontend, and Demo Server simultaneously in separate windows:
```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_all.ps1
```

### Individual Services

#### Frontend (Port 3000)
```powershell
cd frontend
npm run dev
```

#### Backend (Port 8000)
```powershell
cd backend
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### Mock Phishing/Demo Sites (Port 8081)
```powershell
python -m http.server 8081 --bind 127.0.0.1 --directory demo_sites
```
