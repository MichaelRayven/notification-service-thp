from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel


class EventType(StrEnum):
    STARTED = "job.started"
    PROGRESS = "job.progress"
    FINISHED = "job.finished"


class EventPayload(BaseModel):
    status: str | None = None
    progress: int | None = None
    model_config = {"extra": "allow"}


class EventIn(BaseModel):
    type: EventType
    product: str
    job_id: str
    timestamp: datetime
    payload: EventPayload | dict[str, Any]


class JobStateOut(BaseModel):
    job_id: str
    product: str
    status: str
    progress: int | None
    updated_at: datetime

    model_config = {"from_attributes": True}
