<p align="center"><img src="assets/logo.svg" width="92" alt="ZellijDesk mosaic mark"></p>
<h1 align="center">ZellijDesk</h1>
<p align="center"><strong>Ground IT support in knowledge. Keep people in control.</strong></p>
<p align="center"><a href="https://abdelbarakh.github.io/ZellijDesk/">Browser demo</a> · <a href="https://abdelbarakh.github.io/ZellijDesk/about/">Project website</a> · <a href="docs/CASE_STUDY.md">Engineering case study</a></p>

<!-- zellij-language-nav -->
**English** · [العربية](docs/README_ar.md) · [Deutsch](docs/README_de.md) · [Français](docs/README_fr.md) · [हिन्दी](docs/README_hi.md) · [Español](docs/README_es.md) · [Português (Brasil)](docs/README_pt-BR.md) · [简体中文](docs/README_zh-CN.md) · [日本語](docs/README_ja.md) · [한국어](docs/README_ko.md) · [Türkçe](docs/README_tr.md)
<!-- /zellij-language-nav -->

[![CI](https://github.com/Abdelbarakh/ZellijDesk/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdelbarakh/ZellijDesk/actions/workflows/ci.yml) ![Research preview](https://img.shields.io/badge/status-research_preview-0d9488) ![License](https://img.shields.io/badge/license-MIT-efb34d)

An independent, AI-assisted IT service desk prototype inspired by common workplace and infrastructure support workflows. Built as a **Zellij Studio** portfolio project using synthetic data, not real employer systems or tickets.

![Actual initial browser preview — dark theme](assets/screenshots/desktop-dark.jpg)

[Light theme screenshot](assets/screenshots/desktop-light.jpg) · Captured from the deployed synthetic demo.

<!-- technical-navigation:start -->
**Engineering & technical documentation:** [Engineering quality](docs/ENGINEERING.md) · [Architecture & data flow](docs/ARCHITECTURE.md) · [Inline workflow diagram](#architecture) · [Engineering case study](docs/CASE_STUDY.md) · [Security](docs/SECURITY.md) · [CI & build status](https://github.com/Abdelbarakh/ZellijDesk/actions) · [Tests & verification](#verification)
<!-- technical-navigation:end -->

<!-- platform-access:start -->
## Downloads & quick install

[![Windows: Source](docs/platform-badges/windows.svg)](#quick-start) [![Linux: Source](https://img.shields.io/badge/Linux-Source-555555?style=for-the-badge&logo=linux&logoColor=white)](#quick-start) [![macOS: Source](https://img.shields.io/badge/macOS-Source-555555?style=for-the-badge&logo=apple&logoColor=white)](#quick-start) [![Android: Browser](https://img.shields.io/badge/Android-Browser-21834F?style=for-the-badge&logo=android&logoColor=white)](https://abdelbarakh.github.io/ZellijDesk/) [![iOS: Browser](https://img.shields.io/badge/iOS-Browser-555555?style=for-the-badge&logo=apple&logoColor=white)](https://abdelbarakh.github.io/ZellijDesk/) [![Web: Open](https://img.shields.io/badge/Web-Open-165DAB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://abdelbarakh.github.io/ZellijDesk/)

- **Desktop:** [Run from source](#quick-start) with Node.js / Docker Compose; Windows, Linux and macOS are source-based targets, not published native installers. Compatibility and test coverage vary by OS.
- **Mobile / Web:** [Open the browser edition](https://abdelbarakh.github.io/ZellijDesk/) on Android, iPhone/iPad or desktop. The browser edition is not a native APK or iOS app; see the project limitations below.

![Google Play: Not listed](https://img.shields.io/badge/Google%20Play-Not%20listed-666666?style=for-the-badge&logo=googleplay&logoColor=white) ![App Store: Not listed](https://img.shields.io/badge/App%20Store-Not%20listed-666666?style=for-the-badge&logo=appstore&logoColor=white)

No verified store listing is linked. Store badges indicate availability status, not download buttons.
<!-- platform-access:end -->

## What it does
- Classifies incoming tickets and derives rule-based priority.
- Retrieves relevant knowledge chunks, shows source IDs and a retrieval match heuristic.
- Produces extractive drafts by default; optional Ollama or OpenAI-compatible generation.
- Escalates high-risk, low-evidence and suspected instruction-override requests.
- Requires a human agent to approve any draft before sending a metadata-only n8n event.
- Ingests text and bounded PDF documents through admin-only endpoints.
- Tracks ticket states, review decisions, webhook results and actual queue metrics.
- Provides responsive dark/light React UI, offline browser demo, REST API and Docker stack.

| Mode | Retrieval | Answers | Storage / automation |
|---|---|---|---|
| Static demo (Pages) | Browser lexical score | Extractive only | In-memory session; no outgoing webhook |
| Local API | Lexical + hash-vector similarity | Extractive by default | SQLite; webhook optional |
| Docker API | Qdrant vector search + lexical | Extractive or configured LLM | PostgreSQL, optional n8n, optional Ollama |

## Quick start
### Browser demo locally
Requires Node 22+.
```bash
cd frontend
npm ci
npm run dev
```

### Integrated Docker stack
Requires Docker Compose v2.
```bash
cp .env.example .env
# Replace every sample secret with a distinct strong random value.
# Use URL-safe characters for the DB password; never commit .env.
docker compose up --build -d
```
Open http://localhost:8080, choose **Connection settings**, enter the agent or admin key and click **Connect backend**. The API docs are at http://localhost:8000/docs. Employee keys can submit tickets via REST but cannot list or approve them. Initial knowledge is synthetic; the backend queue starts empty.

For n8n integration, follow [workflow setup](n8n/README.md). For optional LLM and embedding setup see [architecture](docs/ARCHITECTURE.md).

### Run backend without Docker
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export AGENT_API_KEY="replace-with-a-distinct-random-key"
export ADMIN_API_KEY="replace-with-a-distinct-random-admin-key"
uvicorn backend.main:app --reload
```
In another terminal start Vite; its development proxy forwards /api to port 8000.

## Architecture
```mermaid
flowchart TD
    UI[React service desk] --> API[FastAPI gateway / RBAC]
    API --> Classify[Rules: category and priority]
    API --> KB[Document ingestion / chunking]
    Classify --> Search[Hybrid retrieval]
    KB --> DB[(PostgreSQL / SQLite)]
    DB --> Search
    Search <--> Q[(Qdrant or local hash vectors)]
    Search --> Gate{Evidence and risk gate}
    Gate -->|Low evidence / high risk| Human[Human escalation]
    Gate -->|Eligible| LLM[Extractive / Ollama / cloud LLM]
    LLM --> Review[Human approval]
    Review --> N8N[n8n authenticated webhook]
    N8N --> Audit[Receipt / audit trail]
    Human --> Audit
    API --> DB
    Audit --> DB
```

```text
backend/       FastAPI, retrieval, model adapter, storage, evaluation
frontend/      React / TypeScript implementation and offline demo
data/          Synthetic knowledge and labeled evaluation questions
n8n/           Importable authenticated webhook workflow
tests/         Backend and security behavior tests
scripts/       Browser smoke test
assets/        Original logo and screenshots when available
docs/          Engineering case study, architecture, security, evaluation
.github/       CI and Pages deployment workflows
```

## Verification
```bash
python -m unittest discover -s tests -v
python -m backend.evaluate
cd frontend && npm ci && npm run build
```
Browser smoke: build frontend then install Playwright Chromium and run `python scripts/browser_smoke.py` from the root. See [evaluation results](docs/evaluation-results.json) and [methodology](docs/ENGINEERING.md). Results are on a small, deliberately synthetic 30-question benchmark, **not** evidence of production accuracy or LLM generation quality.

## Documentation
[Case study](docs/CASE_STUDY.md) · [Architecture](docs/ARCHITECTURE.md) · [Engineering](docs/ENGINEERING.md) · [Security](SECURITY.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

This is a research preview, not production-ready ITSM. No live corporate systems, SSO, tenant isolation, actual mail notifications, or autonomous remediation. The Docker integrations require local validation and configuration. MIT license.
