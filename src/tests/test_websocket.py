import anyio
import pytest
from httpx import AsyncClient
from httpx_ws import aconnect_ws


@pytest.mark.anyio
async def test_websocket_subscribe_no_state(client: AsyncClient) -> None:
    async with aconnect_ws("/api/v1/ws", client=client) as websocket:
        await websocket.send_json({"action": "subscribe", "job_id": "unknown-123"})

        try:
            with anyio.fail_after(0.2):
                await websocket.receive_json()
            pytest.fail("Should not have received a message")
        except TimeoutError:
            pass  # This is the expected behavior


@pytest.mark.anyio
async def test_websocket_subscribe_existing_state(client: AsyncClient) -> None:
    payload = {
        "type": "job.started",
        "product": "report",
        "job_id": "known-123",
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "started", "progress": 10},
    }
    await client.post("/api/v1/events", json=payload)

    async with aconnect_ws("/api/v1/ws", client=client) as websocket:
        await websocket.send_json({"action": "subscribe", "job_id": "known-123"})

        # Should receive the immediate state
        data = await websocket.receive_json()
        assert data["job_id"] == "known-123"
        assert data["status"] == "started"
        assert data["progress"] == 10


@pytest.mark.anyio
async def test_websocket_download_url_passed(client: AsyncClient) -> None:
    payload = {
        "type": "job.finished",
        "product": "report",
        "job_id": "fin-123",
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "success", "download_url": "http://example.com/file.csv"},
    }
    await client.post("/api/v1/events", json=payload)

    async with aconnect_ws("/api/v1/ws", client=client) as websocket:
        await websocket.send_json({"action": "subscribe", "job_id": "fin-123"})

        # Should receive the immediate state
        data = await websocket.receive_json()
        assert data["job_id"] == "fin-123"
        assert data["status"] == "success"
        assert data["download_url"] == "http://example.com/file.csv"


@pytest.mark.anyio
async def test_websocket_closes_on_finished(client: AsyncClient) -> None:
    payload = {
        "type": "job.finished",
        "product": "report",
        "job_id": "fin-123",
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "success"},
    }
    await client.post("/api/v1/events", json=payload)

    async with aconnect_ws("/api/v1/ws", client=client) as websocket:
        await websocket.send_json({"action": "subscribe", "job_id": "fin-123"})

        # Should receive the immediate state
        data = await websocket.receive_json()
        assert data["job_id"] == "fin-123"
        assert data["status"] == "success"

        # # Next interaction should fail indicating closure
        from httpx_ws import WebSocketDisconnect

        with pytest.raises(WebSocketDisconnect):
            await websocket.receive_json()
