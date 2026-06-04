# PROMPT: Generate edge-case tests for Store Intelligence API ingestion, metrics, funnel, heatmap, and anomalies.
# CHANGES MADE: Added idempotency, staff exclusion, zero-store, malformed-event, and re-entry cases.
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

TEST_DB = "sqlite:///./test.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def sample_event():
    return {
        "event_id": "550e8400-e29b-41d4-a716-446655440000",
        "store_id": "store_001",
        "event_type": "entry",
        "person_id": "person_42",
        "confidence": 0.92,
        "dwell_ms": 0,
        "timestamp": "2026-05-01T10:00:00+00:00"
    }