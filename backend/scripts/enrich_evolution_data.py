"""为岗位补充 2026 年真实共享核心技能，让岗位演化桑基图更宏大。

现状问题：AI 算法类岗位各自只有一套完全不同的领域技能（如语音岗只有
ASR/TTS/Whisper），岗位之间最多共享 1 个技能，导致演化桑基图中间列
只有单个技能、相似度只有 ~12%，图非常单薄。

本脚本给每个岗位在既有领域技能之外追加一组 2026 年真实合理的通用/
家族共享技能（Python、PyTorch、深度学习、大模型应用、模型评估等），
让相关岗位之间共享 4~6 个技能，桑基图呈现「5 个老岗位 → 多个共享技能
→ 新岗位」的宏大结构。

幂等：只新增，不清除；已存在的 (position, skill) 组合会跳过。可重复执行。

Usage:
  python enrich_evolution_data.py
"""
import asyncio
import os
import sys

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Position, PositionSkill, Skill


# 2026 年真实共享技能族：每个岗位按其所属族补一组通用核心技能
FAMILIES: dict[str, list[str]] = {
    # 大模型 / Agent 应用族
    "agent": ["Python", "大模型应用", "LLM API", "Prompt工程", "RAG", "模型微调", "模型评估"],
    # 多模态 / 算法研发族
    "algorithm": ["Python", "PyTorch", "深度学习", "大模型应用", "数据处理", "模型评估"],
    # 具身 / 机器人族
    "robotics": ["Python", "PyTorch", "深度学习", "强化学习", "仿真平台", "模型评估"],
    # AI 工程 / 基础设施族
    "infra": ["Python", "Linux", "Kubernetes", "容器编排", "性能优化"],
    # AI 产品 / 业务族
    "product": ["Python", "数据分析", "AI应用场景", "用户研究", "产品设计", "项目管理"],
}

# 岗位名 → 族
POSITION_FAMILIES: dict[str, str] = {
    "AI Agent工程师": "agent",
    "大模型应用工程师": "agent",
    "RAG工程师": "agent",
    "提示词工程师": "agent",
    "AI训练师": "agent",
    "大模型评测工程师": "agent",
    "大模型对齐工程师": "agent",
    "AI安全工程师": "agent",
    "AI教育工程师": "agent",
    "知识图谱工程师": "agent",
    "AI数据分析师": "agent",
    "语音算法工程师": "algorithm",
    "多模态算法工程师": "algorithm",
    "视频生成算法工程师": "algorithm",
    "数字人工程师": "algorithm",
    "数据合成工程师": "algorithm",
    "AI医疗算法工程师": "algorithm",
    "AI金融风控工程师": "algorithm",
    "智能驾驶算法工程师": "algorithm",
    "工业AI工程师": "algorithm",
    "具身智能算法工程师": "robotics",
    "人形机器人训练师": "robotics",
    "机器人软件工程师": "robotics",
    "具身数据采集工程师": "robotics",
    "大模型训练工程师": "infra",
    "大模型推理优化工程师": "infra",
    "MLOps工程师": "infra",
    "GPU算力工程师": "infra",
    "AI后端工程师": "infra",
    "AI前端工程师": "infra",
    "向量数据库工程师": "infra",
    "AI产品经理": "product",
    "AIGC产品经理": "product",
    "AI解决方案架构师": "product",
    "AI咨询顾问": "product",
    "AI产品营销": "product",
    "AIGC内容运营": "product",
    "AIGC设计师": "product",
    "数据标注工程师": "product",
}

# 新技能插入时使用的分类
SKILL_CATEGORY = {
    "Python": "编程语言",
    "PyTorch": "AI/ML",
    "深度学习": "AI/ML",
    "大模型应用": "AI应用",
    "LLM API": "AI应用",
    "Prompt工程": "AI应用",
    "RAG": "AI应用",
    "模型微调": "AI应用",
    "模型评估": "AI应用",
    "数据处理": "数据分析",
    "强化学习": "AI/ML",
    "仿真平台": "工程工具",
    "Linux": "工程工具",
    "Kubernetes": "工程工具",
    "容器编排": "工程工具",
    "性能优化": "工程工具",
    "数据分析": "数据分析",
    "AI应用场景": "产品设计",
    "用户研究": "产品设计",
    "产品设计": "产品设计",
    "项目管理": "产品设计",
}


async def enrich(session: AsyncSession) -> dict:
    positions = (await session.execute(select(Position).order_by(Position.id))).scalars().all()
    print(f"Found {len(positions)} positions")

    # 1. 收集所有会用到的技能名，缺失则插入
    needed_names = {s for fam in FAMILIES.values() for s in fam}
    skill_rows = (await session.execute(select(Skill))).scalars().all()
    skill_id_by_name = {s.name: s.id for s in skill_rows}
    for name in sorted(needed_names):
        if name not in skill_id_by_name:
            skill = Skill(name=name, category=SKILL_CATEGORY.get(name), heat=0)
            session.add(skill)
            await session.flush()
            skill_id_by_name[name] = skill.id
            print(f"  + 新增技能: {name}")
    await session.commit()

    # 2. 每个岗位追加族共享技能（跳过已存在的组合）
    existing_rows = (await session.execute(select(PositionSkill))).scalars().all()
    existing_pairs = {(r.position_id, r.skill_id) for r in existing_rows}
    # 记录每个岗位当前最大 sort_order
    max_sort: dict[int, int] = {}
    for r in existing_rows:
        max_sort[r.position_id] = max(max_sort.get(r.position_id, -1), r.sort_order)

    added = skipped = 0
    for pos in positions:
        fam = POSITION_FAMILIES.get(pos.name)
        if not fam:
            continue
        order = max_sort.get(pos.id, -1) + 1
        for sname in FAMILIES[fam]:
            sid = skill_id_by_name[sname]
            if (pos.id, sid) in existing_pairs:
                skipped += 1
                continue
            session.add(PositionSkill(
                position_id=pos.id,
                skill_id=sid,
                weight=0.80,
                skill_role="core",
                sort_order=order,
            ))
            existing_pairs.add((pos.id, sid))
            order += 1
            added += 1
        max_sort[pos.id] = order - 1

    await session.commit()
    print(f"Added {added} position_skill rows, skipped {skipped} existing")
    return {"positions": len(positions), "added": added, "skipped": skipped}


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        summary = await enrich(session)
    print(f"\n=== Done: {summary['added']} added, {summary['skipped']} skipped ===")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
