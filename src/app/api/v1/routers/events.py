from fastapi import APIRouter, Depends, HTTPException, status

from app.api.schemas import EventIn, EventType
from app.api.v1.deps import get_notification_service
from app.api.v1.service import NotificationService

router = APIRouter(tags=["Events"])


@router.post("/events", status_code=status.HTTP_200_OK)
async def create_event(
    event: EventIn,
    service: NotificationService = Depends(get_notification_service),
) -> dict[str, bool]:
    # Reject unknown event types explicitly
    try:
        EventType(event.type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown event type: {event.type}",
        ) from None

    await service.process_event(event)
    return {"ok": True}
