from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.routes import router as v1_router
from app.core.config import get_settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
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
