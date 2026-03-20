from fastapi import APIRouter, status

from src.app.api.v1.routers.events import router as event_router
from src.app.api.v1.routers.ws import router as ws_router

router = APIRouter(prefix="/api/v1", tags=["v1"])

router.include_router(ws_router)
router.include_router(event_router)


@router.get("/healthcheck", status_code=status.HTTP_204_NO_CONTENT, tags=["System"])
async def healthcheck() -> None:
    """Readiness probe"""
    return
