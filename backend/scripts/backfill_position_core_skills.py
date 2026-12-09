"""为 coreSkills / plusSkills 为空的岗位补全 2026 年真实技能。

现状：13 个岗位在 zhiyin_position_skills 里没有任何记录：
  - 2 个 seed 岗位：AI Agent工程师、AIGC产品经理
  - 11 个 auto-cluster 岗位，name 由 `SkillA + SkillB + SkillC` 拼接而成
    （如 `Vue + Flask + React`、`Spring + MyBatis + Kafka` 等）

策略：
  - seed 岗位（id=1, id=2）按业内公认的 2026 招聘画像补 5 个核心 + 3 个加分技能
  - auto-cluster 岗位（id>=68 且名称含 '+'）：
      * 直接把 `+` 切出的 token 当核心技能（这些 token 在 zhiyin_skills 中已存在）
      * token 数不足 5 时，按工种特征补全；不足部分用"相关工种通用技能"补齐
      * 加分技能按工种特征选 3 个

幂等：
  - zhiyin_position_skills 有 (position_id, skill_id) 唯一约束；
    insert 前先查 existing，存在则跳过；
  - 重复运行只补漏，不重复写。

Usage:
  docker exec -i api-dev python -m backend.scripts.backfill_position_core_skills
"""
from __future__ import annotations

import asyncio
import os
import re
import sys

from sqlalchemy import select, text
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Position, PositionSkill, Skill


# ------------------ seed 岗位手补（id=1 AI Agent工程师, id=2 AIGC产品经理） ------------------
SEED_CORE_PLUS: dict[int, dict[str, list[str]]] = {
    1: {
        "core": ["LLM应用开发", "Agent编排", "RAG", "提示词工程", "模型评估"],
        "plus": ["Python", "LangChain", "MLOps"],
    },
    2: {
        "core": ["产品设计", "AIGC", "数据分析", "提示词工程", "用户研究"],
        "plus": ["PRD撰写", "项目管理", "A/B测试"],
    },
}


# ------------------ 工种推断（auto-cluster 岗位使用） ------------------
# 仅当按 `+` 切出来的核心技能不足 5 个时，按工种特征补足；
# 同时决定 plus 技能。
JOB_KIND_RULES: list[tuple[re.Pattern, list[str], list[str]]] = [
    # AI / 算法研发类（出现 AI / RAG / Agent / LLM / AIGC 等 token 时触发）
    (
        re.compile(r"RAG|Agent编排|提示词工程|LLM应用|AIGC|大模型"),
        ["Python", "LLM API", "向量检索", "Embedding", "模型评估"],
        ["LangChain", "LlamaIndex", "业务建模"],
    ),
    # 计算机视觉 / 深度学习 / OpenCV / 自动化测试 三大类算法岗
    (
        re.compile(r"计算机视觉|深度学习|自然语言处理|OpenCV|Pandas|NumPy|Scikit-learn"),
        ["Python", "深度学习", "PyTorch", "数据分析"],
        ["数据可视化", "Git", "Docker"],
    ),
    # 前端 / Web 类（含 Vue / React / HTML/CSS / Next.js / HTTP 等）
    (
        re.compile(r"Vue|React|HTML/CSS|Next\.js|JavaScript|TypeScript|Webpack|Vite"),
        ["JavaScript", "TypeScript", "Vue", "React"],
        ["Vite", "Webpack", "性能优化"],
    ),
    # 后端 / 微服务 / 消息中间件 类
    (
        re.compile(r"Spring|MyBatis|Kafka|Django|Flask|FastAPI|gRPC"),
        ["Java", "微服务", "MySQL", "Redis"],
        ["Kubernetes", "Docker", "REST API"],
    ),
    # DevOps / Linux / Shell 类
    (
        re.compile(r"Linux|Shell|CI/CD|Docker|Kubernetes|Ansible|Terraform"),
        ["Linux", "Shell", "Docker", "Git"],
        ["CI/CD", "Nginx", "性能优化"],
    ),
    # 数据工程 / 大数据 类
    (
        re.compile(r"Spark|Hadoop|Flink|Kafka|Hive|Airflow"),
        ["Spark", "Hadoop", "SQL", "数据处理"],
        ["ETL", "Flink", "数据可视化"],
    ),
    # 自动化测试 / 测试工程 类
    (
        re.compile(r"自动化测试|单元测试|性能测试"),
        ["Python", "自动化测试", "单元测试", "Shell"],
        ["性能测试", "Docker", "CI/CD"],
    ),
    # 默认兜底
    (
        re.compile(r".*"),
        ["Python", "SQL", "Git", "Docker"],
        ["Linux", "REST API", "项目管理"],
    ),
]


