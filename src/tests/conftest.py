from typing import TYPE_CHECKING

import pytest
from alembic import command
from alembic.config import Config
from httpx import AsyncClient
from httpx_ws.transport import ASGIWebSocketTransport
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    AsyncTransaction,
    create_async_engine,
)

from app.database.session import get_session
from app.main import app

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

TEST_DATABASE_URL = (
    "postgresql+asyncpg://postgres:postgres@localhost:5432/notifications_test"
)


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
async def run_migrations():
    """
    Run Alembic migrations using the same engine as the tests.
    """
    engine = create_async_engine(TEST_DATABASE_URL)

    alembic_cfg = Config("alembic.ini")

    def __execute_upgrade(connection):
        alembic_cfg.attributes["connection"] = connection
        command.upgrade(alembic_cfg, "head")

    def __execute_downgrade(connection):
        alembic_cfg.attributes["connection"] = connection
        command.downgrade(alembic_cfg, "base")

    async with engine.begin() as conn:
        await conn.run_sync(__execute_upgrade)

    yield

    async with engine.begin() as conn:
        await conn.run_sync(__execute_downgrade)

    await engine.dispose()


@pytest.fixture(scope="session")
async def test_engine() -> AsyncGenerator[AsyncEngine]:
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="session")
async def connection(test_engine: AsyncEngine) -> AsyncGenerator[AsyncConnection]:
    async with test_engine.connect() as conn:
        yield conn


@pytest.fixture
async def transaction(
    connection: AsyncConnection,
) -> AsyncGenerator[AsyncTransaction]:
    async with connection.begin() as transaction:
        yield transaction


@pytest.fixture
async def session(
    connection: AsyncConnection, transaction: AsyncTransaction
) -> AsyncGenerator[AsyncSession]:
    async_session = AsyncSession(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    yield async_session

    await transaction.rollback()


@pytest.fixture
async def client(session: AsyncSession) -> AsyncGenerator[AsyncClient]:
    """Get HTTPX client for API testing."""

    async def override_get_async_session() -> "AsyncGenerator[AsyncSession]":
        yield session

    app.dependency_overrides[get_session] = override_get_async_session

    async with AsyncClient(
        transport=ASGIWebSocketTransport(app=app), base_url="http://test"
    ) as c:
        yield c

    app.dependency_overrides.pop(get_session, None)
