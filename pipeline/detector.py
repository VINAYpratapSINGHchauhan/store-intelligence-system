from ultralytics import YOLO
import numpy as np
import torch

class PersonDetector:
    def __init__(self, model_path="yolov8n.pt", conf=0.4, device=None):
        self.model = YOLO(model_path)
        self.conf = conf
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

    def detect(self, frame: np.ndarray) -> list[dict]:
        """Returns list of {bbox: [x1,y1,x2,y2], confidence: float}"""
        results = self.model(frame, conf=self.conf, classes=[0], device=self.device, verbose=False)
        detections = []
        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                detections.append({
                    "bbox": [x1, y1, x2, y2],
                    "confidence": float(box.conf[0]),
                    "centroid": ((x1+x2)/2, (y1+y2)/2),
                    "foot_point": ((x1+x2)/2, y2),  # bottom-center for zone tests
                })
        return detections