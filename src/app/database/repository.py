from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.database.models import JobState


class JobStateRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, job_id: str) -> JobState | None:
        stmt = select(JobState).where(JobState.job_id == job_id)
        return await self.db.scalar(stmt)

    async def add(self, job_state: JobState) -> JobState:
        self.db.add(job_state)
        await self.db.commit()
        await self.db.refresh(job_state)
        return job_state

    async def update(self, job_state: JobState) -> JobState:
        stmt = (
            update(JobState)
            .where(JobState.job_id == job_state.job_id)
            .values(
                status=job_state.status,
                progress=job_state.progress,
                product=job_state.product,
            )
        )
        await self.db.execute(stmt)
        await self.db.commit()
        await self.db.refresh(job_state)
        return job_state
