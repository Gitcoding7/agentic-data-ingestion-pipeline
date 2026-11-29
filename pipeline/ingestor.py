import asyncio
import os
from typing import Any, Dict, List
from pydantic import ValidationError
from pipeline.schemas import TransactionRecord, AuditLogEntry
from pipeline.agent import diagnose_and_heal

# In-memory store representing PostgreSQL audit & target tables (swap with asyncpg pool in prod)
INGESTED_RECORDS: List[TransactionRecord] = []
AUDIT_LOGS: List[AuditLogEntry] = []


async def persist_to_postgres(record: TransactionRecord, status: str, details: str) -> None:
    """Simulates async PostgreSQL transactional write + audit state transition."""
    await asyncio.sleep(0.02)
    INGESTED_RECORDS.append(record)
    AUDIT_LOGS.append(
        AuditLogEntry(record_id=record.record_id, status=status, details=details)
    )


async def process_record(raw_payload: Dict[str, Any]) -> AuditLogEntry:
    record_id = str(raw_payload.get("record_id", "unknown"))
    try:
        valid_record = TransactionRecord(**raw_payload)
        await persist_to_postgres(valid_record, "ingested", "Passed strict Pydantic validation.")
        return AUDIT_LOGS[-1]
    except ValidationError as exc:
        diagnosis = await diagnose_and_heal(raw_payload, str(exc))
        if diagnosis.is_recoverable and diagnosis.repaired_payload:
            try:
                healed_record = TransactionRecord(**diagnosis.repaired_payload)
                await persist_to_postgres(
                    healed_record,
                    "self_healed",
                    f"Auto-repaired ({diagnosis.issue_type}): {diagnosis.explanation}",
                )
                return AUDIT_LOGS[-1]
            except ValidationError:
                pass

        entry = AuditLogEntry(
            record_id=record_id,
            status="quarantined",
            details=f"Unrecoverable ({diagnosis.issue_type}): {diagnosis.explanation}",
        )
        AUDIT_LOGS.append(entry)
        return entry


async def ingest_batch(records: List[Dict[str, Any]]) -> List[AuditLogEntry]:
    tasks = [process_record(rec) for rec in records]
    return await asyncio.gather(*tasks)
