from typing import Annotated

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect

from app.api.schemas import JobStateOut
from app.api.v1.deps import get_job_repository, get_ws_manager
from app.api.v1.manager import ConnectionManager
from app.database.repository import JobStateRepository

router = APIRouter(tags=["WebSocket"])


JobRepository = Annotated[
    JobStateRepository,
    Depends(get_job_repository),
]


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    repo: JobRepository,
    ws_manager: ConnectionManager = Depends(get_ws_manager),
) -> None:
    await websocket.accept()
    subscriptions: set[str] = set()

    try:
        while True:
            # Client must send {"action": "subscribe", "job_id": "123"}
            data = await websocket.receive_json()

            if data.get("action") == "subscribe" and "job_id" in data:
                job_id = data["job_id"]

                # Fetch current DB state if available
                job_state = await repo.get_by_id(job_id)

                if job_state:
                    state_out = JobStateOut.model_validate(job_state)
                    await websocket.send_text(state_out.model_dump_json())

                    # If already finished, one shot push then close
                    if job_state.progress == 100:
                        await websocket.close()
                        return

                # Register subscription
                subscriptions.add(job_id)
                await ws_manager.subscribe(job_id, websocket)

    except WebSocketDisconnect:
        for job_id in subscriptions:
            await ws_manager.unsubscribe(job_id, websocket)
    except Exception:
        # Catch JSON decode errors or format issues
        for job_id in subscriptions:
            await ws_manager.unsubscribe(job_id, websocket)
        await websocket.close()
