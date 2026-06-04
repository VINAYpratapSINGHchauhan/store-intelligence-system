# DESIGN.md

# System Design

## Objective

The objective of this system is to transform raw CCTV footage into structured retail intelligence that can be consumed by business stakeholders through APIs and dashboards.

The platform processes store video feeds, identifies customer movement, generates behavioral events, stores them in a database, and exposes business metrics such as visitor count, conversion rate, dwell time, funnel analysis, and heatmaps.

---

# High-Level Architecture

```text
CCTV Video
     │
     ▼
YOLOv8 Detector
     │
     ▼
Visitor Tracker
     │
     ▼
Zone Intelligence Engine
     │
     ▼
Event Emitter
     │
     ▼
FastAPI Ingestion Layer
     │
     ▼
PostgreSQL Event Store
     │
     ▼
Analytics APIs
     │
     ▼
Streamlit Dashboard
```

---

# Component Design

## 1. Detection Layer

### Responsibility

Identify people in CCTV frames.

### Implementation

- YOLOv8 Person Detection
- OpenCV Video Processing
- Confidence Filtering

### Output

```json
{
  "bbox": [x1, y1, x2, y2],
  "confidence": 0.91
}
```

---

## 2. Tracking Layer

### Responsibility

Assign a persistent identity to detected visitors.

### Current Approach

Centroid-based tracking.

### Logic

1. Calculate centroid of detection.
2. Compare against existing tracked centroids.
3. Match nearest centroid.
4. Assign track ID.

### Trade-Off

Pros:

- Lightweight
- CPU Friendly
- Easy to debug

Cons:

- Visitor can receive new ID after leaving frame
- Less robust than ByteTrack

---

## 3. Zone Intelligence Engine

### Responsibility

Determine visitor movement inside the store.

Store layout is defined in:

```text
data/store_layout.json
```

Zones are represented as polygons.

Example:

```json
{
  "id": "billing",
  "polygon": [...]
}
```

---

### Events Generated

#### Zone Enter

```text
zone_enter
```

#### Zone Exit

```text
zone_exit
```

#### Entry

```text
entry
```

#### Exit

```text
exit
```

---

## 4. Staff Exclusion

### Problem

Store employees should not affect customer analytics.

### Solution

Staff classifier tags known staff.

Staff events are excluded from:

- Visitor Counts
- Conversion Rate
- Funnel Metrics
- Heatmaps

---

## 5. Event Emitter

### Responsibility

Convert visitor behavior into structured events.

Example:

```json
{
  "event_id": "uuid",
  "store_id": "store_001",
  "event_type": "zone_enter",
  "person_id": "123",
  "zone_id": "billing",
  "confidence": 0.92,
  "timestamp": "2026-06-03T10:00:00Z"
}
```

---

# API Design

## FastAPI

Chosen because:

- High Performance
- Automatic OpenAPI Docs
- Strong Validation
- Easy Testing

Swagger:

```text
http://localhost:8000/docs
```

---

# Database Design

## PostgreSQL

Chosen because:

- Production Grade
- ACID Compliance
- Structured Queries
- Analytics Friendly

---

## Events Table

Stores:

- Visitor Events
- Zone Events
- Entry/Exit Events

---

## Anomalies Table

Stores:

- Dead Zones
- Camera Issues
- Queue Issues
- Future Operational Alerts

---

# Analytics Design

## Metrics Endpoint

Returns:

- Unique Visitors
- Staff Count
- Conversion Rate
- Avg Dwell Time
- Queue Depth

---

## Funnel Endpoint

Tracks customer progression:

```text
Entrance
 ↓
Zone A
 ↓
Zone B
 ↓
Billing
```

Used to identify customer drop-offs.

---

## Heatmap Endpoint

Ranks zones based on:

- Visits
- Dwell Time

Produces heat score.

---

## Anomaly Endpoint

Returns:

- Severity
- Type
- Suggested Action

---

# Scalability Considerations

Current Version:

- Single Video Source
- Single Store

Future Version:

- Multi-Camera Support
- Multi-Store Support
- Kafka Event Streaming
- Redis Caching
- Horizontal Scaling

---

# AI-Assisted Decisions

AI was used for:

1. Event Schema Review
2. API Design Validation
3. Edge Case Discovery
4. Testing Strategy
5. Documentation Refinement

All final implementation decisions were reviewed and manually integrated.

---

# Known Limitations

1. Tracker is centroid-based rather than ByteTrack.
2. Staff classification is heuristic-based.
3. Queue analytics are simplified.
4. Multi-camera re-identification is not implemented.

---

# Future Roadmap

## Computer Vision

- ByteTrack
- DeepSORT
- StrongSORT

## Retail Analytics

- Product Interaction Detection
- Customer Journey Analytics
- POS Correlation

## Platform

- Cloud Deployment
- Event Streaming
- Real-Time Alerting
- Multi-Store Aggregation