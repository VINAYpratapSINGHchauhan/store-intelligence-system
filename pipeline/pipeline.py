import cv2
from .detector import PersonDetector
from .tracker import ByteTracker
from .staff import StaffClassifier
from .zone_engine import ZoneEngine
from .event_emitter import EventEmitter
from .config import load_layout

def process_video(video_path: str, store_id: str, api_url: str):
    layout = load_layout()
    detector = PersonDetector()
    tracker = ByteTracker()
    staff = StaffClassifier()
    zones = ZoneEngine(layout)
    emitter = EventEmitter(api_url, store_id)

    cap = cv2.VideoCapture(video_path)
    prev_positions: dict[str, tuple] = {}
    frame_count = 0
    empty_streak = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        if frame_count % 3 != 0:  # process every 3rd frame on CPU
            continue

        detections = detector.detect(frame)
        if detections:
            avg_conf = sum(d["confidence"] for d in detections) / len(detections)

            if avg_conf < 0.45:
                emitter.emit_anomaly(
                    anomaly_type="low_confidence_feed",
                    severity="MEDIUM",
                    current_value=f"Average confidence {avg_conf:.2f}",
                    baseline_value="Expected confidence > 0.45",
                    suggested_action="Check camera angle, lighting, or model threshold",
                )
        tracks = tracker.update(detections, frame)

        if not tracks:
            empty_streak += 1
            if empty_streak == 300:
                emitter.emit_anomaly(
                    anomaly_type="dead_zone",
                    severity="HIGH",
                    current_value="No people detected for 300 processed frames",
                    baseline_value="Expected regular customer movement",
                    suggested_action="Check camera feed or inspect store area",
                )

            continue

        for track in tracks:
            tid = str(track["track_id"])
            foot = track["foot_point"]
            conf = track["confidence"]

            # Staff exclusion
            if not staff.is_known_staff(tid):
                if staff.is_staff(frame, track["bbox"]):
                    staff.mark_staff(tid)
                    continue

            # Entry/exit crossing
            if tid in prev_positions:
                crossing = zones.check_entry_line(prev_positions[tid], foot)
                if crossing:
                    emitter.emit(crossing, person_id=tid, confidence=conf)

            # Zone events
            zone_events = zones.update(tid, foot)

            if tid in prev_positions:
                crossing = zones.check_entry_line(prev_positions[tid], foot)
               
            for ze in zone_events:
                emitter.emit(
                    ze["type"], person_id=tid,
                    zone_id=ze.get("zone_id"),
                    dwell_ms=ze.get("dwell_ms", 0),
                    confidence=conf,
                )

            prev_positions[tid] = foot

    cap.release()