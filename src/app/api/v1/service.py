from app.api.schemas import EventIn, JobStateOut
from app.api.v1.manager import ConnectionManager
from app.database.models import JobState
from app.database.repository import JobStateRepository


class NotificationService:
    def __init__(self, repo: JobStateRepository, ws_manager: ConnectionManager) -> None:
        self.repo = repo
        self.ws_manager = ws_manager

    async def process_event(self, event: EventIn) -> JobStateOut:
        job_state = await self.repo.get_by_id(event.job_id)

        if not job_state:
            job_state = JobState(
                job_id=event.job_id,
                product=event.product,
                status=event.payload.status,
                progress=event.payload.progress,
                download_url=event.payload.download_url,
            )
            job_state = await self.repo.add(job_state)
        else:
            job_state.status = event.payload.status
            job_state.progress = event.payload.progress
            job_state.download_url = event.payload.download_url

            job_state = await self.repo.update(job_state)

        state_out = JobStateOut.model_validate(job_state)

        # Push update to WebSocket clients
        await self.ws_manager.broadcast(event.job_id, state_out)

        return state_out
