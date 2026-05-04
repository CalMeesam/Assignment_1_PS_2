import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine, Base
from app.routers.device_router import router as device_router

# ── Logging Setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan: runs on startup and shutdown ─────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Creates all DB tables on startup (if they don't exist).
    In production, use Alembic migrations instead.
    """
    logger.info("Starting up — creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables ready.")
    yield
    logger.info("Shutting down...")


# ── FastAPI App ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Device Config Notification API",
    description=(
        "Monitors devices for configuration changes (config_changed flag) "
        "and triggers JSON notifications via REST or real-time SSE stream."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(device_router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "deviceConfigNotification"}
