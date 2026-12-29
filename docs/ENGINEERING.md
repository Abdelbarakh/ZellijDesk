# Engineering checks and evaluation

Run `python -m unittest discover -s tests -v`, `python -m backend.evaluate` and `cd frontend && npm ci && npm run build`.

The offline evaluation uses 30 manually written queries, 10 synthetic runbooks, rule-based labels and known relevant document IDs. Macro F1 averages class F1 without support weighting; recall@3 is the proportion where expected source is in the first three chunks. Top-1 accuracy measures first chunk source. Mean latency covers local analysis only. The measured result is in [evaluation-results.json](evaluation-results.json).

The corpus is small and intentionally aligned with the rules; it is **not independent**, not a comparison to commercial systems, not a model quality measure and not representative of actual IT tickets. The test set contains three security questions and one widespread outage. Human escalation is evaluated in API tests for unknown and injection-pattern requests. A future benchmark should use blind labeled questions, multilingual inputs, ambiguity, contradictory sources, varied runbooks and a larger corpus; assess answer correctness and evidence faithfulness with independent reviewers.

## Verification scope
- Local Python tests: 7 passed using SQLite and local extractive mode; mocked webhook tests verify gating and metadata.
- React TypeScript production build: passed.
- Browser smoke runs in GitHub Actions for ticket create/review, ingestion, navigation, themes and mobile overflow. Initial GitHub Actions CI run 52530414704 completed successfully; local Chromium unavailable.
- Postgres/Qdrant/Ollama/n8n runtime integration not executed locally (Docker unavailable in build environment).
- LLM answer accuracy and hallucination rate not measured. CI workflow runs independent reproducible checks.
