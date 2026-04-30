import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 — register models
from app.db.session import Base
from app.core.audit import log_event, verify_chain


@pytest_asyncio.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_log_and_verify(db):
    await log_event(db, event_type="test_event", details={"key": "value"}, execution_id="exec-1")
    await log_event(db, event_type="step_started", details={"step": "s1"}, execution_id="exec-1")
    await db.commit()

    errors = await verify_chain(db, "exec-1")
    assert errors == [], f"Chain verification failed: {errors}"


@pytest.mark.asyncio
async def test_chain_has_unique_hashes(db):
    e1 = await log_event(db, event_type="evt_a", details={}, execution_id="exec-2")
    e2 = await log_event(db, event_type="evt_b", details={}, execution_id="exec-2")
    await db.commit()
    assert e1.entry_hash != e2.entry_hash
    assert e2.prev_hash == e1.entry_hash
