from sqlalchemy import Column, String, Integer, Float, Boolean, Text
from .database import Base

class EventRecord(Base):
    __tablename__ = "events"
    event_id     = Column(String, primary_key=True)
    store_id     = Column(String, index=True)
    event_type   = Column(String)
    person_id    = Column(String)
    zone_id      = Column(String, nullable=True)
    confidence   = Column(Float, default=1.0)
    dwell_ms     = Column(Integer, default=0)
    queue_depth  = Column(Integer, nullable=True)
    group_size   = Column(Integer, default=1)
    is_staff     = Column(Boolean, default=0)
    timestamp    = Column(String)

class AnomalyRecord(Base):
    __tablename__ = "anomalies"
    id              = Column(String, primary_key=True)
    store_id        = Column(String, index=True)
    anomaly_type    = Column(String)
    severity        = Column(String)
    current_value   = Column(Text)
    baseline_value  = Column(Text)
    suggested_action = Column(Text)
    detected_at     = Column(String)
    resolved        = Column(Boolean, default=False)