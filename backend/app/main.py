from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.routes import router as v1_router
from app.core.config import get_settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    # Trigger Kaggle malicious-URL blocklist download in a background thread.
    # This runs once after startup and populates the local_threat_urls SQLite table.
    # If the download fails the server continues normally.
    import threading  # noqa: PLC0415
    def _load_blocklist() -> None:
        from app.core.config import get_settings  # noqa: PLC0415
        from app.core.database import SessionLocal  # noqa: PLC0415
        from app.services.threat_intel.blocklist_loader import load_kaggle_blocklist  # noqa: PLC0415
        s = get_settings()
        if not s.enable_local_blocklist:
            return
        with SessionLocal() as db:
            load_kaggle_blocklist(db, s)
    threading.Thread(target=_load_blocklist, daemon=True, name="blocklist-loader").start()
    yield


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Explainable SIH1454 phishing-domain intelligence MVP. "
        "Current build exposes backend foundation endpoints only."
    ),
    lifespan=lifespan,
)

app.include_router(v1_router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "status": "backend foundation running",
        "health": f"{settings.api_v1_prefix}/health",
        "model_info": f"{settings.api_v1_prefix}/model/info",
    }
