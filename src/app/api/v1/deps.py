from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.api.v1.manager import ConnectionManager, manager
from src.app.api.v1.service import NotificationService
from src.app.database.repository import JobStateRepository
from src.app.database.session import get_session


def get_job_repository(
    db: AsyncSession = Depends(get_session),
) -> JobStateRepository:
    return JobStateRepository(db)


def get_ws_manager() -> ConnectionManager:
    return manager


def get_notification_service(
    repo: JobStateRepository = Depends(get_job_repository),
    ws_manager: ConnectionManager = Depends(get_ws_manager),
) -> NotificationService:
    return NotificationService(repo, ws_manager)
