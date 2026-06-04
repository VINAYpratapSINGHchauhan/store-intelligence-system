from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from datetime import datetime
from uuid import UUID
import uuid


EventTypeEnum = Literal[
    "entry",
    "exit",
    "zone_enter",
    "zone_exit",
    "queue_join",
    "queue_leave",
    "dead_zone",
    "stale_feed",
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
    def validate_uuid(cls, value: str) -> str:
        UUID(value)
        return value

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: str) -> str:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value

    model_config = {
        "use_enum_values": True
    }


class IngestResponse(BaseModel):
    accepted: int
    rejected: int
    errors: list[str] = Field(default_factory=list)