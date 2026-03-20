from fastapi import APIRouter, Depends, status

from src.app.api.schemas import EventIn
from src.app.api.v1.deps import get_notification_service
from src.app.api.v1.service import NotificationService

router = APIRouter(tags=["Events"])


@router.post("/events", status_code=status.HTTP_200_OK)
async def create_event(
    event: EventIn,
    service: NotificationService = Depends(get_notification_service),
) -> dict[str, bool]:
    await service.process_event(event)
    return {"ok": True}
