import json
import logging
import time
import uuid

from prometheus_client import Counter, Histogram
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

logger = logging.getLogger("comercio.audit")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

logger.propagate = False

REQUESTS = Counter(
    "chatbot_requests_total",
    "Total de solicitudes",
    ["method", "endpoint", "status"]
)

LATENCY = Histogram(
    "chatbot_request_duration_seconds",
    "Latencia de solicitudes",
    ["endpoint"]
)

def configure_monitoring(app):

    @app.middleware("http")
    async def monitor(request, call_next):
        start = time.perf_counter()
        request_id = str(uuid.uuid4())
        status = 500

        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response

        finally:
            duration = time.perf_counter() - start

            route = request.scope.get("route")
            endpoint = getattr(route, "path", "unknown")

            if endpoint != "/metrics":
                REQUESTS.labels(
                    request.method, endpoint, str(status)
                ).inc()

                LATENCY.labels(endpoint).observe(duration)

                logger.info(json.dumps({
                    "event": "http_request",
                    "timestamp": time.time(),
                    "request_id": request_id,
                    "method": request.method,
                    "endpoint": endpoint,
                    "status": status,
                    "latency_ms": round(duration * 1000, 3)
                }))

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(
            generate_latest(),
            media_type=CONTENT_TYPE_LATEST
        )
