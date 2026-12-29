# Security policy
Research prototype only. Run locally behind the default loopback bindings. For a finding, use a private GitHub vulnerability report if available; do not publish secrets.

Threat controls: separate API keys, bounded input/PDF extraction, no model tool execution, heuristic prompt injection screening and abstention, human approval, atomic review transition, authenticated n8n event and no ticket body forwarded to n8n.

Limits: API keys are shared role credentials and not SSO; no per-user or tenant ACL, key rotation mechanism, rate limiting, encryption at rest, hardened PDF sandbox, immutable audit log, calibrated confidence or robust injection defense. Cloud LLM mode transmits ticket/source text to the configured provider. Never use private employer data or expose the demo API publicly. Change all sample secrets. Do not expose Qdrant, PostgreSQL, Ollama or n8n on public networks. Review packages and image versions before production use.
