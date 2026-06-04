# PROMPT: Classify staff by uniform color, exclude from visitor counts
import cv2, numpy as np

STAFF_HSV_RANGES = [
    # (lower_hsv, upper_hsv) — tune to actual uniform colors
    (np.array([100, 80, 50]), np.array([130, 255, 255])),  # blue uniform
]

class StaffClassifier:
    def __init__(self, hsv_ranges=None):
        self.hsv_ranges = hsv_ranges or STAFF_HSV_RANGES
        self.staff_ids: set[str] = set()

    def is_staff(self, frame: np.ndarray, bbox: list) -> bool:
        x1, y1, x2, y2 = [int(v) for v in bbox]
        crop = frame[y1:y2, x1:x2]
        if crop.size == 0:
            return False
        hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
        for lo, hi in self.hsv_ranges:
            mask = cv2.inRange(hsv, lo, hi)
            ratio = np.sum(mask > 0) / mask.size
            if ratio > 0.35:  # >35% uniform colour = staff
                return True
        return False

    def mark_staff(self, track_id: str):
        self.staff_ids.add(track_id)

    def is_known_staff(self, track_id: str) -> bool:
        return track_id in self.staff_ids