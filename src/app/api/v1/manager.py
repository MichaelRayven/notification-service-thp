import asyncio
from collections import defaultdict

from fastapi import WebSocket

from src.app.api.schemas import JobStateOut


class ConnectionManager:
    def __init__(self) -> None:
        # Map job_id to a set of active WebSocket connections
        self.active_connections: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def subscribe(self, job_id: str, websocket: WebSocket) -> None:
        async with self._lock:
            self.active_connections[job_id].add(websocket)

    async def unsubscribe(self, job_id: str, websocket: WebSocket) -> None:
        async with self._lock:
            if job_id in self.active_connections:
                self.active_connections[job_id].discard(websocket)
                if not self.active_connections[job_id]:
                    del self.active_connections[job_id]

    async def unsubscribe_all(self, websocket: WebSocket) -> None:
        """Remove a websocket connection from all subscriptions."""
        async with self._lock:
            empty_jobs = []
            for job_id, connections in self.active_connections.items():
                if websocket in connections:
                    connections.discard(websocket)
                    if not connections:
                        empty_jobs.append(job_id)

            for job_id in empty_jobs:
                del self.active_connections[job_id]

    async def broadcast(self, job_id: str, state: JobStateOut) -> None:
        """Push the state payload to all clients subscribed to this job_id."""
        async with self._lock:
            websockets = self.active_connections.get(job_id, set()).copy()

        if not websockets:
            return

        payload = state.model_dump_json()

        # Send concurrently to all connected clients
        await asyncio.gather(
            *(ws.send_text(payload) for ws in websockets),
            return_exceptions=True,
        )


manager = ConnectionManager()
