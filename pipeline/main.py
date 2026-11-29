from typing import Any, Dict, List
from fastapi import FastAPI
from pydantic import BaseModel
from pipeline.ingestor import ingest_batch, AUDIT_LOGS, INGESTED_RECORDS

app = FastAPI(
    title="Agentic Data Ingestion & Autonomous Monitoring Pipeline",
    description="Event-driven AsyncIO ingestion pipeline with LLM anomaly diagnosis and self-healing transformation.",
    version="1.0.0",
)


class BatchIngestRequest(BaseModel):
    records: List[Dict[str, Any]]


@app.post("/ingest")
async def ingest_events(request: BatchIngestRequest):
    results = await ingest_batch(request.records)
    return {
        "processed": len(results),
        "results": [r.model_dump() for r in results],
    }


@app.get("/audit-logs")
async def get_audit_logs():
    return {
        "total_ingested": len(INGESTED_RECORDS),
        "audit_logs": [log.model_dump() for log in AUDIT_LOGS],
    }
