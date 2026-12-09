"""把本地 PostgreSQL 中所有 position 的 salary_trend / salary_ranges / demand_trend / trend_forecast
同步到远端 MySQL test 库（按 business_id 对齐 — 覆盖远端已有岗位的 4 个字段）。

之前的 migrate_local_extras_to_remote 只插入了「本地独有」的岗位，没动远端已有的 37 个。
现在补齐：让远端所有岗位都有完整的 4 个数据字段。
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

import pymysql
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


LOCAL_URL  = os.environ["POSTGRES_URL"]
REMOTE_URL = os.environ["REMOTE_MYSQL_URL"]


def _jsonb(v):
    if v is None:
        return None
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, str):
        return v
    return str(v)


def _parse_mysql_url(url: str) -> dict:
    from urllib.parse import urlparse
    u = urlparse(url.replace("mysql://", "http://"))
    return {"host": u.hostname, "port": u.port or 3306, "user": u.username, "password": u.password,
            "database": (u.path or "").lstrip("/") or "test", "charset": "utf8mb4"}


async def load_local_salary_fields():
    engine = create_async_engine(LOCAL_URL, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as s:
        rows = (await s.execute(text("""
            SELECT business_id, salary_trend, salary_ranges, demand_trend, trend_forecast
            FROM zhiyin_positions
            WHERE salary_trend IS NOT NULL OR salary_ranges IS NOT NULL
                 OR demand_trend IS NOT NULL OR trend_forecast IS NOT NULL
        """))).all()
    await engine.dispose()
    return [
        {"business_id": r[0], "salary_trend": r[1], "salary_ranges": r[2],
         "demand_trend": r[3], "trend_forecast": r[4]}
        for r in rows
    ]


def main_sync():
    print("[1/2] Load local salary/demand/trend data...")
    data = asyncio.run(load_local_salary_fields())
    print(f"  loaded {len(data)} positions with new fields")

    cfg = _parse_mysql_url(REMOTE_URL)
    conn = pymysql.connect(**cfg, autocommit=False)
    try:
        with conn.cursor() as cur:
            updated = 0
            sql = """UPDATE zhiyin_positions
                     SET salary_trend   = %s,
                         salary_ranges  = %s,
                         demand_trend   = %s,
                         trend_forecast = %s
                     WHERE business_id = %s"""
            for row in data:
                params = (
                    _jsonb(row["salary_trend"]),
                    _jsonb(row["salary_ranges"]),
                    _jsonb(row["demand_trend"]),
                    _jsonb(row["trend_forecast"]),
                    row["business_id"],
                )
                cur.execute(sql, params)
                updated += cur.rowcount
        conn.commit()
        print(f"[2/2] Updated {updated} positions on remote")
        print("Done.")
    finally:
        conn.close()


if __name__ == "__main__":
    main_sync()