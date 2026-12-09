"""Migrate users/auth data from local PostgreSQL to cloud MySQL.

- Creates the 5 auth tables (departments/users/api_keys/operation_logs/cli_auth_sessions)
  in the cloud MySQL `test` DB with utf8mb4 (auth tables don't exist yet).
- Copies every row preserving original ids (keeps foreign keys intact).
- Drops the agent_envs/user_config -> users(uid) FK constraints in PostgreSQL
  (auth users now live in MySQL; agent_envs/user_config stay in PG).
- Connection URLs are read from env POSTGRES_URL / MYSQL_URL (no hardcoding),
  matching the zhiyin migration pattern.

Run inside api-dev:
  docker exec api-dev python /app/scripts/migrate_users_to_mysql.py
"""

import os
import sys
import time

from sqlalchemy import create_engine, text  # noqa: E402

# 认证表（按 FK 依赖序：departments -> users -> api_keys -> operation_logs -> cli_auth_sessions）
AUTH_TABLES = [
    "departments",
    "users",
    "api_keys",
    "operation_logs",
    "cli_auth_sessions",
]

BATCH = 500

# 建表 DDL（显式 VARCHAR 长度适配 MySQL；models_business 的 String() 无长度不能用于 MySQL DDL）
DDL_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS departments (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(50) NOT NULL,
        description VARCHAR(255),
        created_at DATETIME,
        UNIQUE KEY uk_departments_name (name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(255) NOT NULL,
        uid VARCHAR(255) NOT NULL,
        phone_number VARCHAR(64),
        avatar VARCHAR(1000),
        password_hash VARCHAR(255) NOT NULL,
        role VARCHAR(32) NOT NULL DEFAULT 'user',
        department_id INT,
        created_at DATETIME,
        last_login DATETIME,
        login_failed_count INT NOT NULL DEFAULT 0,
        last_failed_login DATETIME,
        login_locked_until DATETIME,
        is_deleted INT NOT NULL DEFAULT 0,
        deleted_at DATETIME,
        UNIQUE KEY uk_users_username (username),
        UNIQUE KEY uk_users_uid (uid),
        UNIQUE KEY uk_users_phone_number (phone_number),
        KEY idx_users_department_id (department_id),
        KEY idx_users_is_deleted (is_deleted),
        CONSTRAINT fk_users_department_id FOREIGN KEY (department_id) REFERENCES departments(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS api_keys (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        key_hash VARCHAR(64) NOT NULL,
        key_prefix VARCHAR(16) NOT NULL,
        name VARCHAR(100) NOT NULL,
        user_id INT NOT NULL,
        department_id INT,
        expires_at DATETIME,
        is_enabled TINYINT(1) NOT NULL DEFAULT 1,
        last_used_at DATETIME,
        created_by VARCHAR(64) NOT NULL,
        created_at DATETIME,
        UNIQUE KEY uk_api_keys_key_hash (key_hash),
        KEY idx_api_keys_user_id (user_id),
        KEY idx_api_keys_department_id (department_id),
        CONSTRAINT fk_api_keys_user_id FOREIGN KEY (user_id) REFERENCES users(id),
        CONSTRAINT fk_api_keys_department_id FOREIGN KEY (department_id) REFERENCES departments(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS operation_logs (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        operation VARCHAR(255) NOT NULL,
        details TEXT,
        ip_address VARCHAR(64),
        timestamp DATETIME,
        KEY idx_operation_logs_user_id (user_id),
        CONSTRAINT fk_operation_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS cli_auth_sessions (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        device_code_hash VARCHAR(64) NOT NULL,
        user_code VARCHAR(16) NOT NULL,
        status VARCHAR(32) NOT NULL DEFAULT 'pending',
        key_name VARCHAR(100) NOT NULL,
        approved_user_id INT,
        api_key_id INT,
        created_at DATETIME NOT NULL,
        expires_at DATETIME NOT NULL,
        approved_at DATETIME,
        consumed_at DATETIME,
        UNIQUE KEY uk_cli_auth_sessions_device_code_hash (device_code_hash),
        UNIQUE KEY uk_cli_auth_sessions_user_code (user_code),
        KEY idx_cli_auth_sessions_status (status),
        KEY idx_cli_auth_sessions_approved_user_id (approved_user_id),
        KEY idx_cli_auth_sessions_api_key_id (api_key_id),
        CONSTRAINT fk_cli_auth_sessions_approved_user_id FOREIGN KEY (approved_user_id) REFERENCES users(id),
        CONSTRAINT fk_cli_auth_sessions_api_key_id FOREIGN KEY (api_key_id) REFERENCES api_keys(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]


def _drop_pg_users_fks(pg):
    """去掉 PG 上 agent_envs / user_config 对 users(uid) 的外键（按实际约束名查出来删，幂等）。"""
    with pg.connect() as conn:
        for table in ("agent_envs", "user_config"):
            rows = conn.execute(
                text(
                    """
                    SELECT con.conname
                    FROM pg_constraint con
                    JOIN pg_class t ON t.oid = con.conrelid
                    WHERE t.relname = :table
                      AND con.contype = 'f'
                      AND con.confrelid = (SELECT oid FROM pg_class WHERE relname = 'users')
                    """
                ),
                {"table": table},
            ).fetchall()
            for (conname,) in rows:
                conn.execute(text(f'ALTER TABLE {table} DROP CONSTRAINT "{conname}"'))
                print(f"[PG] dropped FK {table}.{conname}")
        conn.commit()


def main():
    pg_url = os.getenv("POSTGRES_URL", "")
    my_url = os.getenv("MYSQL_URL", "")
    if not pg_url or not my_url:
        print("ERROR: POSTGRES_URL / MYSQL_URL not set")
        sys.exit(1)

    pg_url = pg_url.replace("+asyncpg", "+psycopg")
    my_url = my_url.replace("+aiomysql", "+pymysql")
    if "?" not in my_url:
        my_url += "?charset=utf8mb4"

    pg = create_engine(pg_url, pool_pre_ping=True)
    my = create_engine(my_url, pool_pre_ping=True, pool_recycle=1800)

    t0 = time.time()
    print("Creating auth tables in MySQL (utf8mb4)...")
    with my.connect() as conn:
        for stmt in DDL_STATEMENTS:
            conn.execute(text(stmt))
        conn.commit()
    print("Auth tables ensured.\n")

    print("Dropping agent_envs/user_config -> users FK in PostgreSQL...")
    _drop_pg_users_fks(pg)

    with pg.connect() as pg_conn, my.connect() as my_conn:
        # 幂等：清空云端表（先关外键检查），再以本地 PG 数据为准全量重灌
        my_conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in reversed(AUTH_TABLES):
            my_conn.execute(text(f"TRUNCATE TABLE {table}"))
        my_conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        my_conn.commit()

        for table in AUTH_TABLES:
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
                values = [tuple(r[c] for c in cols) for r in batch]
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
