import logging
import uuid
from fastapi import FastAPI, Request
from app.api.routes.auth import router as auth_router
from app.api.routes.feed import router as feed_router
from app.api.routes.health import router as health_router
from app.api.routes.objects import router as objects_router
from app.core.logging import configure_logging, request_id_ctx

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="AstroHub API", version="0.1.0")


@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    token = request_id_ctx.set(req_id)
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        return response
    finally:
        request_id_ctx.reset(token)


@app.on_event("startup")
def startup() -> None:
    logger.info("astrohub_startup", extra={"otel_hook": "ready_for_instrumentation"})


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(feed_router)
app.include_router(objects_router)
