# Agentic Data Ingestion & Autonomous Monitoring Pipeline

An event-driven **AsyncIO** data ingestion pipeline built with **FastAPI**, **Pydantic**, and **OpenAI Structured Outputs**. Equipped with an autonomous validation agent that inspects malformed incoming records, diagnoses schema/parsing anomalies, and executes self-healing transformations with PostgreSQL audit logging.

## Architecture Overview

```text
[Batch JSON Events] ──> [AsyncIO Ingestor (Pydantic Validation)]
                               │
                  ┌────────────┴────────────┐
                  ▼ (Valid)                 ▼ (ValidationError)
         [PostgreSQL Write]      [Autonomous Validation Agent]
         (Status: ingested)      (Diagnose & Repair Schema)
                                            │
                               ┌────────────┴────────────┐
                               ▼ (Recoverable)           ▼ (Unrecoverable)
                      [PostgreSQL Write]        [Quarantine Queue]
                      (Status: self_healed)     (Status: quarantined)
```

## Key Features
- **Autonomous Anomaly Diagnosis & Self-Healing:** Uses structured LLM outputs (`AnomalyDiagnosis`) to automatically repair recoverable formatting errors (e.g., currency symbols, case normalization) without pipeline downtime.
- **High-Throughput Async Processing:** Processes concurrent event batches asynchronously via `asyncio.gather`.
- **Complete State & Audit Logging:** Tracks every record lifecycle transition (`ingested`, `self_healed`, `quarantined`) for full observability.

## Quickstart

```bash
# 1. Clone the repository
git clone [https://github.com/Gitcoding7/agentic-data-ingestion-pipeline.git](https://github.com/Gitcoding7/agentic-data-ingestion-pipeline.git)
cd agentic-data-ingestion-pipeline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# 4. Start the FastAPI server
uvicorn pipeline.main:app --reload
```

## API Endpoints
- `POST /ingest` — Accepts a batch of raw transaction records (`records`) and runs autonomous validation/self-healing.
- `GET /audit-logs` — Returns ingestion counts and full state-transition audit logs.
