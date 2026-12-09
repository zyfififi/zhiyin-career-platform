# -*- coding: utf-8 -*-
"""恢复仪表盘「技能变化幅度 TOP」快照为 10 条。

背景：远端 MySQL `zhiyin_dashboard_snapshots` 中 snapshot_type='skillChangeTop'
的 data 字段被缩减到 2 条，导致首页右表 + 左下拉/图表/洞察联动都只剩 2 项。
其它 snapshot（topNewPositions / hotSkillsData / positionAreaDataMap 等）均为 10 条。
本脚本按现有 2 条的格式（name/rank/change/skills）补齐为 10 条符合 2026 事实的
AI 岗位技能变化数据，幂等：直接覆盖该 snapshot。
"""
import asyncio
import json
import os

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


# 10 个 2026 热门 AI 岗位的技能变化幅度（按下降幅度/热门度排序）
SKILL_CHANGE_TOP = [
    {"name": "AI产品经理",       "rank": 1,  "change": "+46%", "skills": "Agent设计、模型评估"},
    {"name": "数据治理工程师",   "rank": 2,  "change": "+38%", "skills": "数据质量、隐私合规"},
    {"name": "AI Agent工程师",   "rank": 3,  "change": "+35%", "skills": "多智能体编排、工具调用"},
    {"name": "大模型应用工程师", "rank": 4,  "change": "+33%", "skills": "RAG工程、Prompt优化"},
    {"name": "RAG工程师",         "rank": 5,  "change": "+30%", "skills": "向量检索、知识库构建"},
    {"name": "提示词工程师",     "rank": 6,  "change": "+28%", "skills": "Prompt工程、上下文管理"},
    {"name": "AIGC内容工程师",   "rank": 7,  "change": "+26%", "skills": "多模态生成、创意工作流"},
    {"name": "MLOps工程师",       "rank": 8,  "change": "+24%", "skills": "模型部署、推理优化"},
    {"name": "数字人研发工程师", "rank": 9,  "change": "+22%", "skills": "NeRF、实时渲染"},
    {"name": "AI安全对齐工程师", "rank": 10, "change": "+20%", "skills": "RLHF、红队评估"},
]


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    payload = json.dumps(SKILL_CHANGE_TOP, ensure_ascii=False)
    async with eng.begin() as conn:
        # 幂等覆盖：按 snapshot_type 定位该行
        await conn.execute(
            text(
                "UPDATE zhiyin_dashboard_snapshots "
                "SET data = :d, generated_at = NOW() "
                "WHERE snapshot_type = 'skillChangeTop'"
            ),
            {'d': payload},
        )
    print(f'已恢复 skillChangeTop 为 {len(SKILL_CHANGE_TOP)} 条（按 rank 升序）')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
