"""Validation and normalization for SQLAlchemy's async MySQL URL."""

from __future__ import annotations


def normalize_mysql_async_url(url: str) -> str:
    """Return an ``mysql+aiomysql://`` URL or raise a clear configuration error."""

    value = (url or "").strip()
    if value.startswith("mysql://"):
        value = "mysql+aiomysql://" + value[len("mysql://") :]
    elif value.startswith("mysql+pymysql://"):
        value = "mysql+aiomysql://" + value[len("mysql+pymysql://") :]
    if not value.startswith("mysql+aiomysql://"):
        raise RuntimeError("MYSQL_URL 必须使用 mysql+aiomysql:// 驱动")
    return value


__all__ = ["normalize_mysql_async_url"]
