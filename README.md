# AI Store Intelligence System

## Purplle Tech Challenge 2026 – Round 2

An end-to-end AI-powered Store Intelligence Platform that converts raw CCTV footage into actionable retail analytics.

The system processes store video feeds, detects and tracks visitors, generates structured retail events, stores them through a production-ready ingestion API, and exposes real-time business intelligence through analytics endpoints and a live dashboard.

---

# Business Problem

Modern e-commerce platforms track every customer interaction, session, click, and conversion.

Physical retail stores remain a data blind spot.

This project bridges that gap by converting CCTV footage into structured retail intelligence, enabling store operators to measure:

- Visitor Count
- Entry / Exit Flow
- Store Conversion Rate
- Zone Engagement
- Dwell Time
- Funnel Drop-Off
- Heatmaps
- Operational Anomalies

---

# Solution Overview

The platform transforms:

Raw CCTV Video
↓
Person Detection (YOLOv8)
↓
Visitor Tracking
↓
Zone Intelligence Engine
↓
Structured Store Events
↓
FastAPI Ingestion Layer
↓
PostgreSQL Event Store
↓
Analytics Engine
↓
Live Dashboard

---

# Key Features

## Detection Layer

- YOLOv8 Person Detection
- Bounding Box Extraction
- Confidence Scoring
- CPU-Friendly Frame Skipping
- Foot-Point Based Spatial Reasoning

---

## Tracking Layer

- Persistent Visitor IDs
- Entry / Exit Detection
- Visitor Movement Tracking
- Re-entry Handling Support

---

## Zone Intelligence

Store zones are configured through:

```json
{
  "entry_line": [...],
  "zones": [...]
}
```

Supported events:

- entry
- exit
- zone_enter
- zone_exit

Supported zones:

- Entrance
- Product Areas
- Billing
- Custom Store Sections

---

## Staff Exclusion

Staff are excluded from customer analytics.

Current implementation:

- Uniform Color Detection
- Persistent Staff Tagging

This prevents:

- Inflated Visitor Counts
- False Conversion Metrics
- Incorrect Dwell Calculations

---

## Event Streaming

The system generates structured events:

```json
{
  "event_id": "uuid",
  "store_id": "store_001",
  "event_type": "zone_enter",
  "person_id": "123",
  "zone_id": "billing",
  "confidence": 0.91,
  "timestamp": "2026-06-03T12:00:00Z"
}
```

Supported event types:

- entry
- exit
- zone_enter
- zone_exit
- queue_join
- queue_leave
- dead_zone
- stale_feed

---

# Analytics API

Built using FastAPI.

Swagger UI:

```text
http://localhost:8000/docs
```

---

## API Endpoints

### Health Check

```http
GET /health
```

---

### Event Ingestion

```http
POST /events/ingest
```

Features:

- Batch Ingestion
- Validation
- Partial Success Handling
- Idempotency

---

### Metrics

```http
GET /stores/{store_id}/metrics
```

Returns:

- Unique Visitors
- Staff Count
- Conversion Rate
- Average Dwell Time
- Peak Queue Depth
- Data Confidence

---

### Funnel

```http
GET /stores/{store_id}/funnel
```

Returns:

- Entrance Visitors
- Zone Visitors
- Billing Visitors
- Drop-Off Percentages

---

### Heatmap

```http
GET /stores/{store_id}/heatmap
```

Returns:

- Zone Popularity
- Visit Count
- Average Dwell
- Heat Score

---

### Anomalies

```http
GET /stores/{store_id}/anomalies
```

Returns:

- Active Anomalies
- Severity
- Suggested Action

---

# Dashboard

Built using Streamlit.

Dashboard URL:

```text
http://localhost:8501
```

Displays:

- Visitor Metrics
- Conversion Rate
- Funnel Analysis
- Heatmap Analytics
- Active Anomalies

Updates automatically as new events arrive.

---

# Architecture

```text
                 ┌────────────────────┐
                 │   CCTV Footage     │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ YOLOv8 Detection   │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Visitor Tracking   │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Zone Engine        │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Event Emitter      │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ FastAPI API        │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ PostgreSQL         │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Streamlit Dashboard│
                 └────────────────────┘
```

---

# Technology Stack

## Computer Vision

- YOLOv8
- OpenCV
- NumPy
- Shapely

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic

## Dashboard

- Streamlit
- Pandas

## Infrastructure

- Docker
- Docker Compose

---

# Project Structure

```text
store-intelligence/
│
├── app/
│   ├── routers/
│   ├── models.py
│   ├── database.py
│   └── main.py
│
├── pipeline/
│   ├── detector.py
│   ├── tracker.py
│   ├── staff.py
│   ├── zone_engine.py
│   ├── event_emitter.py
│   ├── pipeline.py
│   └── run.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── videos/
│   └── store_layout.json
│
├── tests/
│
├── docs/
│   ├── DESIGN.md
│   └── CHOICES.md
│
├── docker-compose.yml
├── Dockerfile.api
├── Dockerfile.pipeline
├── Dockerfile.dashboard
│
└── README.md
```

---

# Running the System

## Start All Services

```bash
docker compose up --build
```

This launches:

- FastAPI
- PostgreSQL
- Streamlit Dashboard
- Processing Pipeline

---

## Run Video Processing Pipeline

```bash
source .venv/bin/activate

python -m pipeline.run
```

Pipeline flow:

1. Read CCTV Video
2. Detect People
3. Track Visitors
4. Generate Events
5. Push Events to API
6. Update Dashboard Metrics

---

# Testing

Run:

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

Coverage includes:

- Event Ingestion
- Duplicate Handling
- Validation Failures
- Metrics Generation
- Funnel Analytics
- Heatmap Analytics
- Anomaly Detection

---
## Running on Custom Videos

Place any CCTV footage inside:

data/videos/

The system will automatically:

- Detect visitors
- Track movement
- Generate store events
- Update analytics
- Refresh dashboard

# AI-Assisted Development

AI tools were used for:

- Architecture Planning
- Event Schema Design
- API Contract Validation
- Edge Case Discovery
- Test Case Generation
- Documentation Refinement

All implementation decisions, debugging, integration, and validation were independently reviewed and executed.

---

# Production Considerations

Implemented:

- Dockerized Deployment
- Health Checks
- Structured Event Schema
- API Validation
- Idempotent Ingestion
- Staff Exclusion
- Confidence Scoring
- Modular Service Architecture

---

# Known Limitations

Current tracker uses centroid-based association.

Potential issue:

Visitor leaves frame
→ returns later
→ receives new ID

This can inflate visitor counts.

Future production versions should use:

- ByteTrack
- DeepSORT
- StrongSORT

for stronger re-identification.

---

# Future Enhancements

## Computer Vision

- ByteTrack Integration
- DeepSORT Re-ID
- Multi-Camera Tracking
- Group Detection
- Queue Analytics

## Retail Intelligence

- POS Transaction Correlation
- Product Interaction Detection
- Customer Journey Analytics
- Shelf Engagement Metrics

## Platform

- Kafka Event Streaming
- Redis Caching
- Horizontal Scaling
- Cloud Deployment
- Multi-Store Aggregation

---

# Conclusion

This project demonstrates a complete offline retail analytics pipeline that transforms raw CCTV footage into actionable business intelligence.

The system combines computer vision, event-driven architecture, real-time analytics, anomaly detection, and dashboarding into a deployable production-style solution while remaining lightweight enough to run locally through Docker Compose.