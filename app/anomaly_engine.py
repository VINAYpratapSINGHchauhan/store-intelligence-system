# PROMPT: Four anomaly detectors as APScheduler background tasks
# CHANGES MADE: Added baseline 7-day average, severity tiers, suggested_action
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import text
from datetime import datetime, timedelta, timezone
from .database import SessionLocal
from .models import AnomalyRecord
import uuid

QUEUE_SPIKE_THRESHOLD = 8   # queue depth > 8 = CRITICAL
CONVERSION_DROP_PCT   = 0.30  # 30% below 7-day avg = WARN

scheduler = AsyncIOScheduler()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@scheduler.scheduled_job("interval", seconds=60)
def run_anomaly_checks():
    db = SessionLocal()
    try:
        _check_queue_spike(db)
        _check_conversion_drop(db)
        _check_dead_zones(db)
        _check_stale_feed(db)
    finally:
        db.close()

def _emit_anomaly(db, store_id, anomaly_type, severity, current, baseline, action):
    existing = db.execute(text("""
        SELECT id FROM anomalies
        WHERE store_id=:s AND anomaly_type=:t AND resolved=false
        ORDER BY detected_at DESC LIMIT 1
    """), {"s": store_id, "t": anomaly_type}).fetchone()
    if existing:
        return  # deduplicate open anomalies
    db.add(AnomalyRecord(
        id=str(uuid.uuid4()),
        store_id=store_id,
        anomaly_type=anomaly_type,
        severity=severity,
        current_value=str(current),
        baseline_value=str(baseline),
        suggested_action=action,
        detected_at=datetime.now(timezone.utc).isoformat(),
        resolved=False,
    ))
    db.commit()

def _check_queue_spike(db):
    rows = db.execute(text("""
        SELECT store_id, MAX(queue_depth) as max_q
        FROM events
        WHERE timestamp > datetime('now', '-5 minutes')
        GROUP BY store_id
    """)).fetchall()
    for r in rows:
        if (r.max_q or 0) > QUEUE_SPIKE_THRESHOLD:
            _emit_anomaly(db, r.store_id, "queue_spike", "CRITICAL",
                current=r.max_q, baseline=QUEUE_SPIKE_THRESHOLD,
                action="Open additional checkout lanes immediately")

def _check_conversion_drop(db):
    stores = db.execute(text("SELECT DISTINCT store_id FROM events")).fetchall()
    for s in stores:
        sid = s.store_id
        today = db.execute(text("""
            SELECT COUNT(DISTINCT person_id) * 1.0 /
                   NULLIF(COUNT(DISTINCT CASE WHEN event_type='entry' THEN person_id END),0)
            FROM events WHERE store_id=:s AND DATE(timestamp)=DATE('now') AND is_staff=false
        """), {"s": sid}).scalar() or 0
        avg7 = db.execute(text("""
            SELECT AVG(daily_conv) FROM (
                SELECT DATE(timestamp) as d,
                       COUNT(DISTINCT CASE WHEN zone_id='billing' THEN person_id END) * 1.0 /
                       NULLIF(COUNT(DISTINCT CASE WHEN event_type='entry' THEN person_id END),0) as daily_conv
                FROM events WHERE store_id=:s
                  AND DATE(timestamp) BETWEEN DATE('now','-8 days') AND DATE('now','-1 day')
                  AND is_staff=false
                GROUP BY d
            )
        """), {"s": sid}).scalar() or 0
        if avg7 > 0 and today < avg7 * (1 - CONVERSION_DROP_PCT):
            _emit_anomaly(db, sid, "conversion_drop", "WARN",
                current=round(today,3), baseline=round(avg7,3),
                action="Review floor layout or promotional offers")

def _check_dead_zones(db):
    rows = db.execute(text("""
        SELECT store_id, zone_id, MAX(timestamp) as last_seen
        FROM events WHERE event_type IN ('zone_enter','zone_exit')
        GROUP BY store_id, zone_id
        HAVING last_seen < datetime('now', '-30 minutes')
    """)).fetchall()
    for r in rows:
        _emit_anomaly(db, r.store_id, "dead_zone", "INFO",
            current=f"No activity since {r.last_seen}",
            baseline="Activity within 30 min",
            action=f"Check camera feed for zone {r.zone_id}")

def _check_stale_feed(db):
    rows = db.execute(text("""
        SELECT store_id, MAX(timestamp) as last_event
        FROM events GROUP BY store_id
        HAVING last_event < datetime('now', '-10 minutes')
    """)).fetchall()
    for r in rows:
        _emit_anomaly(db, r.store_id, "stale_feed", "CRITICAL",
            current=f"Last event: {r.last_event}",
            baseline="Events within 10 min",
            action="Check pipeline process and CCTV connectivity")