"""MySQL database manager for the production Zhiyin deployment.

The application historically exposed this object as ``pg_manager`` and many
repositories still import the old compatibility path.  The implementation is
now deliberately MySQL-first: it accepts only ``MYSQL_URL`` and uses one
SQLAlchemy async engine for business, knowledge, Zhiyin and matching tables.

Schema reconciliation is additive.  ``create_all`` creates missing tables and
the column pass adds model columns that are absent from an existing database;
it never drops data or silently rewrites incompatible column types.
"""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager

from sqlalchemy import inspect, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.schema import CreateColumn

from yuxi.storage.matching_models import MatchingBase
from yuxi.storage.mysql.url import normalize_mysql_async_url
from yuxi.storage.postgres.models_business import Base as BusinessBase
from yuxi.storage.postgres.models_knowledge import Base as KnowledgeBase
from yuxi.storage.postgres.models_zhiyin import ZhiyinBase
from yuxi.utils import logger
from yuxi.utils.singleton import SingletonMeta


class MySQLManager(metaclass=SingletonMeta):
    """Own the single production MySQL connection and schema lifecycle."""

    DATABASE_URL_ENV = "MYSQL_URL"

    def __init__(self) -> None:
        self.async_engine = None
        self.AsyncSession = None
        # Kept as a compatibility attribute for older tests/integrations.  It
        # must never be used to create a PostgreSQL connection.
        self.langgraph_pool = None
        self.langgraph_checkpointer = None
        self._initialized = False

    def initialize(self) -> None:
        if self._initialized:
            return

        db_url = os.getenv(self.DATABASE_URL_ENV, "").strip()
        if not db_url:
            raise RuntimeError("MYSQL_URL 未配置，生产环境拒绝回退到 PostgreSQL 或 SQLite")
        db_url = normalize_mysql_async_url(db_url)

        self.async_engine = create_async_engine(
            db_url,
            json_serializer=lambda value: json.dumps(value, ensure_ascii=False),
            json_deserializer=json.loads,
            pool_pre_ping=True,
            pool_recycle=1800,
            pool_size=10,
            max_overflow=20,
        )
        self.AsyncSession = async_sessionmaker(
            bind=self.async_engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        self._initialized = True
        logger.info("MySQL manager initialized for the production database")

    def _check_initialized(self) -> None:
        if not self._initialized or self.async_engine is None or self.AsyncSession is None:
            raise RuntimeError("MySQL manager 未初始化，请先配置 MYSQL_URL")

    async def _create_metadata(self, metadata) -> None:
        self._check_initialized()
        async with self.async_engine.begin() as conn:
            await conn.run_sync(metadata.create_all)

    @staticmethod
    def _add_missing_columns(sync_conn, metadata) -> None:
        """Add only model columns absent from an existing table.

        This intentionally does not drop or alter columns.  Destructive or
        type-changing migrations belong in reviewed, versioned migrations and
        must be backed up before execution.
        """
        inspector = inspect(sync_conn)
        table_names = set(inspector.get_table_names())
        preparer = sync_conn.dialect.identifier_preparer
        for table in metadata.sorted_tables:
            if table.name not in table_names:
                continue
            existing = {column["name"] for column in inspector.get_columns(table.name)}
            for column in table.columns:
                if column.name in existing:
                    continue
                column_sql = str(CreateColumn(column).compile(dialect=sync_conn.dialect))
                table_sql = preparer.quote(table.name)
                # Adding a new NOT NULL column without a server default fails
                # on a non-empty legacy table.  Keep startup additive and
                # data-safe: add that one column as nullable, then let normal
                # application writes populate it.  Empty tables retain the
                # model's stricter NOT NULL declaration.
                if not column.nullable and column.server_default is None:
                    has_rows = sync_conn.exec_driver_sql(f"SELECT 1 FROM {table_sql} LIMIT 1").first() is not None
                    if has_rows:
                        column_sql = column_sql.replace(" NOT NULL", " NULL", 1)
                        logger.warning(
                            f"Adding required MySQL column {table.name}.{column.name} as NULL because the existing "
                            "table is non-empty; backfill and tighten it in a reviewed migration."
                        )
                sync_conn.exec_driver_sql(f"ALTER TABLE {table_sql} ADD COLUMN {column_sql}")

    async def _ensure_metadata(self, metadata) -> None:
        self._check_initialized()
        # Make the production schema deterministic for Chinese text and
        # foreign-key behavior even when the database's default charset is
        # inherited from an older 宝塔 installation.
        for table in metadata.tables.values():
            table.kwargs.setdefault("mysql_engine", "InnoDB")
            table.kwargs.setdefault("mysql_charset", "utf8mb4")
            table.kwargs.setdefault("mysql_collate", "utf8mb4_unicode_ci")
        async with self.async_engine.begin() as conn:
            await conn.run_sync(metadata.create_all)
            await conn.run_sync(self._add_missing_columns, metadata)

    async def create_tables(self) -> None:
        # KnowledgeBase.metadata shares the business declarative Base, so it
        # already contains both business and knowledge models.
        await self._ensure_metadata(KnowledgeBase.metadata)
        await self._ensure_metadata(ZhiyinBase.metadata)
        await self._ensure_metadata(MatchingBase.metadata)
        logger.info("MySQL tables created/checked (business + knowledge + zhiyin + matching)")

    async def create_business_tables(self) -> None:
        await self._ensure_metadata(BusinessBase.metadata)
        logger.info("MySQL business tables created/checked")

    async def ensure_business_schema(self) -> None:
        await self._ensure_metadata(BusinessBase.metadata)

    async def ensure_knowledge_schema(self) -> None:
        await self._ensure_metadata(KnowledgeBase.metadata)

    async def ensure_zhiyin_schema(self) -> None:
        await self._ensure_metadata(ZhiyinBase.metadata)

    async def drop_tables(self) -> None:
        """Drop all application tables only when an explicit test calls it."""
        self._check_initialized()
        async with self.async_engine.begin() as conn:
            await conn.run_sync(MatchingBase.metadata.drop_all)
            await conn.run_sync(ZhiyinBase.metadata.drop_all)
            await conn.run_sync(KnowledgeBase.metadata.drop_all)
        logger.warning("MySQL application tables dropped by explicit request")

    @property
    def is_postgresql(self) -> bool:
        return False

    async def get_async_session(self) -> AsyncSession:
        self.initialize()
        return self.AsyncSession()

    @asynccontextmanager
    async def get_async_session_context(self):
        self.initialize()
        session = self.AsyncSession()
        try:
            yield session
            await session.commit()
        except Exception as exc:
            await session.rollback()
            logger.error(f"MySQL async operation failed: {exc}")
            raise
        finally:
            await session.close()

    async def async_check_first_run(self) -> bool:
        from yuxi.storage.postgres.models_business import User

        self._check_initialized()
        async with self.get_async_session_context() as session:
            count = await session.scalar(select(User.id).limit(1))
            return count is None

    async def setup_langgraph_checkpointer(self):
        """Create and initialize the MySQL LangGraph checkpointer."""
        self._check_initialized()
        if self.langgraph_checkpointer is None:
            from yuxi.storage.mysql.checkpoint import AsyncMySQLSaver

            self.langgraph_checkpointer = AsyncMySQLSaver(self.async_engine)
            await self.langgraph_checkpointer.setup()
        return self.langgraph_checkpointer

    async def close(self) -> None:
        if self.langgraph_checkpointer is not None:
            await self.langgraph_checkpointer.aclose()
            self.langgraph_checkpointer = None
        if self.async_engine is not None:
            await self.async_engine.dispose()
        self.async_engine = None
        self.AsyncSession = None
        self._initialized = False

    async def commit(self) -> None:
        # Kept for compatibility; repository contexts commit automatically.
        self._check_initialized()


mysql_manager = MySQLManager()
