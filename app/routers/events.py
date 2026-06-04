from ..models import AnomalyRecord
from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Any
from ..schemas import StoreEvent, IngestResponse
from ..database import get_db
from ..models import EventRecord

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/ingest", response_model=IngestResponse, status_code=207)
def ingest_events(events: List[Any], db: Session = Depends(get_db)):
    accepted, rejected, errors = 0, 0, []
    for raw in events:
        # Validate each event individually so one bad event doesn't fail the batch
        try:
            ev = StoreEvent(**raw)
        except Exception as e:
            rejected += 1
            errors.append(f"validation: {str(e)[:100]}")
            continue

        # Idempotency — same event_id = already accepted
        if db.query(EventRecord).filter_by(event_id=ev.event_id).first():
            accepted += 1
            continue

        try:
            data = ev.model_dump()
            record = EventRecord(**data)
            db.add(record)
            db.commit()
            accepted += 1
        except Exception as e:
            db.rollback()
            rejected += 1
            errors.append(f"{ev.event_id}: {str(e)[:100]}")

    return IngestResponse(accepted=accepted, rejected=rejected, errors=errors)

@router.post("/anomaly")
def create_anomaly(payload: dict, db: Session = Depends(get_db)):
    record = AnomalyRecord(
        id=payload.get("id", str(uuid.uuid4())),
        store_id=payload["store_id"],
        anomaly_type=payload["anomaly_type"],
        severity=payload.get("severity", "MEDIUM"),
        current_value=payload.get("current_value", ""),
        baseline_value=payload.get("baseline_value", ""),
        suggested_action=payload.get("suggested_action", ""),
        detected_at=payload.get(
            "detected_at",
            datetime.now(timezone.utc).isoformat()
        ),
        resolved=False,
    )

    db.add(record)
    db.commit()

    return {"status": "created", "id": record.id}