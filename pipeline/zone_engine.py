# PROMPT: Polygon zone detection with dwell tracking
# CHANGES MADE: Use foot_point not centroid to avoid false triggers near zone edges
from shapely.geometry import Point, Polygon
import time

class ZoneEngine:
    def __init__(self, layout: dict):
        self.zones = {z["id"]: Polygon(z["polygon"]) for z in layout["zones"]}
        self.entry_line = layout["entry_line"]  # [[x1,y1],[x2,y2]]
        self.dwell_start: dict[str, dict] = {}  # track_id -> {zone_id: start_time}
        self.current_zones: dict[str, set] = {}  # track_id -> set of zone_ids

    def update(self, track_id: str, foot_point: tuple) -> list[dict]:
        """Returns list of zone events for this track_id this frame."""
        p = Point(foot_point)
        active = {zid for zid, poly in self.zones.items() if poly.contains(p)}
        prev = self.current_zones.get(track_id, set())
        events = []
        now = time.time()

        for zid in active - prev:  # entered
            self.dwell_start.setdefault(track_id, {})[zid] = now
            events.append({"type": "zone_enter", "zone_id": zid})

        for zid in prev - active:  # exited
            start = self.dwell_start.get(track_id, {}).pop(zid, now)
            dwell_ms = int((now - start) * 1000)
            events.append({"type": "zone_exit", "zone_id": zid, "dwell_ms": dwell_ms})

        self.current_zones[track_id] = active
        return events

    def check_entry_line(self, prev_foot, curr_foot) -> str | None:
        """Returns 'entry' or 'exit' if the foot_point crossed the entry line."""
        # Simple line-segment intersection check
        lx1, ly1 = self.entry_line[0]
        lx2, ly2 = self.entry_line[1]
        # Vector cross product sign change = crossing
        def cross(ax, ay, bx, by): return ax * by - ay * bx
        dx, dy = lx2 - lx1, ly2 - ly1
        d1 = cross(dx, dy, prev_foot[0]-lx1, prev_foot[1]-ly1)
        d2 = cross(dx, dy, curr_foot[0]-lx1, curr_foot[1]-ly1)
        if d1 * d2 < 0:
            # determine direction by which side they came from
            return "entry" if d1 < 0 else "exit"
        return None