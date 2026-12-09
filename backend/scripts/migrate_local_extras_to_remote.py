"""将本地 PostgreSQL 中「远端 MySQL test 库没有」的 zhiyin_positions / skills / position_skills
插入到远端 MySQL test 库。

策略：
  1) 远端已有的 business_id 跳过（不覆盖远端数据）
  2) 远端已有的 skill name 复用其 id，不重复插入
  3) 本地独有 15 个岗位（id 38-52）的全部字段 + 关联 skills 一并插入
  4) 远端表字段名 = 表名，结构以远端为准

环境变量：
  POSTGRES_URL     本地 PostgreSQL
  REMOTE_MYSQL_URL 远端 MySQL（test 库）
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

import pymysql
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


LOCAL_URL  = os.environ.get("POSTGRES_URL")
REMOTE_URL = os.environ.get("REMOTE_MYSQL_URL")

if not LOCAL_URL or not REMOTE_URL:
    print("ERROR: 需要 POSTGRES_URL 和 REMOTE_MYSQL_URL 两个环境变量")
    sys.exit(1)


# ---------- helpers ----------

def _jsonb(v):
    """Postgres JSON(dict/list) → MySQL JSON string. None pass-through."""
    if v is None:
        return None
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, str):
        return v
    return str(v)


def _parse_mysql_url(url: str) -> dict:
    """mysql://user:pass@host:port/db → dict"""
    from urllib.parse import urlparse
    u = urlparse(url.replace("mysql://", "http://"))  # trick to parse with urlparse
    user = u.username
    pwd  = u.password
    host = u.hostname
    port = u.port or 3306
    db   = (u.path or "").lstrip("/") or "test"
    return {"host": host, "port": port, "user": user, "password": pwd, "database": db, "charset": "utf8mb4"}


# ---------- 本地读 ----------

