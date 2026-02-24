from fastapi import FastAPI
from app.api.routes import router
from app.core.config import settings
from app.core.database import engine, Base
import logging

# Initialize database schema
Base.metadata.create_all(bind=engine)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.api.middleware import TelemetryMiddleware
from prometheus_client import make_asgi_app

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Retail AI & Planogram Analytics Platform"
)

# Prometheus Telemetry
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
app.add_middleware(TelemetryMiddleware)

app.include_router(router, prefix=settings.API_V1_STR)

@app.get("/health")
async def health():
    return {"status": "operational", "version": settings.VERSION}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
