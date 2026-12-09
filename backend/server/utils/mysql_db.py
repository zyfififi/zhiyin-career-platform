"""Cloud MySQL session for Zhiyin data and production persistence."""

import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from yuxi.storage.mysql.url import normalize_mysql_async_url

MYSQL_URL = os.getenv("MYSQL_URL", "")

if MYSQL_URL:
    mysql_engine = create_async_engine(
        normalize_mysql_async_url(MYSQL_URL),
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_size=10,
        max_overflow=20,
    )
    mysql_session = async_sessionmaker(
        bind=mysql_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
else:
    mysql_engine = None
    mysql_session = None


async def get_db_mysql():
    """职引业务异步 MySQL 会话"""
    if mysql_session is None:
        raise RuntimeError("MYSQL_URL 未配置，无法连接云端 MySQL")
    async with mysql_session() as session:
        yield session