async def load_local_data():
    engine = create_async_engine(LOCAL_URL, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as s:
        positions = (await s.execute(text("""
            SELECT id, business_id, name, industry, heat, discover_time, source,
                   brief, description, requirements, job_type, job_description,
                   core_responsibility, status, tags, icon, stars, develop_year,
                   source_count, company_count, applicable_industries, definition,
                   evolution, salary_trend, salary_ranges, demand_trend, trend_forecast
            FROM zhiyin_positions ORDER BY id
        """))).all()

        skills = (await s.execute(text("""
            SELECT id, name, category, description, heat, source, aliases,
                   skill_description, skill_category, data_source
            FROM zhiyin_skills ORDER BY id
        """))).all()

        position_skills = (await s.execute(text("""
            SELECT id, position_id, skill_id, weight, skill_role, sort_order
            FROM zhiyin_position_skills ORDER BY position_id, sort_order
        """))).all()
    await engine.dispose()

    def to_dict(row):
        return {
            "id": row[0], "business_id": row[1], "name": row[2], "industry": row[3],
            "heat": row[4], "discover_time": row[5], "source": row[6],
            "brief": row[7], "description": row[8], "requirements": row[9],
            "job_type": row[10], "job_description": row[11], "core_responsibility": row[12],
            "status": row[13], "tags": row[14], "icon": row[15], "stars": row[16],
            "develop_year": row[17], "source_count": row[18], "company_count": row[19],
            "applicable_industries": row[20], "definition": row[21], "evolution": row[22],
            "salary_trend": row[23], "salary_ranges": row[24], "demand_trend": row[25],
            "trend_forecast": row[26],
        }

    return (
        [to_dict(r) for r in positions],
        [{"id": r[0], "name": r[1], "category": r[2], "description": r[3], "heat": r[4],
          "source": r[5], "aliases": r[6], "skill_description": r[7], "skill_category": r[8],
          "data_source": r[9]} for r in skills],
        [{"id": r[0], "position_id": r[1], "skill_id": r[2], "weight": r[3],
          "skill_role": r[4], "sort_order": r[5]} for r in position_skills],
    )


# ---------- 远端写 ----------

def remote_connect():
    cfg = _parse_mysql_url(REMOTE_URL)
    return pymysql.connect(**cfg, autocommit=False)


def main_sync():
    print("[1/5] Load local PostgreSQL data...")
    positions, skills, position_skills = asyncio.run(load_local_data())
    local_skills_by_id = {s["id"]: s for s in skills}
    print(f"  positions: {len(positions)}, skills: {len(skills)}, relations: {len(position_skills)}")

    conn = remote_connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT business_id FROM zhiyin_positions WHERE business_id IS NOT NULL")
            existing_biz = {r[0] for r in cur.fetchall()}
            cur.execute("SELECT id, name FROM zhiyin_skills")
            skill_id_by_name = {r[1]: r[0] for r in cur.fetchall()}
            existing_skills = set(skill_id_by_name.keys())
        print(f"[2/5] Remote existing biz_ids: {len(existing_biz)}, skills: {len(existing_skills)}")

        new_positions = [p for p in positions if p["business_id"] not in existing_biz]
        print(f"[3/5] Inserting {len(new_positions)} NEW positions...")
        local_to_remote_pid: dict[int, int] = {}
        if new_positions:
            sql = """INSERT INTO zhiyin_positions (
              business_id, name, industry, heat, discover_time, source,
              brief, description, requirements, job_type, job_description,
              core_responsibility, status, tags, icon, stars, develop_year,
              source_count, company_count, applicable_industries, definition,
              evolution, salary_trend, salary_ranges, demand_trend, trend_forecast
            ) VALUES (
              %s,%s,%s,%s,%s,%s,
              %s,%s,%s,%s,%s,
              %s,%s,%s,%s,%s,%s,
              %s,%s,%s,%s,
              %s,%s,%s,%s,%s
            )"""
            with conn.cursor() as cur:
                for p in new_positions:
                    params = (
                        p["business_id"], p["name"], p["industry"], p["heat"], p["discover_time"], p["source"],
                        p["brief"], p["description"], p["requirements"], p["job_type"], p["job_description"],
                        p["core_responsibility"], p["status"], _jsonb(p["tags"]), p["icon"], p["stars"], p["develop_year"],
                        p["source_count"], p["company_count"], _jsonb(p["applicable_industries"]), _jsonb(p["definition"]),
                        _jsonb(p["evolution"]), _jsonb(p["salary_trend"]), _jsonb(p["salary_ranges"]),
                        _jsonb(p["demand_trend"]), _jsonb(p["trend_forecast"]),
                    )
                    cur.execute(sql, params)
                    remote_pid = cur.lastrowid
                    local_to_remote_pid[p["id"]] = remote_pid
                    print(f"  + remote id={remote_pid:<3} biz={p['business_id']:<35} {p['name']}")

        print("[4/5] Inserting NEW skills...")
        new_skills_count = 0
        if skills:
            sql = "INSERT INTO zhiyin_skills (name, category, description, heat, source, aliases, skill_description, skill_category, data_source) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"
            with conn.cursor() as cur:
                for sk in skills:
                    if sk["name"] in existing_skills:
                        continue
                    params = (sk["name"], sk["category"], sk["description"], sk["heat"], sk["source"],
                              _jsonb(sk["aliases"]), sk["skill_description"], sk["skill_category"], sk["data_source"])
                    cur.execute(sql, params)
                    skill_id_by_name[sk["name"]] = cur.lastrowid
                    existing_skills.add(sk["name"])
                    new_skills_count += 1
            print(f"  inserted {new_skills_count} new skills")

        print("[5/5] Inserting position_skills for new positions...")
        rels_inserted = 0
        if position_skills:
            sql = "INSERT IGNORE INTO zhiyin_position_skills (position_id, skill_id, weight, skill_role, sort_order) VALUES (%s,%s,%s,%s,%s)"
            with conn.cursor() as cur:
                for r in position_skills:
                    local_pid = r["position_id"]
                    if local_pid not in local_to_remote_pid:
                        continue
                    remote_pid = local_to_remote_pid[local_pid]
                    skill_name = local_skills_by_id.get(r["skill_id"], {}).get("name")
                    if not skill_name or skill_name not in skill_id_by_name:
                        continue
                    remote_sid = skill_id_by_name[skill_name]
                    cur.execute(sql, (remote_pid, remote_sid, r["weight"], r["skill_role"], r["sort_order"]))
                    rels_inserted += cur.rowcount
            print(f"  inserted {rels_inserted} relation rows")

        conn.commit()
        print("\nDone.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main_sync()