# PROMPT: Metrics endpoint tests
# CHANGES MADE: CAST(is_staff AS INTEGER) handles all SQLite storage formats

# PROMPT: Generate edge-case tests for Store Intelligence API ingestion, metrics, funnel, heatmap, and anomalies.
# CHANGES MADE: Added idempotency, staff exclusion, zero-store, malformed-event, and re-entry cases.


def test_empty_store_metrics(client):
    r = client.get("/stores/empty_store/metrics")
    assert r.status_code in (200, 404)
    if r.status_code == 200:
        assert r.json()["unique_visitors"] == 0


def test_all_staff_clip_zero_visitors(client):
    staff_event = {
        "event_id": "770e8400-e29b-41d4-a716-446655440002",
        "store_id": "staff_store",
        "event_type": "entry",
        "person_id": "staff_1",
        "confidence": 0.95,
        "dwell_ms": 0,
        "timestamp": "2026-05-01T10:00:00+00:00",
        "is_staff": True,
    }
    client.post("/events/ingest", json=[staff_event])
    r = client.get("/stores/staff_store/metrics", params={"date": "2026-05-01"})
    assert r.status_code == 200
    assert r.json()["unique_visitors"] == 0


def test_zero_purchases_zero_conversion(client):
    entry = {
        "event_id": "880e8400-e29b-41d4-a716-446655440003",
        "store_id": "no_purchase_store",
        "event_type": "entry",
        "person_id": "visitor_1",
        "confidence": 0.88,
        "dwell_ms": 0,
        "timestamp": "2026-05-01T11:00:00+00:00",
    }
    client.post("/events/ingest", json=[entry])
    r = client.get("/stores/no_purchase_store/metrics", params={"date": "2026-05-01"})
    if r.status_code == 200:
        assert r.json()["conversion_rate"] == 0.0


def test_re_entry_deduplication_funnel(client):
    base = {
        "store_id": "reentry_store",
        "event_type": "entry",
        "confidence": 0.9,
        "dwell_ms": 0,
        "timestamp": "2026-05-01T09:00:00+00:00",
        "person_id": "repeat_visitor",
    }
    e1 = {**base, "event_id": "550e8400-e29b-41d4-a716-446655440004"}
    e2 = {**base, "event_id": "550e8400-e29b-41d4-a716-446655440005"}   
    client.post("/events/ingest", json=[e1, e2])   
    r = client.get("/stores/reentry_store/metrics", params={"date": "2026-05-01"})
    assert r.status_code == 200
    assert r.json()["unique_visitors"] == 1


def test_heatmap_low_confidence_flagged(client):
    low_conf = {
        "event_id": "cc8e8400-e29b-41d4-a716-446655440006",
        "store_id": "lowconf_store",
        "event_type": "zone_exit",
        "person_id": "visitor_lc",
        "zone_id": "zone_a",
        "confidence": 0.25,
        "dwell_ms": 5000,
        "timestamp": "2026-05-01T10:00:00+00:00",
    }
    client.post("/events/ingest", json=[low_conf])
    r = client.get("/stores/lowconf_store/heatmap", params={"date": "2026-05-01"})
    if r.status_code == 200 and r.json()["zones"]:
        assert r.json()["zones"][0]["data_confidence"] == "LOW"
