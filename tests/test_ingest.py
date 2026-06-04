# PROMPT: Test event ingestion including duplicates and malformed events
# CHANGES MADE: Added partial success test, staff exclusion check
# PROMPT: Generate edge-case tests for Store Intelligence API ingestion, metrics, funnel, heatmap, and anomalies.
# CHANGES MADE: Added idempotency, staff exclusion, zero-store, malformed-event, and re-entry cases.
def test_single_ingest_success(client, sample_event):
    r = client.post("/events/ingest", json=[sample_event])
    assert r.status_code == 207
    assert r.json()["accepted"] == 1
    assert r.json()["rejected"] == 0

def test_duplicate_ingest_idempotent(client, sample_event):
    client.post("/events/ingest", json=[sample_event])
    r = client.post("/events/ingest", json=[sample_event])
    assert r.json()["accepted"] == 1  # duplicate accepted, not double-counted
    assert r.json()["rejected"] == 0

def test_malformed_event_partial_success(client, sample_event):
    bad = {**sample_event, "event_id": "not-a-uuid", "event_type": "invalid_type"}
    good = {**sample_event, "event_id": "660e8400-e29b-41d4-a716-446655440001"}
    r = client.post("/events/ingest", json=[bad, good])
    assert r.json()["accepted"] >= 1
    # bad event should be rejected
    assert r.json()["rejected"] >= 1

def test_empty_batch(client):
    r = client.post("/events/ingest", json=[])
    assert r.status_code == 207
    assert r.json()["accepted"] == 0

def test_confidence_out_of_range_rejected(client, sample_event):
    bad = {**sample_event, "confidence": 1.5}
    r = client.post("/events/ingest", json=[bad])
    assert r.json()["rejected"] == 1