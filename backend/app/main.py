from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.connectors.bootstrap import bootstrap_connectors
from app.db.session import init_db
import app.models  # noqa: F401 — registers ORM models with Base.metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────
    logger.info(f"PixeSci backend starting — env={settings.APP_ENV} v{settings.APP_VERSION}")
    await init_db()
    logger.info("Database initialised")
    bootstrap_connectors()
    yield
    # ── Shutdown ─────────────────────────────────────────────
    logger.info("PixeSci backend shutting down")


app = FastAPI(
    title="PixeSci",
    description="Scientific workflow orchestration engine",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_ENV == "development" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420", "tauri://localhost"],  # Tauri dev + prod origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Unhandled error on {request.method} {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"data": None, "error": str(exc), "meta": {}},
    )


@app.get("/health", tags=["system"])
async def health() -> dict:
    return {
        "data": {"status": "ok", "version": settings.APP_VERSION, "env": settings.APP_ENV},
        "error": None,
        "meta": {},
    }


# ── Route registration ────────────────────────────────────────
from app.api.v1 import connectors, executions, workflows

app.include_router(workflows.router, prefix="/api/v1")
app.include_router(executions.router, prefix="/api/v1")
app.include_router(connectors.router, prefix="/api/v1")
# app.include_router(chat.router, prefix="/api/v1")      # Phase 3
# app.include_router(recorder.router, prefix="/api/v1")  # Phase 4
