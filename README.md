# AIOps Sentinel

An AI on-call assistant for a small microservice app. When the app breaks, Sentinel groups the alerts into one incident, works out the likely root cause from logs, metrics and past incidents, and recommends a fix. A human must approve the fix before anything runs.

> **Status:** work in progress, built step by step.

## How it works (planned)

1. A demo app (orders, payments, inventory) writes structured logs and exposes metrics.
2. Failure scripts break it on purpose: slow database, memory leak, service crash, dependency timeout, bad deploy, high error rate.
3. Logs and metrics stream through Kafka and are stored in PostgreSQL.
4. Detection rules and an anomaly check raise alerts.
5. Correlation groups related alerts into one incident.
6. A LangGraph agent reads the evidence, searches past incidents and runbooks, and outputs a root cause, a confidence score and a suggested fix.
7. A human approves or rejects the fix. Every agent step is written to an audit log.
8. A Streamlit dashboard shows incidents, root causes, confidence and approvals.

## Tech stack

Python · FastAPI · Docker Compose · Kafka · PostgreSQL · Qdrant or pgvector · LangGraph · Streamlit

## Project structure

| Folder         | Purpose                                          |
| -------------- | ------------------------------------------------ |
| `services/`    | Demo microservices (orders, payments, inventory) |
| `chaos/`       | Failure injection scripts                        |
| `pipeline/`    | Kafka producers/consumers and storage            |
| `detection/`   | Alert rules and anomaly checks                   |
| `correlation/` | Grouping alerts into incidents                   |
| `knowledge/`   | Past incidents, runbooks and vector search       |
| `agent/`       | LangGraph root-cause agent                       |
| `dashboard/`   | Streamlit dashboard                              |
| `eval/`        | Evaluation scripts and results                   |
| `docs/`        | Design doc and architecture diagram              |
| `tests/`       | Automated tests                                  |

## Roadmap

- [ ] Phase 1: Setup
- [ ] Phase 2: Demo app
- [ ] Phase 3: Failure injection
- [ ] Phase 4: Streaming (Kafka)
- [ ] Phase 5: Detection
- [ ] Phase 6: Correlation
- [ ] Phase 7: Knowledge base
- [ ] Phase 8: AI agent
- [ ] Phase 9: Safety and audit log
- [ ] Phase 10: Dashboard
- [ ] Phase 11: Evaluation
- [ ] Phase 12: Polish

## Getting started

Setup instructions will be added as the project grows.

## Results

No results yet. Root-cause accuracy and time to diagnose will be measured in Phase 11 and reported here.