def infer_kind(tokens: list[str]) -> tuple[list[str], list[str]]:
    """根据 token 文本选择工种规则，返回 (补充核心, 加分)。"""
    blob = " ".join(tokens)
    for pattern, filler, plus in JOB_KIND_RULES:
        if pattern.search(blob):
            return filler, plus
    return JOB_KIND_RULES[-1][1], JOB_KIND_RULES[-1][2]


# ------------------ main ------------------
async def _existing_skill_ids(session: AsyncSession) -> dict[str, int]:
    rows = (await session.execute(select(Skill.id, Skill.name))).all()
    return {name: sid for sid, name in rows}


async def _existing_position_skill_keys(session: AsyncSession) -> set[tuple[int, int]]:
    rows = (await session.execute(
        select(PositionSkill.position_id, PositionSkill.skill_id)
    )).all()
    return {(pid, sid) for pid, sid in rows}


async def _resolve_skill_ids(
    session: AsyncSession,
    skill_id_by_name: dict[str, int],
    wanted_names: list[str],
) -> list[int]:
    """把名字解析为 skill_id；DB 里没有的名字跳过（保证不造假技能）。"""
    resolved: list[int] = []
    for name in wanted_names:
        sid = skill_id_by_name.get(name)
        if sid is not None:
            resolved.append(sid)
    return resolved


def _parse_cluster_name(name: str) -> list[str]:
    """auto-cluster 岗位 name 形如 `A + B + C`，切 token；空字符串视为 seed。"""
    if "+" not in name:
        return []
    parts = [p.strip() for p in name.split("+") if p.strip()]
    return parts


async def main() -> None:
    db_url = os.environ.get("MYSQL_URL")
    if not db_url:
        print("ERROR: MYSQL_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with factory() as session:
        skill_id_by_name = await _existing_skill_ids(session)
        print(f"Loaded {len(skill_id_by_name)} skills from zhiyin_skills")

        # 找出 coreSkills 为空的岗位
        empty_rows = (await session.execute(text(
            "SELECT p.id, p.name "
            "FROM zhiyin_positions p "
            "WHERE NOT EXISTS ("
            "  SELECT 1 FROM zhiyin_position_skills ps "
            "  WHERE ps.position_id = p.id AND ps.skill_role = 'core'"
            ")"
        ))).all()
        print(f"Found {len(empty_rows)} positions with empty coreSkills:")
        for pid, name in empty_rows:
            print(f"  id={pid:>3}  {name}")

        existing_keys = await _existing_position_skill_keys(session)
        inserted_total = 0

        for pid, name in empty_rows:
            # seed 岗位直接用 SEED_CORE_PLUS；auto-cluster 岗位按 name 解析
            if pid in SEED_CORE_PLUS:
                core_names = SEED_CORE_PLUS[pid]["core"]
                plus_names = SEED_CORE_PLUS[pid]["plus"]
            else:
                tokens = _parse_cluster_name(name)
                if not tokens:
                    print(f"  SKIP id={pid} name={name}: 无法解析 token")
                    continue
                filler_core, plus_names = infer_kind(tokens)
                # 核心 = tokens 原始技能 + 工种补足（去重、保序）
                seen: set[str] = set()
                core_names: list[str] = []
                for t in list(tokens) + list(filler_core):
                    if t not in seen:
                        core_names.append(t)
                        seen.add(t)

            core_ids = await _resolve_skill_ids(session, skill_id_by_name, core_names)
            plus_ids = await _resolve_skill_ids(session, skill_id_by_name, plus_names)

            inserted_for_pos = 0
            for ord_i, sid in enumerate(core_ids):
                if (pid, sid) in existing_keys:
                    continue
                session.add(PositionSkill(
                    position_id=pid, skill_id=sid,
                    weight=0.80, skill_role="core", sort_order=ord_i,
                ))
                existing_keys.add((pid, sid))
                inserted_for_pos += 1
            for ord_i, sid in enumerate(plus_ids):
                if (pid, sid) in existing_keys:
                    continue
                session.add(PositionSkill(
                    position_id=pid, skill_id=sid,
                    weight=0.40, skill_role="plus", sort_order=ord_i,
                ))
                existing_keys.add((pid, sid))
                inserted_for_pos += 1

            inserted_total += inserted_for_pos
            print(f"  id={pid:>3}  {name:<40}  core={len(core_ids)} plus={len(plus_ids)} inserted={inserted_for_pos}")

        await session.commit()
        print(f"\nInserted {inserted_total} rows into zhiyin_position_skills (idempotent skip applied).")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())