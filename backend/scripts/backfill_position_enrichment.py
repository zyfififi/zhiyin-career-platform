"""Backfill enrichment fields on zhiyin_positions.

The frontend PositionDiscover page expects these per-card fields:
  - tags         (list[str])    one-word labels shown next to name
  - icon         (str)          icon name (e.g. 'Cpu', 'Operation')
  - stars        (float)        heat rating (0-5, one decimal)
  - developYear  (int)          the discovery year
  - sourceCount  (int)          number of recruitment platforms mentioning this position
  - companyCount (int)          number of distinct companies

This script:
  1. Ensures the 6 columns exist (idempotent ALTER TABLE ADD IF NOT EXISTS)
  2. Backfills them for ALL positions from existing data:
     - sourceCount   ← number of distinct job.source values for jobs in this position
     - companyCount  ← number of distinct job.company for jobs in this position
     - developYear   ← year(pos.discover_time) (or 2026 default)
     - stars         ← min(5, max(0, pos.heat / 20))   (since heat is 0-100)
     - tags          ← top-3 core skill names (since we have position_skills now)
     - icon          ← derived from dominant skill category (deterministic hash)

Usage:
  python backfill_position_enrichment.py
"""
import asyncio
import hashlib
import os
import sys
from collections import Counter

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Position


# 6 columns to ensure. Idempotent: ADD COLUMN IF NOT EXISTS is supported by PG 9.6+
NEW_COLUMNS = [
    ("tags",         "JSON",   "DEFAULT '[]'::json",   "list[str] 顶部标签"),
    ("icon",         "VARCHAR(32)", "DEFAULT 'Cpu'",   "图标名"),
    ("stars",        "FLOAT",  "DEFAULT 0",            "评分 0-5"),
    ("develop_year", "INTEGER", "DEFAULT 2026",        "发现年份"),
    ("source_count", "INTEGER", "DEFAULT 0",           "来源平台数"),
    ("company_count", "INTEGER", "DEFAULT 0",          "相关企业数"),
]


async def ensure_columns(session: AsyncSession):
    """Idempotent: add columns if missing."""
    for col, coltype, default, comment in NEW_COLUMNS:
        sql = f"""
        ALTER TABLE zhiyin_positions
        ADD COLUMN IF NOT EXISTS {col} {coltype} {default}
        """
        await session.execute(text(sql))
    await session.commit()
    print(f"Ensured {len(NEW_COLUMNS)} columns exist on zhiyin_positions")


def _icon_for_skill_names(skill_names: list[str]) -> str:
    """Deterministic icon mapping based on dominant skill keywords.

    Maps to Element Plus icon component names available in PositionDiscover.vue.
    """
    if not skill_names:
        return "Cpu"
    blob = " ".join(skill_names).lower()
    keyword_map = [
        (["python", "java", "c++", "rust", "代码", "编程", "golang", "node"], "Cpu"),
        (["react", "vue", "javascript", "typescript", "css", "html", "前端"], "Monitor"),
        (["mysql", "postgresql", "redis", "kafka", "数据库", "sql"], "DataBoard"),
        (["安全", "加密", "渗透", "vulnerability", "security"], "Lock"),
        (["aws", "kubernetes", "docker", "devops", "k8s", "云"], "Cloudy"),
        (["llm", "agent", "rag", "gpt", "大模型", "智能体", "提示词", "aigc"], "MagicStick"),
        (["数据分析", "data analysis", "pandas", "spark", "hadoop"], "TrendCharts"),
        (["产品", "product", "需求", "prd"], "EditPen"),
        (["运营", "operation", "growth", "增长"], "Operation"),
        (["移动", "ios", "android", "flutter", "swift", "kotlin"], "Iphone"),
        (["区块链", "blockchain", "web3", "solidity"], "Link"),
        (["测试", "test", "qa", "自动化"], "Search"),
    ]
    for keywords, icon in keyword_map:
        if any(k in blob for k in keywords):
            return icon
    # Fallback: stable hash-based pick
    h = int(hashlib.md5(blob.encode()).hexdigest(), 16)
    pool = ["Cpu", "Operation", "DataBoard", "MagicStick", "TrendCharts", "Link"]
    return pool[h % len(pool)]


