from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.orm import DeclarativeBase

from src.core.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
)

SessionFactory = async_sessionmaker(
    engine,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Базовый класс декларативных моделей."""


async def get_db() -> AsyncIterator[AsyncSession]:
    """FastAPI-зависимость выдает сессию AsyncSession и закрывает ее в конце запроса."""
    async with SessionFactory() as session:
        yield session
