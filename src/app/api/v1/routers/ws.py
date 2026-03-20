from typing import Annotated

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from src.app.api.schemas import JobStateOut, SubscribeMessage
from src.app.api.v1.deps import get_job_repository, get_ws_manager
from src.app.api.v1.manager import ConnectionManager
from src.app.database.repository import JobStateRepository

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

    try:
        while True:
            try:
                data = await websocket.receive_json()
                message = SubscribeMessage.model_validate(data)
            except ValidationError:
                continue

            if message.action == "subscribe":
                job_id = message.job_id

                # Fetch current DB state if available
                job_state = await repo.get_by_id(job_id)

                if job_state:
                    state_out = JobStateOut.model_validate(job_state)
                    await websocket.send_text(state_out.model_dump_json())

                    # If already finished, one shot push then close
                    if job_state.status == "success":
                        break

                # Register subscription attached to this connection
                await ws_manager.subscribe(job_id, websocket)

    except WebSocketDisconnect:
        pass  # Normal disconnect from client
    except Exception:
        pass  # Catch JSON decode errors or format issues to close gracefully
    finally:
        # Guarantee cleanup on exit of this handler
        await ws_manager.unsubscribe_all(websocket)
        try:
            await websocket.close()
        except Exception:
            pass  # Ignore if it's already closed
