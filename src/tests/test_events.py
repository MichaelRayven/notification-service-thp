import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_post_event_started(client: AsyncClient) -> None:
    payload = {
        "type": "job.started",
        "product": "report",
        "job_id": "test-123",
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "started"},
    }

    response = await client.post("/api/v1/events", json=payload)
    assert response.status_code == 200
    assert response.json() == {"ok": True}


@pytest.mark.anyio
async def test_post_event_unknown_type(client: AsyncClient) -> None:
    payload = {
        "type": "job.wat",
        "product": "report",
        "job_id": "test-123",
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "started"},
    }

    response = await client.post("/api/v1/events", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.anyio
async def test_post_event_missing_field(client: AsyncClient) -> None:
    payload = {
        "type": "job.started",
        "product": "report",
        # missing job_id
        "timestamp": "2026-03-19T10:00:00Z",
        "payload": {"status": "started"},
    }

    response = await client.post("/api/v1/events", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()
