import numpy as np
from scipy.spatial.distance import cdist


class ByteTracker:
    def __init__(self, max_distance=100):
        self.next_id = 1
        self.max_distance = max_distance

        # track_id -> centroid
        self.active_tracks = {}

    def update(self, detections: list, frame: np.ndarray) -> list[dict]:

        tracks = []

        if len(self.active_tracks) == 0:
            for det in detections:
                tid = self.next_id
                self.next_id += 1

                self.active_tracks[tid] = det["centroid"]

                tracks.append({
                    "track_id": tid,
                    **det
                })

            return tracks

        track_ids = list(self.active_tracks.keys())
        old_centroids = np.array(
            [self.active_tracks[tid] for tid in track_ids]
        )

        new_centroids = np.array(
            [d["centroid"] for d in detections]
        )

        if len(new_centroids) == 0:
            return []

        distances = cdist(old_centroids, new_centroids)

        used_tracks = set()
        used_detections = set()

        for track_idx, det_idx in zip(*np.where(
                distances < self.max_distance
        )):

            tid = track_ids[track_idx]

            if tid in used_tracks:
                continue

            if det_idx in used_detections:
                continue

            det = detections[det_idx]

            self.active_tracks[tid] = det["centroid"]

            tracks.append({
                "track_id": tid,
                **det
            })

            used_tracks.add(tid)
            used_detections.add(det_idx)

        for idx, det in enumerate(detections):

            if idx in used_detections:
                continue

            tid = self.next_id
            self.next_id += 1

            self.active_tracks[tid] = det["centroid"]

            tracks.append({
                "track_id": tid,
                **det
            })

        return tracks