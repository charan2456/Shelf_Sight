from prometheus_client import Counter, Histogram
from starlette.middleware.base import BaseHTTPMiddleware
import time

# System performance metrics
REQUEST_COUNT = Counter("http_requests_total", "Total HTTP Requests", ["method", "endpoint"])
INFERENCE_LATENCY = Histogram("inference_latency_seconds", "Time spent in AI inference")

class TelemetryMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        
        # Track request
        REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
        
        response = await call_next(request)
        
        return response
