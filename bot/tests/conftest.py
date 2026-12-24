import asyncio
from alembic import command
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from config import settings
import pytest
from core.models import User
from core.models import Base
from pathlib import Path
from alembic.config import Config
@pytest.fixture
async def session():
    url = settings.TEST_DB_URL
    db_name = url.split('/')[-1]
    if "test" not in db_name:
          raise RuntimeError("База данных для теста должна содержать test в названий, нужно чтобы не потерять данные в основной бд")
    ini_path = Path(__file__).resolve().parents[2] / "alembic.ini"
    alembic_cfg = Config(str(ini_path))
    alembic_cfg.set_main_option("sqlalchemy.url", url)
    engine = create_async_engine(url)
    await asyncio.to_thread(command.upgrade, alembic_cfg, "head")


    async_session_maker = async_sessionmaker(bind=engine, expire_on_commit=False)
    async with async_session_maker() as session:
          
        yield session
    await asyncio.to_thread(command.downgrade, alembic_cfg, "base")

    await engine.dispose()


@pytest.fixture
async def create_user(session):
    user = User(telegram_id = 123456)
    session.add(user)
    await session.flush()
    return user
