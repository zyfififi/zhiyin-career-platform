"""Migrate Zhiyin data from local PostgreSQL to cloud MySQL.

- Creates the 14 zhiyin_* tables in MySQL (via ZhiyinBase.metadata.create_all).
- Copies every row preserving original ids (keeps foreign keys intact).
- Credentials: MySQL password read from env MYSQL_PASSWORD (not hardcoded).
Run inside api-dev:  docker exec -e MYSQL_PASSWORD='...' api-dev python /app/scripts/migrate_zhiyin_to_mysql.py
"""

import json
import os
import sys
import time

sys.path.insert(0, "/app/package")

from sqlalchemy import create_engine, text  # noqa: E402
from yuxi.storage.postgres.models_zhiyin import ZhiyinBase  # noqa: E402

PG_URL = "postgresql+psycopg://user:password@db-host:3306/yuxi"
MY_HOST = "db-host"
MY_DB = "test"
MY_USER = "tzb"

# 主表在前，关联表在后（依赖 skills/jobs 的 id）
TABLES = [
    "zhiyin_positions",
    "zhiyin_skills",
    "zhiyin_companies",
    "zhiyin_user_profiles",
    "zhiyin_collection_sources",
    "zhiyin_collection_tasks",
    "zhiyin_collection_records",
    "zhiyin_learning_resources",
    "zhiyin_resumes",
    "zhiyin_match_results",
    "zhiyin_dashboard_snapshots",
    "zhiyin_jobs",
    "zhiyin_position_skills",
    "zhiyin_job_skills",
]

BATCH = 500


def _mysql_value(v):
    """Serialize Python values for MySQL: JSON columns need a string."""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return v


def main():
    password = os.getenv("MYSQL_PASSWORD")
    if not password:
        print("ERROR: MYSQL_PASSWORD not set")
        sys.exit(1)

    my_url = f"mysql+pymysql://user:password@db-host:3306/{MY_DB}?charset=utf8mb4"
    pg = create_engine(PG_URL, pool_pre_ping=True)
    my = create_engine(my_url, pool_pre_ping=True, pool_recycle=1800)

    t0 = time.time()
    print("Creating tables in MySQL...")
    ZhiyinBase.metadata.create_all(my)
    # 统一 utf8mb4，避免 4 字节 emoji 等字符写入报 Incorrect string value
    with my.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for t in TABLES:
            conn.execute(text(f"ALTER TABLE {t} CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()
    print("Tables created + utf8mb4 applied.\n")

    with pg.connect() as pg_conn, my.connect() as my_conn:
        # 幂等：清空云端表（先关外键检查），再以本地数据为准全量重灌
        my_conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in reversed(TABLES):
            my_conn.execute(text(f"TRUNCATE TABLE {table}"))
        my_conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        my_conn.commit()

        for table in TABLES:
            st = time.time()
            rows = pg_conn.execute(text(f"SELECT * FROM {table}")).mappings().all()
            if not rows:
                print(f"[{table}] 0 rows")
                continue
            cols = list(rows[0].keys())
            insert_sql = (
                f"INSERT INTO {table} ({', '.join(cols)}) "
                f"VALUES ({', '.join(['%s'] * len(cols))})"
            )
            total = 0
            for i in range(0, len(rows), BATCH):
                batch = rows[i : i + BATCH]
                values = [tuple(_mysql_value(r[c]) for c in cols) for r in batch]
                my_conn.exec_driver_sql(insert_sql, values)
                total += len(batch)
            ids = [r["id"] for r in rows if r.get("id") is not None]
            int_ids = [i for i in ids if isinstance(i, int)]
            if int_ids:
                my_conn.execute(text(f"ALTER TABLE {table} AUTO_INCREMENT = {max(int_ids) + 1}"))
            my_conn.commit()
            print(f"[{table}] {total} rows, max_id={max(ids) if ids else '-'} ({time.time() - st:.1f}s)")

    print(f"\nDone. Total {time.time() - t0:.1f}s")
    pg.dispose()
    my.dispose()


if __name__ == "__main__":
    main()
