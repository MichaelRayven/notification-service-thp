from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel


class EventType(StrEnum):
    STARTED = "job.started"
    PROGRESS = "job.progress"
    FINISHED = "job.finished"


class EventPayload(BaseModel):
    status: str
    progress: int | None = None
    download_url: str | None = None

    # Allow extra fields
    model_config = {"extra": "allow"}


class EventIn(BaseModel):
    type: EventType
    product: str
    job_id: str
    timestamp: datetime
    payload: EventPayload


class JobStateOut(BaseModel):
    job_id: str
    product: str
    status: str
    progress: int | None
    download_url: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class SubscribeMessage(BaseModel):
    action: str
    job_id: str

    model_config = {"from_attributes": True}
