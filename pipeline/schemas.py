from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class TransactionRecord(BaseModel):
    record_id: str
    user_id: str
    amount: float = Field(gt=0)
    currency: Literal["USD", "INR", "EUR"]
    timestamp: str


class AnomalyDiagnosis(BaseModel):
    is_recoverable: bool = Field(
        description="True if the malformed record can be repaired via rule-based/LLM transformation."
    )
    issue_type: Literal["type_mismatch", "missing_field", "currency_format", "corrupt_payload"]
    repaired_payload: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Cleaned JSON object matching TransactionRecord schema if recoverable."
    )
    explanation: str = Field(description="Root-cause diagnosis of the ingestion anomaly.")


class AuditLogEntry(BaseModel):
    record_id: str
    status: Literal["ingested", "self_healed", "quarantined"]
    details: str
