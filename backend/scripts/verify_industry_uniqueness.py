"""验证：每个行业在全库 211 个岗位里只有 1 套 (case, value) 组合。

Usage:
  docker exec -i api-dev python /app/scripts/verify_industry_uniqueness.py
"""
from __future__ import annotations

import asyncio
import os
from collections import defaultdict

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


async def main() -> None:
    eng = create_async_engine(os.environ["POSTGRES_URL"])
    factory = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False)

    async with factory() as s:
        r = await s.execute(text("""
            SELECT ind, COUNT(*) AS variants
            FROM (
                SELECT
                    (elem->>'name') AS ind,
                    (elem->>'case') AS case_text,
                    (elem->>'value') AS value_text
                FROM zhiyin_positions,
                     jsonb_array_elements((definition::jsonb)->'industryScenarios') AS elem
                WHERE jsonb_typeof((definition::jsonb)->'industryScenarios') = 'array'
            ) t
            GROUP BY ind, case_text, value_text
        """))
        per_industry_variants: dict[str, int] = defaultdict(int)
        total_scenarios = 0
        for ind, n in r.all():
            per_industry_variants[ind] += n
            total_scenarios += n

        # 用另一条查询确认「distinct (case, value) per ind」
        r = await s.execute(text("""
            SELECT ind, COUNT(DISTINCT (case_text || '|' || value_text)) AS distinct_pairs
            FROM (
                SELECT
                    (elem->>'name') AS ind,
                    (elem->>'case') AS case_text,
                    (elem->>'value') AS value_text
                FROM zhiyin_positions,
                     jsonb_array_elements((definition::jsonb)->'industryScenarios') AS elem
                WHERE jsonb_typeof((definition::jsonb)->'industryScenarios') = 'array'
            ) t
            GROUP BY ind
            ORDER BY ind
        """))
        distinct_pairs_per_industry = {ind: distinct for ind, distinct in r.all()}

    print(f"行业总数:       {len(per_industry_variants)}")
    print(f"industryScenario 总条数: {total_scenarios}")
    print()
    print("每行业 (case,value) 唯一组合数（理想 = 1）：")
    bad = []
    for ind in sorted(per_industry_variants.keys()):
        n = distinct_pairs_per_industry[ind]
        flag = "✓" if n == 1 else "✗"
        print(f"  {flag} {ind:<10}  唯一组合={n}  覆盖岗位场景数={per_industry_variants[ind]}")
        if n != 1:
            bad.append(ind)
    print()
    if bad:
        print(f"未统一行业: {bad}")
    else:
        print("全部统一 ✓")
    await eng.dispose()


if __name__ == "__main__":
    asyncio.run(main())