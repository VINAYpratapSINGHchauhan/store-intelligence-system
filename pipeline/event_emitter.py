import httpx, uuid
from datetime import datetime, timezone
from .schemas import StoreEvent  # Pydantic model (see Part 5)


class EventEmitter:
    def __init__(self, api_url: str, store_id: str):
        self.api_url = api_url
        self.store_id = store_id
        self._client = httpx.Client(timeout=5.0)

    def emit(self, event_type: str, person_id: str, zone_id: str | None = None,
             confidence: float = 1.0, dwell_ms: int = 0, queue_depth: int | None = None,
             is_staff: bool = False, group_size: int = 1 ):
       
        if is_staff:
            return  # never emit events for staff
        event = StoreEvent(
            event_id=str(uuid.uuid4()),
            store_id=self.store_id,
            event_type=event_type,
            person_id=person_id,
            zone_id=zone_id,
            confidence=confidence,
            dwell_ms=dwell_ms,
            queue_depth=queue_depth,
            group_size=group_size,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        try:
            print(f"EMIT -> {event_type} person={person_id} zone={zone_id}")
            response = self._client.post(
                f"{self.api_url}/events/ingest",
                json=[event.model_dump()]
            )

  
        except Exception as e:
            # log and write to fallback JSONL
            with open("data/failed_events.jsonl", "a") as f:
                f.write(event.model_dump_json() + "\n")
        
    def emit_anomaly(
        self,
        anomaly_type: str,
        severity: str,
        current_value: str,
        baseline_value: str,
        suggested_action: str,
    ):
        payload = {
            "store_id": self.store_id,
            "anomaly_type": anomaly_type,
            "severity": severity,
            "current_value": current_value,
            "baseline_value": baseline_value,
            "suggested_action": suggested_action,
        }

        try:
            
            response = self._client.post(
                f"{self.api_url}/events/anomaly",
                json=payload
            )
            print("ANOMALY STATUS:", response.status_code)
            print("ANOMALY RESPONSE:", response.text)
        except Exception as e:
            print("ANOMALY ERROR:", e)
        