"""认证数据（users/departments/api_keys/operation_logs/cli_auth_sessions）云端 MySQL 会话。

认证表与职引（zhiyin_*）在同一个云端 MySQL test 库，故直接复用
server.utils.mysql_db 已就绪的 mysql_session（同一引擎/连接池），不另建。

- get_db_auth：FastAPI 依赖，认证相关路由注入用（与本地 PG 的 get_db 并存互不影响）。
- get_auth_session_context：Repository / 业务链路直接调用的上下文管理器，
  语义对齐 pg_manager.get_async_session_context（成功 commit、异常 rollback、finally close）。
- async_check_first_run_auth：替代 pg_manager.async_check_first_run，统计 MySQL users 行数。
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from server.utils.mysql_db import mysql_session


async def get_db_auth() -> AsyncIterator[AsyncSession]:
    """认证相关异步 MySQL 会话（FastAPI 依赖）"""
    if mysql_session is None:
        raise RuntimeError("MYSQL_URL 未配置，无法连接云端 MySQL")
    async with mysql_session() as session:
        yield session


@asynccontextmanager
async def get_auth_session_context() -> AsyncIterator[AsyncSession]:
    """认证 MySQL 会话上下文管理器（成功 commit、异常 rollback、finally close）"""
    if mysql_session is None:
        raise RuntimeError("MYSQL_URL 未配置，无法连接云端 MySQL")
    session = mysql_session()
    try:
        yield session
        await session.commit()
    except Exception as exc:
        await session.rollback()
        raise exc
    finally:
        await session.close()


async def async_check_first_run_auth() -> bool:
    """检查认证用户表是否为空（首次运行）——替代 pg_manager.async_check_first_run。

    User 延迟 import，避免 yuxi/server 包循环依赖。
    """
    from yuxi.storage.postgres.models_business import User

    async with get_auth_session_context() as session:
        result = await session.execute(select(func.count(User.id)))
        count = result.scalar() or 0
        return count == 0
