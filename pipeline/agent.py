import json
import os
from typing import Any, Dict
from openai import AsyncOpenAI
from pipeline.schemas import AnomalyDiagnosis

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


async def diagnose_and_heal(raw_payload: Dict[str, Any], validation_error: str) -> AnomalyDiagnosis:
    """Autonomous LLM agent that inspects malformed records, diagnoses root causes, and repairs recoverable schemas."""
    prompt = (
        "You are an autonomous data-ingestion validation agent.\n"
        "Target schema: {record_id: str, user_id: str, amount: float > 0, currency: 'USD'|'INR'|'EUR', timestamp: str}\n"
        f"Incoming Payload: {json.dumps(raw_payload)}\n"
        f"Validation Error: {validation_error}\n\n"
        "Determine if this record can be safely repaired (e.g., stripping currency symbols like '$50' -> 50.0, "
        "normalizing lowercase currency 'usd' -> 'USD'). If critical fields like user_id or amount are missing/corrupt, mark is_recoverable=False."
    )

    response = await client.beta.chat.completions.parse(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        response_format=AnomalyDiagnosis,
        temperature=0,
    )
    return response.choices[0].message.parsed
