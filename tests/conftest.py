import httpx
import pytest_asyncio
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from database.connection import Settings
from main import app
from models.events import Event
from models.users import User


async def init_test_db() -> AsyncIOMotorClient:
    test_settings = Settings()
    test_settings.DATABASE_URL = "mongodb://localhost:27017/planner_test"
    client = AsyncIOMotorClient(test_settings.DATABASE_URL)
    await init_beanie(
        database=client.get_default_database(),
        document_models=[Event, User],
    )
    return client


@pytest_asyncio.fixture(scope="function")
async def default_client():
    client = await init_test_db()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://app",
        follow_redirects=True,
    ) as async_client:
        yield async_client
    client.close()