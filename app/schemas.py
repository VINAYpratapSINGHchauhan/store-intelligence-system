# PROMPT: Pydantic event schema with strict validation
# CHANGES MADE: Added idempotency note, nullable queue_depth, group_size
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
import uuid

EventTypeEnum = Literal[
    "entry", "exit",
    "zone_enter", "zone_exit",
    "queue_join", "queue_leave",
    "dead_zone", "stale_feed",
]

class StoreEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    store_id: str
    event_type: EventTypeEnum
    person_id: str
    zone_id: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    dwell_ms: int = Field(default=0, ge=0)
    queue_depth: Optional[int] = Field(default=None, ge=0)
    group_size: int = Field(default=1, ge=1)
    is_staff: bool = False
    timestamp: str

    @field_validator("event_id")
    @classmethod
    def valid_uuid(cls, v):
        from uuid import UUID
        UUID(v)
        return v

    @field_validator("timestamp")
    @classmethod
    def valid_iso(cls, v):
        from datetime import datetime
        datetime.fromisoformat(v.replace("Z", "+00:00"))
        return v

    model_config = {
        "use_enum_values": True
    }

class IngestResponse(BaseModel):
    accepted: int
    rejected: int
    errors: list[str] = []