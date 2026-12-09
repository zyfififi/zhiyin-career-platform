"""为 industryScenarios / applicable_industries 不足 2 项的岗位补充到 2 项。

策略：调用现有 backfill_position_definition 的模板匹配 + primary_only=True
对仍未达到 2 项的岗位，再补 1-2 个「通用行业场景」模板（不与已有冲突）。

只针对 industryScenarios 长度 < 2 或 applicable_industries 长度 < 2 的岗位。
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Position

# 通用兜底行业场景（按"应用方向"分桶；缺啥补啥）
_GENERIC_SCENARIOS = [
    {"name": "互联网", "case": "AI 产品落地",        "value": "提升产品智能化"},
    {"name": "企业服务", "case": "内部 AI 工作流",    "value": "沉淀组织知识"},
    {"name": "金融", "case": "智能风控 / 投顾",      "value": "降低运营成本"},
    {"name": "教育", "case": "自适应学习 / 智能题库","value": "提升学习效果"},
    {"name": "医疗", "case": "辅助诊断 / 文献分析",  "value": "辅助医生决策"},
    {"name": "零售", "case": "个性化推荐 / 营销",    "value": "提高转化率"},
    {"name": "制造", "case": "智能质检 / 排产",      "value": "提升生产效率"},
    {"name": "自动驾驶", "case": "感知数据闭环",     "value": "提升模型迭代速度"},
    {"name": "客服", "case": "智能问答 Agent",        "value": "降低人工坐席压力"},
    {"name": "政务", "case": "智能文档 / 问答",       "value": "提升办公效率"},
]


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)
    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        # 找出 industryScenarios 长度 < 2 的岗位
        rows = (await session.execute(text("""
            SELECT id, business_id, name, definition, applicable_industries
            FROM zhiyin_positions
            WHERE json_array_length(COALESCE(definition->'industryScenarios', '[]'::json)) < 2
               OR json_array_length(COALESCE(applicable_industries, '[]'::json)) < 2
        """))).all()

        if not rows:
            print("All positions have industryScenarios >= 2 and applicable_industries >= 2")
            await engine.dispose()
            return

        print(f"Need to backfill: {len(rows)} positions")
        for row in rows:
            pid, biz_id, name, definition, industries = row
            definition = definition if isinstance(definition, dict) else {}
            cur_scenarios = list(definition.get("industryScenarios") or [])
            cur_industries = list(industries or [])

            existing_names = {s.get("name") for s in cur_scenarios if isinstance(s, dict) and s.get("name")}
            # 通用补到 2 项（避免与已有 name 重复）
            for cand in _GENERIC_SCENARIOS:
                if len(cur_scenarios) >= 2:
                    break
                if cand["name"] in existing_names:
                    continue
                cur_scenarios.append(cand)
                existing_names.add(cand["name"])

            # 同步更新 applicable_industries 去重
            for s in cur_scenarios:
                if isinstance(s, dict) and s.get("name") and s["name"] not in cur_industries:
                    cur_industries.append(s["name"])

            new_def = dict(definition)
            new_def["industryScenarios"] = cur_scenarios

            await session.execute(
                text("""
                    UPDATE zhiyin_positions
                    SET definition = CAST(:definition AS JSON),
                        applicable_industries = CAST(:industries AS JSON)
                    WHERE id = :pid
                """),
                {
                    "definition": json.dumps(new_def, ensure_ascii=False),
                    "industries": json.dumps(cur_industries, ensure_ascii=False),
                    "pid": pid,
                },
            )
            print(f"  + {name}: scenarios {len(cur_scenarios)}, industries {len(cur_industries)}")

        await session.commit()
        print(f"\nUpdated {len(rows)} positions")

    await engine.dispose()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())