import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from api.dependencies import db_session as db
from main import app
from models.base import Base
import models


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession
)


@pytest.fixture(scope="session", autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session():
    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[db] = override_get_db
    async with AsyncClient(app=app, base_url="http://test/api/v1") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def test_task(db_session):
    task = models.TaskModel(
        name="Тестовое задание",
        description="Описание тестового задания",
        status="in_progress"
    )
    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)
    yield task
    await db_session.delete(task)
    await db_session.commit()