async def backfill(session: AsyncSession):
    """Compute values for all 6 fields per position and write back."""
    # Load positions
    pos_result = await session.execute(select(Position))
    positions = pos_result.scalars().all()
    print(f"Backfilling {len(positions)} positions...")

    # Pre-load core skills per position (top 3 by sort_order)
    skill_sql = text("""
        SELECT ps.position_id, sk.name, ps.skill_role, ps.sort_order
        FROM zhiyin_position_skills ps
        JOIN zhiyin_skills sk ON sk.id = ps.skill_id
        WHERE ps.skill_role = 'core'
        ORDER BY ps.position_id, ps.sort_order
    """)
    skills_rows = (await session.execute(skill_sql)).all()
    pos_to_core_skills: dict[int, list[str]] = {}
    for pid, name, role, _ in skills_rows:
        pos_to_core_skills.setdefault(pid, []).append(name)

    # Aggregate jobs.source and jobs.company_name counts per position
    src_sql = text("""
        SELECT j.position_id,
               COUNT(DISTINCT j.source) AS source_count,
               COUNT(DISTINCT j.company_name) AS company_count
        FROM zhiyin_jobs j
        WHERE j.position_id IS NOT NULL
        GROUP BY j.position_id
    """)
    src_rows = {pid: (sc, cc) for pid, sc, cc in (await session.execute(src_sql)).all()}

    updated = 0
    for pos in positions:
        skills = pos_to_core_skills.get(pos.id, [])[:3]
        # tags = top-3 core skills (or fall back to name parts)
        if skills:
            tags = skills
        else:
            tags = []
        icon = _icon_for_skill_names(skills)
        # stars: heat / 20 (clamped 0-5)
        heat_val = int(pos.heat or 0)
        stars = round(min(5.0, max(0.0, heat_val / 20.0)), 1)
        develop_year = pos.discover_time.year if pos.discover_time else 2026
        sc, cc = src_rows.get(pos.id, (0, 0))

        # Write
        await session.execute(
            text("""
                UPDATE zhiyin_positions
                SET tags = :tags,
                    icon = :icon,
                    stars = :stars,
                    develop_year = :develop_year,
                    source_count = :source_count,
                    company_count = :company_count
                WHERE id = :pid
            """),
            {
                "tags": __import__("json").dumps(tags, ensure_ascii=False),
                "icon": icon,
                "stars": stars,
                "develop_year": develop_year,
                "source_count": int(sc),
                "company_count": int(cc),
                "pid": pos.id,
            },
        )
        updated += 1

    await session.commit()
    print(f"Updated {updated} positions")


async def verify(session: AsyncSession):
    """Print sample of enriched positions."""
    sql = text("""
        SELECT id, name, tags, icon, stars, develop_year, source_count, company_count
        FROM zhiyin_positions
        ORDER BY id
        LIMIT 5
    """)
    print("\n=== Sample (first 5 positions) ===")
    for row in (await session.execute(sql)).all():
        pid, name, tags, icon, stars, dy, sc, cc = row
        print(f"  [{pid:>2}] {name}")
        print(f"        tags={tags} icon={icon} stars={stars} year={dy} src={sc} comp={cc}")

    sql2 = text("""
        SELECT
          COUNT(*) FILTER (WHERE tags::text != '[]')  AS with_tags,
          COUNT(*) FILTER (WHERE icon <> 'Cpu')        AS non_default_icon,
          COUNT(*) FILTER (WHERE stars > 0)           AS nonzero_stars,
          COUNT(*) FILTER (WHERE source_count > 0)    AS nonzero_source,
          COUNT(*) FILTER (WHERE company_count > 0)   AS nonzero_company,
          COUNT(*) AS total
        FROM zhiyin_positions
    """)
    row = (await session.execute(sql2)).one()
    print(f"\n=== Coverage ===")
    print(f"  Total positions:                  {row[5]}")
    print(f"  With non-empty tags:              {row[0]}")
    print(f"  With non-default icon:            {row[1]}")
    print(f"  With stars > 0:                   {row[2]}")
    print(f"  With source_count > 0:            {row[3]}")
    print(f"  With company_count > 0:           {row[4]}")


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with factory() as session:
        await ensure_columns(session)
        await backfill(session)
        await verify(session)

    await engine.dispose()
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())