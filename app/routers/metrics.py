from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from ..database import get_db
from datetime import datetime, timezone

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("/{store_id}/metrics")
def get_metrics(store_id: str, date: str = Query(default=None), db=Depends(get_db)):
    target_date = date or datetime.now(timezone.utc).date().isoformat()

    result = db.execute(text("""
        SELECT
            COUNT(DISTINCT CASE WHEN event_type='entry' AND CAST(is_staff AS INTEGER)=0 THEN person_id END) as unique_visitors,
            COUNT(DISTINCT CASE WHEN event_type='entry' AND CAST(is_staff AS INTEGER)=1 THEN person_id END) as staff_count,
            AVG(CASE WHEN event_type='zone_exit' THEN dwell_ms END) as avg_dwell_ms,
            MAX(queue_depth) as peak_queue_depth,
            AVG(confidence) as avg_confidence
        FROM events
        WHERE store_id = :store_id
          AND DATE(REPLACE(REPLACE(timestamp, '+00:00', ''), 'Z', '')) = :date
    """), {"store_id": store_id, "date": target_date}).fetchone()

    visitors = result.unique_visitors or 0

    conversions = db.execute(text("""
        SELECT COUNT(DISTINCT person_id)
        FROM events
        WHERE store_id = :store_id
          AND event_type = 'zone_enter'
          AND zone_id = 'billing'
          AND DATE(REPLACE(REPLACE(timestamp, '+00:00', ''), 'Z', '')) = :date
          AND CAST(is_staff AS INTEGER) = 0
    """), {"store_id": store_id, "date": target_date}).scalar() or 0

    avg_confidence = float(result.avg_confidence or 1.0)

    data_confidence = (
        "HIGH"
        if avg_confidence > 0.7
        else ("MEDIUM" if avg_confidence > 0.4 else "LOW")
    )

    return {
        "store_id": store_id,
        "date": target_date,
        "unique_visitors": visitors,
        "staff_count": result.staff_count or 0,
        "conversion_rate": round(conversions / visitors, 4) if visitors > 0 else 0,
        "avg_dwell_ms": int(result.avg_dwell_ms or 0),
        "peak_queue_depth": result.peak_queue_depth or 0,
        "data_confidence": data_confidence,
    }


@router.get("/{store_id}/funnel")
def get_funnel(store_id: str, date: str = Query(default=None), db=Depends(get_db)):
    target_date = date or datetime.now(timezone.utc).date().isoformat()

    rows = db.execute(text("""
        SELECT zone_id, COUNT(DISTINCT person_id) as visitors
        FROM events
        WHERE store_id = :store_id
          AND event_type = 'zone_enter'
          AND DATE(REPLACE(REPLACE(timestamp, '+00:00', ''), 'Z', '')) = :date
          AND CAST(is_staff AS INTEGER) = 0
        GROUP BY zone_id
        ORDER BY visitors DESC
    """), {"store_id": store_id, "date": target_date}).fetchall()

    total = max((r.visitors for r in rows), default=1)

    stages = [
        {
            "zone": r.zone_id,
            "visitors": r.visitors,
            "drop_off_pct": round((1 - r.visitors / total) * 100, 1)
        }
        for r in rows
    ]
    ZONE_ORDER = {
        "entrance": 1,
        "zone_a": 2,
        "zone_b": 3,
        "billing": 4,
    }

    stages = sorted(
        stages,
        key=lambda x: ZONE_ORDER.get(x["zone"], 999)
    )

    return {"store_id": store_id, "date": target_date, "funnel": stages}


@router.get("/{store_id}/heatmap")
def get_heatmap(store_id: str, date: str = Query(default=None), db=Depends(get_db)):
    target_date = date or datetime.now(timezone.utc).date().isoformat()

    rows = db.execute(text("""
        SELECT zone_id,
               COUNT(*) as visit_count,
               AVG(COALESCE(dwell_ms, 0)) as avg_dwell,
               AVG(COALESCE(confidence, 0)) as avg_conf
        FROM events
        WHERE store_id = :store_id
          AND event_type = 'zone_exit'
          AND zone_id IS NOT NULL
          AND DATE(REPLACE(REPLACE(timestamp, '+00:00', ''), 'Z', '')) = :date
          AND CAST(is_staff AS INTEGER) = 0
        GROUP BY zone_id
    """), {"store_id": store_id, "date": target_date}).fetchall()

    if not rows:
        return {
            "store_id": store_id,
            "date": target_date,
            "zones": [],
        }

    # FIX: convert everything to float to avoid Decimal + float errors
    max_visits = max(int(r.visit_count or 0) for r in rows)
    max_dwell = max(float(r.avg_dwell or 0) for r in rows)

    zones = []

    for r in rows:
        visit_count = int(r.visit_count or 0)
        avg_dwell = float(r.avg_dwell or 0)
        avg_conf = float(r.avg_conf or 0)

        visit_score = float(
            (visit_count / max(max_visits, 1)) * 60
        )

        max_dwell_f = float(max(max_dwell, 1))

        dwell_score = float(
            (min(avg_dwell, max_dwell_f) / max_dwell_f) * 40
        )

        heat_score = round(
            visit_score + dwell_score,
            1,
        )

        zones.append({
            "zone_id": r.zone_id,
            "heat_score": heat_score,
            "visit_count": visit_count,
            "avg_dwell_ms": int(avg_dwell),
            "data_confidence": (
                "HIGH" if avg_conf > 0.7 else "LOW"
            ),
        })

    return {
        "store_id": store_id,
        "date": target_date,
        "zones": sorted(
            zones,
            key=lambda z: -z["heat_score"]
        ),
    }


@router.get("/{store_id}/anomalies")
def get_anomalies(store_id: str, db=Depends(get_db)):
    rows = db.execute(text("""
        SELECT *
        FROM anomalies
        WHERE store_id = :store_id
          AND resolved = FALSE
        ORDER BY detected_at DESC
        LIMIT 50
    """), {"store_id": store_id}).fetchall()

    return {
        "store_id": store_id,
        "anomalies": [dict(r._mapping) for r in rows]
    }