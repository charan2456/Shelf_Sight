# ShelfSight: AI Retail Planogram Analysis & Inventory API

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

ShelfSight is a production-grade Computer Vision API designed for high-density retail environments. It automates shelf inventory audits by detecting SKUs, analyzing planogram compliance, and identifying shelf gaps from high-resolution handheld images.

## Key Features

- **Dense Object Detection:** Optimized for tiny, overlapping objects using YOLOv8 fine-tuned on the SKU110K dataset.
- **Perspective Plane Projection:** Uses OpenCV homography to normalize angled phone photos into a flat "Planogram View" for higher measurement accuracy.
- **Gap Analysis Algorithm:** Automatically identifies "shelfglow" issues by detecting physical gaps between product clusters.
- **Production-Ready Backend:** Fully asynchronous FastAPI implementation with background processing and Pydantic v2 validation.
- **Containerized Implementation:** Multi-stage Docker build for easy deployment on AWS/Cloud platforms.

## Tech Stack

| Component | Technology |
|---|---|
| **Deep Learning** | PyTorch, YOLOv8 (Ultralytics) |
| **CV Engine** | OpenCV, scikit-image, Pillow |
| **API Framework** | FastAPI (Python 3.10+) |
| **Task Queue** | Python `asyncio` & BackgroundTasks |
| **Infrastructure** | Docker, Docker Compose |

## Architecture

ShelfSight follows a decoupled architecture where the API layer handles ingestion and validation, while the `ShelfProcessor` core manages the CV pipeline:

1. **Preprocessing:** CLAHE (Contrast Limited Adaptive Histogram Equalization) is applied via `scikit-image` to normalize exposure across uneven supermarket aisle lighting.
2. **Inference:** The YOLOv8 model generates bounding boxes and confidence scores.
3. **Geometry Engine:** A projective transformation is applied to calculate the real-world spatial density of products on the shelf.
4. **Reporting:** Returns structured JSON containing SKU counts, coordinate maps, and a `density_score`.

## Getting Started

### Prerequisites
- Docker & Docker Compose
- *OR* Python 3.10+

### Local Setup
```bash
# Clone the repository
git clone https://github.com/charan2456/ShelfSight.git
cd ShelfSight

# Build and run with Docker
docker-compose up --build
```

### API Usage
Send a POST request to `/analyze` with a shelf image:
```bash
curl -X 'POST' \
  'http://localhost:8000/analyze' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@shelf_photo.jpg;type=image/jpeg'
```

## Performance
- **Latency:** Average inference + processing time: ~350ms (p95 on CPU).
- **Inference Accuracy:** 0.61 mAP@.5 on SKU110K validation set.

## License
Distributed under the MIT License. See `LICENSE` for more information.
