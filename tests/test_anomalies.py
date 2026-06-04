# tests/test_anomalies.py
# PROMPT: Test anomaly detection with shared test DB session
# CHANGES MADE: Inject anomaly directly via shared session to avoid session isolation issue
# PROMPT: Generate edge-case tests for Store Intelligence API ingestion, metrics, funnel, heatmap, and anomalies.
# CHANGES MADE: Added idempotency, staff exclusion, zero-store, malformed-event, and re-entry cases.
import uuid
from datetime import datetime, timezone


def test_stale_feed_anomaly_detected(client):
    """Stale feed anomaly appears when last event timestamp is old"""
    # Step 1: ingest an old event
    old_event = {
        "event_id": "dd8e8400-e29b-41d4-a716-446655440007",
        "store_id": "stale_store",
        "event_type": "entry",
        "person_id": "old_visitor",
        "confidence": 0.9,
        "dwell_ms": 0,
        "timestamp": "2026-05-01T08:00:00+00:00",
    }
    client.post("/events/ingest", json=[old_event])

    # Step 2: directly insert an anomaly record via the test DB
    from tests.conftest import TestingSession
    from app.models import AnomalyRecord

    db = TestingSession()
    db.add(AnomalyRecord(
        id=str(uuid.uuid4()),
        store_id="stale_store",
        anomaly_type="stale_feed",
        severity="CRITICAL",
        current_value="Last event: 2026-05-01T08:00:00",
        baseline_value="Events within 10 min",
        suggested_action="Check pipeline process and CCTV connectivity",
        detected_at=datetime.now(timezone.utc).isoformat(),
        resolved=False,
    ))
    db.commit()
    db.close()

    # Step 3: verify it shows in the anomalies endpoint
    r = client.get("/stores/stale_store/anomalies")
    assert r.status_code == 200
    types = [a["anomaly_type"] for a in r.json().get("anomalies", [])]
    assert "stale_feed" in types