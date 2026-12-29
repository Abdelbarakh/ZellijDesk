# Architecture and decisions

The application deliberately uses a modular monolith: easier to reproduce than microservices, while keeping classification, retrieval, storage, model generation and HTTP transport separable. The REST API is authoritative for persisted tickets and approval; browser demo is a separate, local implementation and is not a backend simulation claim.

## Components
- React + TypeScript + Vite; nginx reverse proxy for server mode.
- FastAPI + Pydantic input validation; API-key roles for employee (submit only), agent (submit/review/read), admin (also ingest). No identity-level accountability or multi-tenant support.
- Category classification by keyword voting; priority policy based on high-risk categories and urgent terms.
- Ingestion via text or PDF (50 pages, 2 MB, 50k extracted characters). Optional LlamaIndex SentenceSplitter with `CHUNKER=llamaindex` env setting; default deterministic overlapping word chunks for reproducibility.
- Hybrid relevance: 0.75 query-token overlap + 0.25 cosine vector score. Default local signed hash vectors; configured Qdrant queries use the same vectors or Ollama embeddings. Qdrant indexes chunks per request for this small pilot; production requires asynchronous indexing and document lifecycle cleanup.
- Generation is extractive unless `LLM_MODE=ollama` or `LLM_MODE=openai`. Model output is a draft, not executed.
- Security risk, suspected override or insufficient match leads to escalation. Score is not a calibrated probability. Sources are retrieved evidence, not proof every generated sentence is faithful.
- Atomic review state transition prevents simultaneous repeated approval. n8n dispatch is synchronous and best-effort, with metadata only. An interrupted dispatch can remain pending; transactional outbox/deduplication needed for production.
- PostgreSQL persists JSON payloads; SQLite supports local tests. Audit events use role names (not individual identities).

## Optional model
Set `LLM_MODE=ollama` and optionally `EMBEDDING_MODE=ollama` in .env. Set OLLAMA_MODEL and EMBEDDING_MODEL as desired. Run:
```bash
docker compose --profile llm up -d ollama
docker compose exec ollama ollama pull qwen2.5:3b
docker compose exec ollama ollama pull nomic-embed-text
docker compose --profile llm up --build -d
```
Models require memory/disk and internet to download. For cloud mode, use `LLM_MODE=openai`, `OPENAI_MODEL`, `OPENAI_API_KEY`, optional `OPENAI_BASE_URL` in private .env. Ticket text and retrieved evidence are sent to the configured provider only when cloud mode is chosen; do not use confidential data without authorization.

## Rejected alternatives
- Direct autonomous remediation: unacceptable risk for a portfolio prototype.
- LLM-only retrieval without sources: no grounded evidence trail.
- Vector-only search: exact IT terms and acronyms benefit from lexical overlap.
- Cloud-first mandatory LLM: offline baseline and reproducibility would be lost.
- ServiceNow clone: focus on independent research workflow rather than reproducing a proprietary interface.
