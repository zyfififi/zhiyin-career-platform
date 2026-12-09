"""Database session for the versioned job-matching snapshot in MySQL."""

import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from yuxi.storage.mysql.url import normalize_mysql_async_url

MATCHING_MYSQL_URL = os.getenv("MYSQL_URL", "")

if MATCHING_MYSQL_URL:
    matching_engine = create_async_engine(
        normalize_mysql_async_url(MATCHING_MYSQL_URL),
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_size=10,
        max_overflow=20,
    )
    matching_session = async_sessionmaker(
        bind=matching_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
else:
    matching_engine = None
    matching_session = None


async def get_matching_db():
    if matching_session is None:
        raise RuntimeError("MYSQL_URL is not configured")
    async with matching_session() as session:
        yield session
