# CHOICES.md

# Engineering Decisions and Trade-Offs

This document explains the major technical decisions made during development, alternatives considered, trade-offs evaluated, and the reasoning behind final implementation choices.

---

# Decision 1: Person Detection Model

## Problem

The system must reliably detect people from CCTV footage.

---

## Options Considered

### Option A: YOLOv8

Pros:

- High accuracy
- Mature ecosystem
- Easy Python integration
- Strong community support
- Good CPU performance

Cons:

- Heavier than traditional detectors

---

### Option B: MediaPipe

Pros:

- Lightweight

Cons:

- Less suitable for crowded retail environments
- Limited flexibility

---

### Option C: RT-DETR

Pros:

- Strong accuracy

Cons:

- Higher complexity
- More difficult local deployment

---

## Final Choice

### YOLOv8

Reason:

The challenge rewards complete systems rather than experimentation with cutting-edge models.

YOLOv8 offered the best balance between:

- Accuracy
- Simplicity
- Reliability
- Development speed

---

# Decision 2: Tracking Strategy

## Problem

A visitor must maintain identity across frames.

---

## Options Considered

### Option A: ByteTrack

Pros:

- Industry standard
- Robust identity preservation

Cons:

- Additional integration complexity
- Higher development effort

---

### Option B: DeepSORT

Pros:

- Re-identification support

Cons:

- Requires appearance embeddings
- More computationally expensive

---

### Option C: Centroid Tracker

Pros:

- Lightweight
- Easy to debug
- Fast implementation

Cons:

- Identity loss possible after occlusion
- Less robust than ByteTrack

---

## Final Choice

### Centroid-Based Tracking

Reason:

The objective was to build a complete end-to-end pipeline under challenge constraints.

The centroid tracker was sufficient to validate:

- Event generation
- Funnel analytics
- Heatmaps
- Conversion metrics

Future production deployments should replace this component with ByteTrack.

---

# Decision 3: Foot-Point Based Zone Detection

## Problem

Bounding box centers often trigger incorrect zone events near boundaries.

---

## Alternatives

### Bounding Box Center

Pros:

- Easy implementation

Cons:

- False zone triggers

---

### Foot-Point Location

Pros:

- Better approximation of physical location
- More reliable for retail environments

Cons:

- Slightly more processing

---

## Final Choice

### Foot-Point Based Detection

Reason:

Retail analytics depend on actual customer position rather than visual center of a bounding box.

This significantly reduced zone classification errors.

---

# Decision 4: Event-Driven Architecture

## Problem

How should movement data be represented?

---

## Alternative A

Store only aggregated metrics.

Pros:

- Simple

Cons:

- Limited flexibility
- Difficult to debug

---

## Alternative B

Store individual events.

Pros:

- Fully auditable
- Reusable analytics
- Easier future expansion

Cons:

- Larger storage requirements

---

## Final Choice

### Event-Based Architecture

Reason:

Events create a reusable foundation for:

- Funnel Analytics
- Heatmaps
- Dwell Time
- Queue Analytics
- Future Machine Learning Models

---

# Decision 5: FastAPI

## Problem

Need a production-style ingestion API.

---

## Alternatives

### Flask

Pros:

- Simple

Cons:

- Additional setup for validation and docs

---

### Django

Pros:

- Full framework

Cons:

- Overkill for challenge scope

---

### FastAPI

Pros:

- Automatic OpenAPI Docs
- Strong Validation
- High Performance
- Modern Architecture

Cons:

- Learning curve for beginners

---

## Final Choice

### FastAPI

Reason:

FastAPI provided:

- Built-in validation
- Swagger UI
- Cleaner API contracts
- Better developer experience

---

# Decision 6: PostgreSQL

## Problem

Need reliable event storage.

---

## Alternatives

### In-Memory Storage

Pros:

- Very simple

Cons:

- Data loss

---

### SQLite

Pros:

- Lightweight

Cons:

- Limited production scalability

---

### PostgreSQL

Pros:

- Production-grade
- ACID compliant
- Strong analytical capabilities

Cons:

- Additional setup

---

## Final Choice

### PostgreSQL

Reason:

Closer to real-world architecture and supports future scalability.

---

# Decision 7: Streamlit Dashboard

## Problem

Need rapid visualization layer.

---

## Alternatives

### React Frontend

Pros:

- Highly customizable

Cons:

- Higher development time

---

### Grafana

Pros:

- Strong monitoring

Cons:

- Less flexible for challenge requirements

---

### Streamlit

Pros:

- Fast development
- Python-native
- Easy API integration

Cons:

- Less customizable than React

---

## Final Choice

### Streamlit

Reason:

Allowed focus on analytics rather than frontend engineering.

---

# Decision 8: Staff Exclusion

## Problem

Employees should not influence customer metrics.

---

## Alternatives

### Include Everyone

Pros:

- Easy

Cons:

- Incorrect business metrics

---

### Staff Classification

Pros:

- Cleaner analytics
- Better conversion calculations

Cons:

- Additional logic required

---

## Final Choice

### Staff Classification

Reason:

Conversion metrics become significantly more meaningful when staff activity is excluded.

---

# AI-Assisted Decisions

AI tools were used to:

- Compare detection approaches
- Review event schema designs
- Suggest edge cases
- Improve test coverage
- Validate API contracts
- Improve documentation quality

AI suggestions were treated as recommendations and manually evaluated before implementation.

---

# Key Trade-Off Summary

| Decision | Chosen | Alternative Deferred |
|-----------|---------|---------------------|
| Detection | YOLOv8 | RT-DETR |
| Tracking | Centroid Tracker | ByteTrack |
| API | FastAPI | Flask |
| Database | PostgreSQL | SQLite |
| Dashboard | Streamlit | React |
| Zone Logic | Foot-Point | Centroid |
| Analytics | Event Driven | Aggregated Storage |

---

# Production Roadmap

Future improvements include:

## Computer Vision

- ByteTrack
- DeepSORT
- Multi-Camera Tracking
- Group Detection

## Retail Intelligence

- Queue Forecasting
- POS Integration
- Product Interaction Detection
- Customer Journey Modeling

## Platform

- Kafka Event Streaming
- Redis Caching
- Cloud Deployment
- Multi-Store Aggregation

---

# Final Reflection

The primary goal was not to optimize a single component but to build a complete, reliable, end-to-end retail intelligence platform.

The final system prioritizes:

- Working functionality
- Clear architecture
- Production-aware design
- Extensibility
- Business relevance

while maintaining simplicity appropriate for challenge timelines.