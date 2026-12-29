# ZellijDesk — AI-assisted IT services

## Problem
IT support teams receive repetitive tickets and must search runbooks, categorize requests and decide when to escalate. Generic chatbots can provide unsupported advice or perform changes without authorization.

## Requirements
A prototype must classify requests, retrieve cited IT knowledge, draft relevant responses, abstain when evidence is insufficient, support human review and safely demonstrate workflow automation. It must remain usable without a paid LLM and allow evaluation.

## Solution
See [architecture](ARCHITECTURE.md) and the [interactive preview](https://abdelbarakh.github.io/ZellijDesk/). The browser demo runs independently; the backend connects to PostgreSQL, Qdrant, optional LLM and n8n through Docker Compose. Review is a deliberate boundary between draft and dispatch.

```mermaid
flowchart LR
 Ticket --> Triage --> Retrieval --> Risk{Risk / evidence}
 Risk -->|Eligible| Draft --> Approval --> Workflow[n8n receipt]
 Risk -->|High risk or insufficient| Escalation
 Approval --> Audit
 Escalation --> Audit
```

## Contributions and provenance
Independent Zellij Studio project. The project direction and use case were selected by the portfolio owner; initial implementation and documentation were generated with AI assistance. The source and test results can be inspected and reproduced. Do not equate this with deployment at a previous employer.

## Engineering decisions
- Source evidence displayed beside resolution draft; no unreviewed output execution.
- Dual-mode deployment: zero-key static preview and locally configurable server.
- Lexical and vector retrieval to preserve exact terminology and allow semantic upgrade.
- API role boundaries, bounded ingestion, simple injection screening, atomic state transition and limited webhook metadata.
- SQLite + extractive baseline for reliable local tests; configurable PostgreSQL/Qdrant/LLM for integration work.

## Results and limitations
Backend unit/API tests and frontend compilation were executed. See [engineering notes](ENGINEERING.md) and [evaluation results](evaluation-results.json) for exact evidence. The 30 hand-authored questions derived from 10 synthetic documents are a sanity check with lexical overlap, not an independent field benchmark. No verified time savings, real customer outcomes or production reliability claims. Real LLM factuality, hallucination rate, Docker integrations and security hardening require further evaluation.

## Links
[Repository](https://github.com/Abdelbarakh/ZellijDesk) · [Demo](https://abdelbarakh.github.io/ZellijDesk/) · [Architecture](ARCHITECTURE.md) · [Security](../SECURITY.md)
