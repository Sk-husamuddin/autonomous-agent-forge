import os
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import get_settings
from api.routers.health import router as health_router
from api.routers.research import router as research_router
from api.routers.codetest import router as codetest_router, set_main_loop
from db.indexes import setup_indexes

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("innogenesis")

settings = get_settings()

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "reports"))
RUNS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "runs"))
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(RUNS_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting InnoGenesis Unified Agent Suite Backend...")
    # Register main event loop for background WebSocket broadcasting
    set_main_loop(asyncio.get_running_loop())
    
    # Initialize MongoDB indexes for research agent
    try:
        setup_indexes()
        logger.info("MongoDB indexes verified.")
    except Exception as e:
        logger.warning(f"Could not initialize database indexes: {e}")
        
    yield
    logger.info("Shutting down InnoGenesis Unified Agent Suite Backend...")


def create_app() -> FastAPI:
    app = FastAPI(
        title="InnoGenesis 2026 — Unified Agent Suite API",
        description="Unified API server powering Autonomous Market Research Agent and DevSecOps Swarm Agent",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Static file serving for generated reports
    app.mount("/reports", StaticFiles(directory=REPORTS_DIR), name="reports")

    # CORS configuration
    origins = settings.origins_list
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=False if "*" in origins else True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount health check at /health and /api/health
    app.include_router(health_router)
    app.include_router(health_router, prefix="/api")

    # Mount Research Agent endpoints:
    # /api/research -> POST /api/research, GET /api/research/{job_id}
    # / -> POST /research, GET /research/{job_id}
    app.include_router(research_router, prefix="/api")
    app.include_router(research_router)

    # Mount DevSecOps Swarm / Code Testing Agent endpoints:
    # /api/codetest -> POST /api/codetest/run, GET /api/codetest/run/{run_id}, WS /api/codetest/run/{run_id}/stream, GET /api/codetest/runs
    # / -> POST /run, GET /run/{run_id}, WS /run/{run_id}/stream, GET /runs
    app.include_router(codetest_router, prefix="/api/codetest")
    app.include_router(codetest_router)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
