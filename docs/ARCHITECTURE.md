# Architecture

React/TypeScript communicates with FastAPI over HTTP. FastAPI validates input, invokes the ML inference services, calculates risk, persists analyzed events, invokes rule-based correlation and exposes stored results. The deterministic investigation engine consumes stored incident evidence. No LLM is required for core functionality.

## Modules
- `ml`: schema mapping, training, inference, anomaly detection via the persisted Isolation Forest, risk scoring and transparent risk-factor explanation.
- `correlation`: time-window and identity-key event grouping.
- `ai`: deterministic investigation and MITRE behavioral associations.
- `response`: safe response-action status validation.
- `database`: SQLAlchemy models and connection lifecycle.
- `backend`: API schemas, routes, configuration and application lifecycle.
- `frontend`: dashboard pages and API client interactions.

## Trust boundaries
CSV files and event fields are untrusted. Uploaded CSVs are size-limited and validated. Uploaded content is parsed as data and never executed. Optional future LLM integrations must receive only structured evidence and must not control detections or actions.
