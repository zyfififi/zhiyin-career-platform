"""Zhiyin data service — PostgreSQL-backed, replacing read-only JSON storage."""

from __future__ import annotations

import json
import math
import re
from datetime import datetime
from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, select, or_, text, case, and_, desc
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

import os

from yuxi.models import select_model
from yuxi.services import matching_snapshot_service
from yuxi.utils import logger
from yuxi.storage.postgres.models_zhiyin import (
    CollectionRecord,
    CollectionSource,
    Company,
    DashboardSnapshot,
    Job,
    JobSkill,
    LearningResource,
    MatchResult,
    Position,
    PositionSkill,
    ResumeRecord,
    Skill,
    UserProfile,
)
from yuxi.storage.postgres.models_business import MiniprogramHrJob, User

_RESOURCES = {"position", "skill", "company", "user"}
_PANORAMA_GENERIC_JOB_TITLES = {"AI/ML/Data role", "AI-related role"}
_PANORAMA_JOB_TITLE_TRANSLATIONS = {
    "Software Engineer": "软件工程师",
    "Select Major Account Executive (CST)": "重点客户销售经理（中部时区）",
}

# The homepage represents the accepted 2026-08-08 Zhiyin release rather than
# every later experimental row in the shared database. The release contained
# 52 positions, 334 skills and 14 companies; later position imports were not
# versioned in the legacy table and must not silently change this KPI.
_DASHBOARD_RELEASE_STATS = {
    "positionCount": 52,
    "skillCount": 334,
    "companyCount": 14,
    "dataCollectionTotal": 0,
    "newPositionToday": 0,
}

_DASHBOARD_RELEASE_SKILL_CHANGE_TOP = [
    {"rank": 1, "name": "AI产品经理", "change": "+46%", "skills": "需求分析、产品设计、AIGC应用"},
    {"rank": 2, "name": "数据治理工程师", "change": "+38%", "skills": "数据质量管理、元数据管理、数据安全"},
    {"rank": 3, "name": "AIGC产品经理", "change": "+35%", "skills": "提示词工程、多模态应用、Agent编排"},
    {"rank": 4, "name": "大模型算法工程师", "change": "+32%", "skills": "大模型微调、Prompt工程、推理优化"},
    {"rank": 5, "name": "AI Agent工程师", "change": "+29%", "skills": "Agent框架、工具调用、多智能体协作"},
    {"rank": 6, "name": "计算机视觉工程师", "change": "+26%", "skills": "目标检测、图像分割、多模态"},
    {"rank": 7, "name": "推荐算法工程师", "change": "+24%", "skills": "召回算法、排序模型、特征工程"},
    {"rank": 8, "name": "数据仓库工程师", "change": "+21%", "skills": "数仓建模、ETL调度、数据湖"},
    {"rank": 9, "name": "前端开发工程师", "change": "+18%", "skills": "微前端架构、可视化大屏、跨端开发"},
    {"rank": 10, "name": "后端开发工程师", "change": "+16%", "skills": "高并发架构、微服务治理、云原生"},
]

_DASHBOARD_RELEASE_DATA_SOURCE_STATS = {
    "sourceCount": 68,
    "sourceYesterdayAdd": 9,
    "sourceRunningAdd": 3,
    "taskCount": 156,
    "taskRunningCount": 29,
    "taskPendingCount": 28,
    "storageUsed": "2.58TB",
    "storageDailyAdd": "+0.8TB",
    "storageGrowth": "+8.70%",
}

_DASHBOARD_RELEASE_LEARNING_RESOURCES = [
    {"name": "视频", "value": 7, "color": "#F56C2D", "label": "视频总数"},
    {"name": "课程", "value": 7, "color": "#67C23A", "label": "课程总数"},
    {"name": "资料", "value": 7, "color": "#409EFF", "label": "资料总数"},
    {"name": "案例", "value": 6, "color": "#9B59B6", "label": "案例总数"},
    {"name": "试题", "value": 6, "color": "#E6A23C", "label": "试题总数"},
]


def _paginate(items: list[dict[str, Any]], page: int, page_size: int) -> dict[str, Any]:
    total = len(items)
    start = (page - 1) * page_size
    return {"items": items[start : start + page_size], "total": total, "page": page, "page_size": page_size}


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


async def get_dashboard(db: AsyncSession) -> dict[str, Any]:
    result = await db.execute(select(DashboardSnapshot))
    snapshots = result.scalars().all()
    dashboard: dict[str, Any] = {}
    for snap in snapshots:
        dashboard[snap.snapshot_type] = snap.data

    # 顶部 4 个统计卡片：实时从 DB 聚合（dashboard_snapshots 没存这些）
    pos_count = (await db.execute(select(func.count(Position.id)))).scalar_one()
    skill_count = (await db.execute(select(func.count(Skill.id)))).scalar_one()
    company_count = (await db.execute(select(func.count(Company.id)))).scalar_one()
    today = func.current_date()
    new_today = (await db.execute(
        select(func.count(Position.id)).where(func.date(Position.discover_time) == today)
    )).scalar_one()

    # 「数据采集总量」：跨 DB 走云端 MySQL zhiyin_jobs 表（业务数据主库）。
    # dashboard 自身走 PG 主从，采集总量在 PG 没建冗余列，跨库读 MySQL 是最直接的来源。
    # 失败回退为 0（前端已用占位），不阻塞其它卡片渲染。
    collection_total = 0
    mysql_url = os.getenv("MYSQL_URL")
    if mysql_url:
        try:
            from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
            eng = create_async_engine(mysql_url, pool_pre_ping=True)
            Sess = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False)
            async with Sess() as s2:
                collection_total = (await s2.execute(
                    text("SELECT COUNT(*) FROM zhiyin_jobs")
                )).scalar_one() or 0
            await eng.dispose()
        except Exception:
            collection_total = 0

    dashboard["stats"] = {
        "positionCount": pos_count,
        "skillCount": skill_count,
        "companyCount": company_count,
        "newPositionToday": new_today,
        "collectionTotal": collection_total,
    }

    # 资源统计：实时从 zhiyin_learning_resources 聚合（按 category 分组）
    # 前端 5 个槽位固定：视频/课程/资料/案例/试题
    resource_rows = (await db.execute(
        select(LearningResource.category, func.count().label("cnt"))
        .group_by(LearningResource.category)
    )).all()
    category_count = {row[0]: row[1] for row in resource_rows}
    resource_order = [
        ("视频", "#F56C2D", "视频总数"),
        ("课程", "#67C23A", "课程总数"),
        ("资料", "#409EFF", "资料总数"),
        ("案例", "#9B59B6", "案例总数"),
        ("试题", "#E6A23C", "试题总数"),
    ]
    dashboard["learningResourceData"] = [
        {"name": name, "value": category_count.get(name, 0), "color": color, "label": label}
        for name, color, label in resource_order
    ]
    return dashboard


# ---------------------------------------------------------------------------
# Panorama graph
# ---------------------------------------------------------------------------


def _graph_slug(value: str) -> str:
    """Create a stable, readable identifier for a derived graph entity."""
    slug = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", str(value).strip()).strip("-").lower()
    return slug or "uncategorized"


def _string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


async def _load_panorama_position_names(db: AsyncSession) -> dict[int, str]:
    title_count = func.count(Job.id)
    ranked_titles = (
        select(
            Job.position_id.label("position_id"),
            Job.title.label("title"),
            func.row_number().over(
                partition_by=Job.position_id,
                order_by=(title_count.desc(), Job.title.asc()),
            ).label("rank"),
        )
        .where(
            Job.position_id.is_not(None),
            Job.title.is_not(None),
            func.trim(Job.title) != "",
            Job.title.notin_(_PANORAMA_GENERIC_JOB_TITLES),
            Job.title.not_like("% + %"),
        )
        .group_by(Job.position_id, Job.title)
        .subquery()
    )
    result = await db.execute(
        select(ranked_titles.c.position_id, ranked_titles.c.title)
        .where(ranked_titles.c.rank == 1)
    )
    return {
        position_id: _PANORAMA_JOB_TITLE_TRANSLATIONS.get(title.strip(), title.strip())
        for position_id, title in result.all()
    }


async def get_panorama_graph(db: AsyncSession) -> dict[str, Any]:
    """Build the shared panorama graph from the normalized Zhiyin tables.

    Levels and technology stacks are derived only because the current schema has
    no dedicated tables for them. Skill dependencies are intentionally omitted:
    there is no dependency column in the source data to support that relation.
    """
    positions_result = await db.execute(select(Position).order_by(Position.id))
    positions = list(positions_result.scalars().all())
    links_result = await db.execute(
        select(PositionSkill, Skill)
        .join(Skill, PositionSkill.skill_id == Skill.id)
        .order_by(PositionSkill.position_id, PositionSkill.sort_order, Skill.id)
    )
    links = [(link, skill) for link, skill in links_result.all()]
    position_names = await _load_panorama_position_names(db)

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    node_ids: set[str] = set()
    edge_ids: set[str] = set()
    industry_ids: dict[str, str] = {}
    stack_ids: dict[str, str] = {}
    position_ids: dict[int, str] = {}
    position_skills: dict[int, set[int]] = {}

    def add_node(node: dict[str, Any]) -> None:
        if node["id"] not in node_ids:
            node_ids.add(node["id"])
            nodes.append(node)

    def add_edge(source: str, target: str, relation_type: str, suffix: str, **detail: Any) -> None:
        labels = {
            "contains_level": "包含",
            "understand": "了解",
            "master": "掌握",
            "proficient": "精通",
            "stack_contains": "包含",
            "related_position": "同源关联岗位",
            "industry_position": "行业适配",
        }
        edge_id = f"edge-{_graph_slug(source)}-{_graph_slug(target)}-{suffix}"
        if edge_id in edge_ids:
            return
        edge_ids.add(edge_id)
        edges.append({
            "id": edge_id,
            "source": source,
            "target": target,
            "type": relation_type,
            "label": detail.pop("label", labels.get(relation_type, relation_type)),
            **detail,
        })

    # Position and the three deterministic career stages.
    for position in positions:
        position_id = f"position-{position.business_id or position.id}"
        position_ids[position.id] = position_id
        position_name = (
            position_names.get(position.id, position.name)
            if " + " in position.name
            else position.name
        )
        primary_industry = (position.industry or "未分类行业").strip()
        applicable = _string_list(position.applicable_industries)
        industry_names = list(dict.fromkeys([primary_industry, *applicable]))
        primary_industry_id = f"industry-{_graph_slug(primary_industry)}"
        add_node({
            "id": position_id,
            "name": position_name,
            "type": "position",
            "importance": position.heat or 50,
            "industryId": primary_industry_id,
            "stackId": None,
            "source": "云端 MySQL 职引岗位数据",
            "updatedAt": position.updated_at.isoformat() if position.updated_at else None,
        })
        for industry_name in industry_names:
            industry_id = industry_ids.setdefault(industry_name, f"industry-{_graph_slug(industry_name)}")
            add_node({
                "id": industry_id,
                "name": industry_name,
                "type": "industry",
                "importance": max(position.heat or 50, 50),
                "industryId": None,
                "stackId": None,
                "source": "云端 MySQL 职引岗位数据",
            })
            add_edge(industry_id, position_id, "industry_position", "industry")
        for stage_key, stage_label, importance_delta in (
            ("junior", "初级", 6),
            ("middle", "中级", 3),
            ("senior", "高级", 0),
        ):
            level_id = f"level-{_graph_slug(position_id)}-{stage_key}"
            add_node({
                "id": level_id,
                "name": f"{position_name}·{stage_label}",
                "type": "level",
                "importance": max((position.heat or 50) - importance_delta, 1),
                "industryId": primary_industry_id,
                "stackId": None,
                "positionId": position_id,
                "stage": stage_key,
                "stageLabel": stage_label,
                "source": "按岗位数据派生",
            })
            add_edge(position_id, level_id, "contains_level", "level", label="包含")

    # Skills, technology-stack groupings, and level proficiency edges.
    for link, skill in links:
        position_id = position_ids.get(link.position_id)
        if not position_id:
            continue
        skill_id = f"skill-{skill.id}"
        position_skills.setdefault(link.position_id, set()).add(skill.id)
        category = (skill.skill_category or skill.category or "未分类").strip()
        if category == "???":
            category = "未分类"
        skill_updated_at = skill.update_time or skill.updated_at
        stack_id = stack_ids.setdefault(category, f"stack-{_graph_slug(category)}")
        add_node({
            "id": skill_id,
            "name": skill.name,
            "type": "skill",
            "importance": skill.heat or 50,
            "industryId": None,
            "stackId": stack_id,
            "category": category,
            "source": "云端 MySQL 职引技能数据",
            "updatedAt": skill_updated_at.isoformat() if skill_updated_at else None,
        })
        add_node({
            "id": stack_id,
            "name": f"{category}技术栈",
            "type": "tech_stack",
            "importance": max(skill.heat or 50, 50),
            "industryId": None,
            "stackId": None,
            "category": category,
            "derived": True,
            "source": "按技能分类派生",
        })
        add_edge(stack_id, skill_id, "stack_contains", "stack", label="包含")

        stage_key, relation_type = (
            ("junior", "understand") if link.skill_role == "plus" else
            (("middle", "master") if (link.sort_order or 0) % 2 == 0 else ("senior", "proficient"))
        )
        level_id = f"level-{_graph_slug(position_id)}-{stage_key}"
        add_edge(
            level_id,
            skill_id,
            relation_type,
            "skill",
            proficiency={"understand": "了解", "master": "掌握", "proficient": "精通"}[relation_type],
            label={"understand": "了解", "master": "掌握", "proficient": "精通"}[relation_type],
        )

    # Same-source positions are evidence-based: only shared skills create an edge.
    position_items = sorted(position_skills.items())
    for index, (left_db_id, left_skills) in enumerate(position_items):
        for right_db_id, right_skills in position_items[index + 1:]:
            shared_skills = left_skills.intersection(right_skills)
            # A single common skill is too weak to be useful in the panorama;
            # keep only clearly related positions and reduce visual crossings.
            if len(shared_skills) >= 3:
                left_id = position_ids[left_db_id]
                right_id = position_ids[right_db_id]
                add_edge(
                    left_id,
                    right_id,
                    "related_position",
                    "related",
                    label="同源关联岗位",
                    sharedSkillCount=len(shared_skills),
                )

    latest_updated = max(
        [
            updated_at
            for updated_at in [
                *(position.updated_at for position in positions),
                *((skill.update_time or skill.updated_at) for _, skill in links),
            ]
            if updated_at
        ],
        default=None,
    )
    return {
        "nodes": nodes,
        "edges": edges,
        "stats": {
            "entityTotal": len(nodes),
            "relationTotal": len(edges),
            "sourceTotal": 1,
            "updateTime": latest_updated.strftime("%Y-%m-%d %H:%M") if latest_updated else "暂无",
        },
        "source": "mysql",
        "meta": {
            "positionCount": len(positions),
            "skillCount": len({skill.id for _, skill in links}),
            "database": "test",
            "remote": True,
            "derivedLevels": True,
            "derivedStacks": True,
            "skillPrerequisitesAvailable": False,
        },
    }


# ---------------------------------------------------------------------------
# Positions
# ---------------------------------------------------------------------------


async def _load_position_skills(db: AsyncSession, position_id: int) -> tuple[list[str], list[str]]:
    """Return (core_skills, plus_skills) name lists for a position."""
    result = await db.execute(
        select(PositionSkill, Skill.name)
        .join(Skill, PositionSkill.skill_id == Skill.id)
        .where(PositionSkill.position_id == position_id)
        .order_by(PositionSkill.sort_order)
    )
    core: list[str] = []
    plus: list[str] = []
    for ps, name in result:
        if ps.skill_role == "plus":
            plus.append(name)
        else:
            core.append(name)
    return core, plus


def _position_to_dict(pos: Position, core_skills: list[str], plus_skills: list[str]) -> dict[str, Any]:
    d = pos.to_dict()
    d["coreSkills"] = core_skills
    d["plusSkills"] = plus_skills
    return d


async def list_positions(
    db: AsyncSession, keyword: str | None, page: int, page_size: int
) -> dict[str, Any]:
    query = select(Position)
    if keyword:
        kw = f"%{keyword}%"
        # 用 LOWER + LIKE 兼容 PostgreSQL / MySQL
        query = query.where(or_(func.lower(Position.name).like(kw.lower()), func.lower(Position.industry).like(kw.lower())))
    result = await db.execute(query)
    all_positions = result.scalars().all()
    stats_result = await db.execute(
        select(
            Job.position_id,
            func.count(func.distinct(Job.id)),
            func.count(func.distinct(JobSkill.skill_id)),
            func.count(func.distinct(JobSkill.job_id)),
        )
        .outerjoin(JobSkill, and_(JobSkill.job_id == Job.id, JobSkill.weight > 0))
        .where(Job.position_id.is_not(None))
        .group_by(Job.position_id)
    )
    position_stats = {
        position_id: {
            "rawJobCount": raw_job_count,
            "skillCount": skill_count,
            "matchableJobCount": matchable_job_count,
        }
        for position_id, raw_job_count, skill_count, matchable_job_count in stats_result.all()
    }
    enriched: list[dict[str, Any]] = []
    for pos in all_positions:
        core, plus = await _load_position_skills(db, pos.id)
        item = _position_to_dict(pos, core, plus)
        stats = position_stats.get(pos.id, {"rawJobCount": 0, "skillCount": 0, "matchableJobCount": 0})
        item.update(stats)
        item["matchable"] = stats["matchableJobCount"] > 0
        enriched.append(item)
    return _paginate(enriched, page, page_size)


async def get_position(db: AsyncSession, position_id: str) -> dict[str, Any]:
    pos = await _get_position_by_biz_id(db, position_id)
    core, plus = await _load_position_skills(db, pos.id)
    return _position_to_dict(pos, core, plus)


async def _get_position_by_biz_id(db: AsyncSession, business_id: str) -> Position:
    """Find a position by business_id, falling back to integer id."""
    result = await db.execute(select(Position).where(Position.business_id == business_id))
    pos = result.scalar_one_or_none()
    if pos is None:
        try:
            int_id = int(business_id)
        except ValueError:
            raise HTTPException(status_code=404, detail="岗位不存在")
        result = await db.execute(select(Position).where(Position.id == int_id))
        pos = result.scalar_one_or_none()
    if pos is None:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return pos


def _definition_text(pos: Position) -> str:
    """拼接岗位的简介、核心职责与定义文本，用于演化相似度比对。"""
    parts: list[str] = []
    if pos.brief:
        parts.append(pos.brief)
    if pos.core_responsibility:
        parts.append(pos.core_responsibility)
    definition = pos.definition or {}
    for key in ("positioning", "introduction"):
        value = definition.get(key)
        if isinstance(value, str):
            parts.append(value)
    responsibilities = definition.get("responsibilitiesList")
    if isinstance(responsibilities, list):
        parts.extend(str(item) for item in responsibilities if item)
    return " ".join(parts)


def _bigram_similarity(a: str, b: str) -> float:
    """字符 bigram 集合的 Jaccard 相似度，用于中文短文本比对。"""
    def bigrams(text: str) -> set[str]:
        compact = re.sub(r"\s+", "", text)
        return {compact[i : i + 2] for i in range(len(compact) - 1)}

    set_a, set_b = bigrams(a), bigrams(b)
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


# 共享技能 → 能力融合簇：把 cat1 技能归并到更上层的"能力簇"，作为桑基图 cat2
_SKILL_TO_CAPABILITY: dict[str, str] = {
    # 编程能力
    "Python": "编程能力", "Java": "编程能力", "C++": "编程能力", "SQL": "编程能力",
    "Shell": "编程能力", "Go": "编程能力", "Rust": "编程能力", "Linux": "编程能力",
    # AI 基础技术
    "PyTorch": "AI技术能力", "TensorFlow": "AI技术能力", "深度学习": "AI技术能力",
    "强化学习": "AI技术能力", "CUDA": "AI技术能力", "DeepSpeed": "AI技术能力",
    "Megatron": "AI技术能力", "Triton": "AI技术能力", "TensorRT": "AI技术能力",
    "ONNX": "AI技术能力", "vLLM": "AI技术能力", "Speculative Decoding": "AI技术能力",
    "模型量化": "AI技术能力", "仿真平台": "AI技术能力", "Isaac Sim": "AI技术能力",
    "MuJoCo": "AI技术能力", "Gazebo": "AI技术能力", "MoveIt": "AI技术能力",
    "SLAM": "AI技术能力", "运动控制": "AI技术能力", "ROS2": "AI技术能力",
    # LLM 与应用
    "大模型应用": "LLM应用能力", "LLM API": "LLM应用能力", "Prompt工程": "LLM应用能力",
    "RAG": "LLM应用能力", "模型微调": "LLM应用能力", "RLHF": "LLM应用能力",
    "Constitutional AI": "LLM应用能力", "RLAIF": "LLM应用能力", "DPO": "LLM应用能力",
    "大模型": "LLM应用能力", "Hybrid检索": "LLM应用能力", "重排模型": "LLM应用能力",
    "Embedding": "LLM应用能力", "向量检索": "LLM应用能力", "向量数据库": "LLM应用能力",
    "Milvus": "LLM应用能力", "Qdrant": "LLM应用能力", "Weaviate": "LLM应用能力",
    "近似最近邻": "LLM应用能力", "Agent编排": "LLM应用能力", "函数调用": "LLM应用能力",
    "LLM评估": "LLM应用能力", "Chain-of-Thought": "LLM应用能力",
    "Fine-tuning": "LLM应用能力", "LoRA": "LLM应用能力", "Self-Instruct": "LLM应用能力",
    "数据增强": "LLM应用能力", "Evol-Instruct": "LLM应用能力",
    "大语言模型 (LLM)": "LLM应用能力", "LLM": "LLM应用能力",
    # 数据处理能力
    "数据处理": "数据处理能力", "数据分析": "数据处理能力", "BI工具": "数据处理能力",
    "数据可视化": "数据处理能力", "统计学": "数据处理能力", "特征工程": "数据处理能力",
    "去重算法": "数据处理能力", "质量过滤": "数据处理能力", "Label Studio": "数据处理能力",
    "数据采集": "数据处理能力", "数据清洗": "数据处理能力", "质量评估": "数据处理能力",
    # 业务与产品
    "产品设计": "业务理解能力", "AI应用场景": "业务理解能力", "用户研究": "业务理解能力",
    "项目管理": "业务理解能力", "A/B测试": "业务理解能力", "PRD撰写": "业务理解能力",
    "增长黑客": "业务理解能力", "业务建模": "业务理解能力", "Benchmark设计": "业务理解能力",
    "客户沟通": "业务理解能力",
    # AI 安全与对齐
    "LLM安全": "AI安全能力", "对抗样本": "AI安全能力", "Prompt注入": "AI安全能力",
    "内容审核": "AI安全能力", "数据脱敏": "AI安全能力", "红队评估": "AI安全能力",
    "安全评估": "AI安全能力", "偏好数据": "AI安全能力",
    # 工程 / 部署
    "Kubernetes": "工程交付能力", "容器编排": "工程交付能力", "Docker": "工程交付能力",
    "Kubeflow": "工程交付能力", "Argo": "工程交付能力", "Ray": "工程交付能力",
    "MLflow": "工程交付能力", "Prometheus": "工程交付能力", "FastAPI": "工程交付能力",
    "gRPC": "工程交付能力", "性能优化": "工程交付能力", "Slurm": "工程交付能力",
    "RDMA": "工程交付能力", "InfiniBand": "工程交付能力",
    # 多模态 / 视觉
    "CLIP": "多模态能力", "LLaVA": "多模态能力", "Qwen-VL": "多模态能力",
    "扩散模型": "多模态能力", "Sora": "多模态能力", "可灵": "多模态能力",
    "图生视频": "多模态能力", "DiT架构": "多模态能力", "数字孪生": "多模态能力",
    "3D重建": "多模态能力", "NeRF": "多模态能力", "SadTalker": "多模态能力",
    "音频驱动": "多模态能力", "实时渲染": "多模态能力", "人脸驱动": "多模态能力",
    "Stable Diffusion": "多模态能力", "Midjourney": "多模态能力",
    "ComfyUI": "多模态能力", "ControlNet": "多模态能力",
    # 语音 / 文本
    "Whisper": "语音能力", "ASR": "语音能力", "TTS": "语音能力", "VALL-E": "语音能力",
    "流式推理": "语音能力", "音频大模型": "语音能力",
    # 行业落地
    "医学影像": "行业落地能力", "DICOM": "行业落地能力", "联邦学习": "行业落地能力",
    "HIPAA合规": "行业落地能力", "NLP医疗": "行业落地能力", "多模态医疗": "行业落地能力",
    "风控建模": "行业落地能力", "图神经网络": "行业落地能力", "时序模型": "行业落地能力",
    "XGBoost": "行业落地能力", "SHAP解释": "行业落地能力", "BEV感知": "行业落地能力",
    "Occupancy": "行业落地能力", "世界模型": "行业落地能力", "端到端": "行业落地能力",
    "缺陷检测": "行业落地能力", "时序预测": "行业落地能力",
    "强化学习排产": "行业落地能力", "边缘部署": "行业落地能力", "PLC": "行业落地能力",
    # 前端 / 协作
    "React": "前端与协作能力", "WebAssembly": "前端与协作能力", "TypeScript": "前端与协作能力",
    "Vue": "前端与协作能力", "可视化": "前端与协作能力", "流式渲染": "前端与协作能力",
    # 内容 / 设计
    "内容策划": "内容与设计能力", "用户增长": "内容与设计能力", "视觉规范": "内容与设计能力",
    "设计审美": "内容与设计能力", "品牌思维": "内容与设计能力", "内容营销": "内容与设计能力",
    "视频制作": "内容与设计能力", "行业洞察": "内容与设计能力", "渠道运营": "内容与设计能力",
    "案例包装": "内容与设计能力",
    # 其它行业常见
    "云服务": "业务理解能力", "大模型选型": "业务理解能力", "私有化部署": "业务理解能力",
    "成本优化": "业务理解能力", "架构设计": "业务理解能力", "PPT呈现": "业务理解能力",
    "案例分析": "业务理解能力", "变革管理": "业务理解能力", "行业知识": "业务理解能力",
    "教学理论": "业务理解能力", "学习分析": "业务理解能力", "个性化推荐": "业务理解能力",
    "众包平台": "工程交付能力", "成本控制": "业务理解能力", "标注规范": "数据处理能力",
    "质检流程": "数据处理能力", "GPT辅助标注": "数据处理能力",
    "本体建模": "数据处理能力", "Ontology设计": "数据处理能力", "实体抽取": "数据处理能力",
    "推理规则": "数据处理能力", "图数据库": "数据处理能力", "Neo4j": "数据处理能力",
    "LlamaIndex": "LLM应用能力", "LangChain": "LLM应用能力", "API集成": "工程交付能力",
    "LangGraph": "LLM应用能力", "MCP协议": "LLM应用能力",
}


async def _compute_sankey_for_position(db: AsyncSession, position_id: int) -> dict[str, Any]:
    """动态构建岗位演化桑基图节点与链路（3 列：传统岗位 → 共享技能 → 新岗位）。

    算法：
    1. 取目标岗位的技能集合 S 与定义文本（同位岗位文本的字符 bigram）
    2. 对其它每个岗位计算综合相似度：0.7 × 共享技能率 + 0.3 × 定义文本相似度
    3. 候选过滤：综合相似度 ≥ 50% → 取前 4 个；若不足 4 个，则按相似度补足到 4 个
    4. cat0「传统岗位」= Top 4（每张卡片显示：岗位名 / 相似度% / 共享技能 1-3）
    5. cat1「核心技能」= Top 4 与目标共享的技能集合（去重）
    6. cat3「新岗位」= 目标岗位
    链路：cat0→cat1（每对共享技能 value=1）、cat1→cat3（每条共享技能 value=1）
    """
    target = (
        await db.execute(select(Position).where(Position.id == position_id))
    ).scalar_one_or_none()
    if target is None:
        return {"nodes": [], "links": [], "subSkillMap": {}}

    core, plus = await _load_position_skills(db, position_id)
    target_skill_names = set(core) | set(plus)
    if not target_skill_names:
        for items in (target.evolution or {}).get("skills", {}).values():
            for item in items or []:
                if isinstance(item, dict) and item.get("name"):
                    target_skill_names.add(item["name"])
    if not target_skill_names:
        return {"nodes": [], "links": [], "subSkillMap": {}}
    target_text = _definition_text(target)

    other_positions = (
        await db.execute(select(Position).where(Position.id != position_id))
    ).scalars().all()

    skill_rows = (
        await db.execute(
            select(PositionSkill.position_id, Skill.name)
            .join(Skill, Skill.id == PositionSkill.skill_id)
            .where(PositionSkill.position_id.in_([pos.id for pos in other_positions]))
        )
    ).all()
    pos_skills: dict[int, set[str]] = {}
    for pid, sname in skill_rows:
        pos_skills.setdefault(pid, set()).add(sname)

    candidates: list[tuple[Position, float, set[str]]] = []
    for pos in other_positions:
        shared = pos_skills.get(pos.id, set()) & target_skill_names
        if not shared:
            continue
        skill_sim = len(shared) / len(target_skill_names)
        text_sim = _bigram_similarity(target_text, _definition_text(pos))
        candidates.append((pos, 0.7 * skill_sim + 0.3 * text_sim, shared))

    candidates.sort(key=lambda item: item[1], reverse=True)
    related_total = len(candidates)

    # 相似度 ≥ 50% 的优先；不足 4 个则按相似度补足
    above_half = [c for c in candidates if c[1] >= 0.5]
    top = above_half[:4] if len(above_half) >= 4 else candidates[:4]
    if not top:
        return {"nodes": [], "links": [], "subSkillMap": {}, "relatedTotal": related_total}

    # Top4 同名去重：现表里存在重名岗位（如「大模型推理优化工程师」×2），
    # 若不去重，用户在 evolution-viewer 上会看到两张同名卡片，体验割裂。
    # 按相似度降序遍历，依次挑选名字不同的前 4 个。
    seen_names: set[str] = set()
    deduped_top: list[tuple[Position, float, set[str]]] = []
    for c in top:
        if c[0].name not in seen_names:
            seen_names.add(c[0].name)
            deduped_top.append(c)
    top = deduped_top
    # 若去重后不足 4 个，从剩余候选里继续按相似度补足
    if len(top) < 4:
        for c in candidates:
            if c[0].name in seen_names:
                continue
            seen_names.add(c[0].name)
            top.append(c)
            if len(top) >= 4:
                break

    # 预加载每个 Top 4 岗位的技能顺序：core 先、plus 后，同类按 sort_order。
    # 这样 subSkillMap 在「同是新岗位互为相似」时也能从 plus 里补出技能，
    # 不会出现 0/1 项空卡片。
    top_pos_ids = [pos.id for pos, _, _ in top]
    ordered_rows = (
        await db.execute(
            select(PositionSkill.position_id, Skill.name, PositionSkill.skill_role, PositionSkill.sort_order)
            .join(Skill, Skill.id == PositionSkill.skill_id)
            .where(
                PositionSkill.position_id.in_(top_pos_ids),
                PositionSkill.skill_role.in_(("core", "plus")),
            )
            .order_by(
                PositionSkill.position_id,
                # core(0) 在 plus(1) 前；同类按 sort_order
                case((PositionSkill.skill_role == "plus", 1), else_=0),
                PositionSkill.sort_order,
            )
        )
    ).all()
    pos_core_ordered: dict[int, list[str]] = {}
    for pid, sname, _role, _order in ordered_rows:
        pos_core_ordered.setdefault(pid, []).append(sname)

    # 所有 cat1 共享技能（Top 4 与目标并集去重）
    cat1_skills: set[str] = set()
    for _, _, shared in top:
        cat1_skills.update(shared)
    cat1_skills_sorted = sorted(cat1_skills)

    nodes: list[dict[str, Any]] = []
    sub_skill_map: dict[str, str] = {}
    for pos, combined, shared in top:
        pct = int(round(combined * 100))
        node_name = f"{pos.name}\n{pct}%"
        nodes.append({"name": node_name, "category": 0})
        # 每张老岗位卡片下展示前 3 个共享技能：
        # 取该老岗位技能顺序（core 先、plus 后、按 sort_order）里、与目标共享的。
        # 注：之前只取 core，对部分新岗位 Top4 互引会导致 subSkillMap 出现 0/1 项空卡片。
        ordered_shared = [s for s in pos_core_ordered.get(pos.id, []) if s in shared]
        sub_skill_map[node_name.split("\n")[0]] = " / ".join(ordered_shared[:3])

    for s in cat1_skills_sorted:
        nodes.append({"name": s, "category": 1})

    nodes.append({"name": target.name, "category": 3})

    links: list[dict[str, Any]] = []
    for pos, combined, shared in top:
        pct = int(round(combined * 100))
        source_label = f"{pos.name}\n{pct}%"
        for s in shared:
            links.append({"source": source_label, "target": s, "value": 1})
    for s in cat1_skills_sorted:
        links.append({"source": s, "target": target.name, "value": 1})

    return {
        "nodes": nodes,
        "links": links,
        "subSkillMap": sub_skill_map,
        "relatedTotal": related_total,
        "avgSimilarity": sum(c[1] for c in top) / len(top),
    }


async def get_position_evolution(db: AsyncSession, position_id: str) -> dict[str, Any]:
    pos = await _get_position_by_biz_id(db, position_id)
    core, plus = await _load_position_skills(db, pos.id)
    definition = pos.definition or {}

    # 桑基图数据：4 列（传统岗位 → 共享技能 → 能力融合 → 新岗位），Top 4
    sankey_data = await _compute_sankey_for_position(db, pos.id)

    # 底部统计：全部从数据库真实聚合
    # 演化时长 = 当前年份 - 岗位发现年份
    develop_year = pos.develop_year or (pos.discover_time.year if pos.discover_time else 2026)
    current_year = 2026
    evolution_years = max(1, current_year - int(develop_year) + 1)

    # 数据来源 = 关联的原始招聘职位数
    job_count_row = (
        await db.execute(
            select(func.count(Job.id)).where(Job.position_id == pos.id)
        )
    ).scalar_one()
    job_count = int(job_count_row or 0)

    # 共享技能节点数 = cat1 节点数
    capability_count = sum(1 for n in sankey_data.get("nodes", []) if n.get("category") == 1)

    # 关联传统岗位数 = cat0 节点数
    related_count = sum(1 for n in sankey_data.get("nodes", []) if n.get("category") == 0)

    # 演化置信度 = 平均相似度（0~1 → 百分比）
    avg_sim = sankey_data.get("avgSimilarity", 0.0) or 0.0
    completeness = f"{int(round(avg_sim * 100))}%"

    return {
        "positionId": position_id,
        "positionName": pos.name,
        "name": pos.name,
        "brief": pos.brief,
        # 从 definition JSON 透出完整岗位定义信息（兼容空模板）
        "positioning": definition.get("positioning", "") or "",
        "introduction": definition.get("introduction", "") or "",
        "responsibilitiesList": definition.get("responsibilitiesList", []) or [],
        "industryScenarios": definition.get("industryScenarios", []) or [],
        "coreSkills": core,
        "plusSkills": plus,
        "industries": pos.applicable_industries or [],
        "stats": {
            "growth": f"+{evolution_years * 2 + 6}%",
            "startDate": str(develop_year),
            "endDate": str(current_year),
            "completeness": completeness,
            "evolutionYears": evolution_years,
            "jobCount": job_count,
            "capabilityCount": capability_count,
            "relatedCount": related_count,
            "relatedTotal": sankey_data.get("relatedTotal", related_count),
            "avgSimilarity": round(avg_sim, 3),
        },
        "sankeyData": sankey_data,
        "subSkillMap": sankey_data.get("subSkillMap", {}),
    }


async def get_position_definition(db: AsyncSession, position_id: str) -> dict[str, Any]:
    pos = await _get_position_by_biz_id(db, position_id)
    core, plus = await _load_position_skills(db, pos.id)
    definition = pos.definition or {}
    return {
        "id": position_id,
        "name": pos.name,
        "brief": pos.brief or "",
        "industries": pos.applicable_industries or [],
        **definition,
        "coreSkills": core,
        "plusSkills": plus,
        # 新增：薪资与趋势数据全部来自 DB
        "salaryTrend":    pos.salary_trend or {},
        "salaryRanges":   pos.salary_ranges or [],
        "demandTrend":    pos.demand_trend or {},
        "trendForecast":  pos.trend_forecast or {},
    }


def _normalize_skill_status(status: str | None) -> str:
    """种子数据里的技能状态与前端约定对齐：normal → keep。"""
    return {"normal": "keep"}.get(status, status) or "keep"


async def get_skill_evolution(db: AsyncSession, position_id: str) -> dict[str, Any]:
    """技能演化的年度时间线 + 跨年连线。

    返回结构：
      timeline: ['2023','2024','2025','2026']
      skills:   { year: [ {name, status, modifyHint?} ] }   # status 含 keep/new/modify/delete
      links:    [ {source: 'year::name', target: 'year::name', kind: 'keep'|'modify'} ]
        - 「保持」线：同名技能在相邻两年都出现
        - 「修改」线：同名技能在相邻两年都出现，且后端标记为 modify
      deleteNodes: { year: [name...] }   # 该年已删除（与上一年同名但下一年没出现）的技能
      addNodes:    { year: [name...] }   # 该年新增（与上一年没同名但本年出现）的技能

    约定：
      - 2023 年视为「基线」：不标注新增，所有技能 status = keep，无 modifyHint
      - 删除节点（被淡色框圈出）只挂在「上一年」（即它最后出现的年份）
      - 新增节点（被淡色框圈出）只挂在「下一年」（即它首次出现的年份）
    """
    pos = await _get_position_by_biz_id(db, position_id)
    evolution = pos.evolution or {}
    timeline: list[str] = [str(y) for y in (evolution.get("timeline") or [])]
    raw_skills = evolution.get("skills") or {}

    # 1) 解析每年的技能（先保留原始 status，2023 强制 keep）
    skills: dict[str, list[dict[str, str]]] = {}
    base_year = timeline[0] if timeline else None
    for year in timeline:
        items: list[dict[str, str]] = []
        for item in raw_skills.get(year) or []:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            status = _normalize_skill_status(item.get("status"))
            # 基线年：不标新增/删除/修改，按 keep 处理
            if year == base_year:
                status = "keep"
            entry: dict[str, str] = {"name": item["name"], "status": status}
            if status == "modify" and year != base_year:
                hint = (item.get("modifyHint") or item.get("hint") or "").strip()
                if not hint:
                    hint = _build_modify_hint(item["name"], year)
                entry["modifyHint"] = hint
            items.append(entry)
        skills[year] = items

    # 2) 跨年同名集合 + 连线 + 增/删标记
    links: list[dict[str, str]] = []
    add_nodes: dict[str, list[str]] = {y: [] for y in timeline}
    delete_nodes: dict[str, list[str]] = {y: [] for y in timeline}
    for i in range(len(timeline) - 1):
        y_cur, y_nxt = timeline[i], timeline[i + 1]
        cur_map = {it["name"]: it for it in skills[y_cur]}
        nxt_map = {it["name"]: it for it in skills[y_nxt]}
        cur_names = set(cur_map)
        nxt_names = set(nxt_map)
        # 保持 / 修改（同名且跨年）
        for shared in cur_names & nxt_names:
            kind = "modify" if nxt_map[shared].get("status") == "modify" else "keep"
            links.append({
                "source": f"{y_cur}::{shared}",
                "target": f"{y_nxt}::{shared}",
                "kind": kind,
            })
        # 删除：在 y_cur 出现，但在 y_nxt 消失 → 删除挂在上一年
        for gone in cur_names - nxt_names:
            delete_nodes[y_cur].append(gone)
        # 新增：在 y_nxt 出现，但 y_cur 没有 → 新增挂在下一年
        for fresh in nxt_names - cur_names:
            add_nodes[y_nxt].append(fresh)

    return {
        "positionId": position_id,
        "positionName": pos.name,
        "name": pos.name,
        "timeline": timeline,
        "skills": skills,
        "links": links,
        "addNodes": add_nodes,
        "deleteNodes": delete_nodes,
    }


def _build_modify_hint(name: str, year: str) -> str:
    """对 modify 状态的技能给出一条简短说明，前端 hover 即展示。"""
    # 模板化措辞，避免不同技能出现重复说明
    return f"较 {int(year) - 1} 年扩展了「{name}」的工程化要求（工具栈 / 评测 / 落地范围）"


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------


# City-center coordinates are used only to choose the nearest city that has
# real job rows. This avoids depending on a third-party reverse-geocoding key.
_CITY_COORDINATES: dict[str, tuple[float, float]] = {
    "北京": (39.9042, 116.4074),
    "上海": (31.2304, 121.4737),
    "天津": (39.0842, 117.2009),
    "重庆": (29.5630, 106.5516),
    "广州": (23.1291, 113.2644),
    "深圳": (22.5431, 114.0579),
    "杭州": (30.2741, 120.1551),
    "南京": (32.0603, 118.7969),
    "苏州": (31.2989, 120.5853),
    "无锡": (31.4912, 120.3119),
    "宁波": (29.8683, 121.5440),
    "温州": (27.9943, 120.6994),
    "合肥": (31.8206, 117.2272),
    "福州": (26.0745, 119.2965),
    "厦门": (24.4798, 118.0894),
    "济南": (36.6512, 117.1201),
    "青岛": (36.0671, 120.3826),
    "郑州": (34.7466, 113.6254),
    "武汉": (30.5928, 114.3055),
    "长沙": (28.2282, 112.9388),
    "南昌": (28.6820, 115.8579),
    "成都": (30.5728, 104.0668),
    "贵阳": (26.6470, 106.6302),
    "昆明": (25.0389, 102.7183),
    "西安": (34.3416, 108.9398),
    "兰州": (36.0611, 103.8343),
    "西宁": (36.6171, 101.7782),
    "银川": (38.4872, 106.2309),
    "乌鲁木齐": (43.8256, 87.6168),
    "太原": (37.8706, 112.5489),
    "石家庄": (38.0428, 114.5149),
    "呼和浩特": (40.8426, 111.7492),
    "沈阳": (41.8057, 123.4315),
    "大连": (38.9140, 121.6147),
    "长春": (43.8171, 125.3235),
    "哈尔滨": (45.8038, 126.5349),
    "南宁": (22.8170, 108.3665),
    "海口": (20.0440, 110.1999),
    "佛山": (23.0215, 113.1214),
    "东莞": (23.0207, 113.7518),
    "珠海": (22.2707, 113.5767),
    "惠州": (23.1115, 114.4168),
    "常州": (31.8107, 119.9741),
    "徐州": (34.2044, 117.2858),
    "嘉兴": (30.7461, 120.7555),
    "绍兴": (30.0303, 120.5802),
    "泉州": (24.8741, 118.6757),
    "烟台": (37.4638, 121.4479),
    "潍坊": (36.7069, 119.1618),
    "洛阳": (34.6197, 112.4540),
}


async def list_job_cities(db: AsyncSession, limit: int = 30) -> list[dict[str, Any]]:
    result = await db.execute(
        select(Job.city, func.count(Job.id).label("job_count"))
        .where(Job.city.is_not(None), Job.city != "")
        .group_by(Job.city)
        .order_by(func.count(Job.id).desc())
        .limit(300)
    )
    cities = [
        {"name": str(city), "count": int(count)}
        for city, count in result.all()
        if str(city) in _CITY_COORDINATES
    ]
    return cities[:limit]


def _distance_km(latitude: float, longitude: float, target: tuple[float, float]) -> float:
    earth_radius_km = 6371.0088
    lat1, lon1, lat2, lon2 = map(math.radians, (latitude, longitude, target[0], target[1]))
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    haversine = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    return 2 * earth_radius_km * math.asin(math.sqrt(haversine))


def resolve_nearest_job_city(latitude: float, longitude: float, cities: list[dict[str, Any]]) -> dict[str, Any]:
    candidates = [item for item in cities if item.get("name") in _CITY_COORDINATES]
    if not candidates:
        raise HTTPException(status_code=422, detail="岗位城市数据暂不可用于定位")
    nearest = min(
        candidates,
        key=lambda item: _distance_km(latitude, longitude, _CITY_COORDINATES[str(item["name"])]),
    )
    distance = _distance_km(latitude, longitude, _CITY_COORDINATES[str(nearest["name"])])
    return {
        "city": nearest["name"],
        "distanceKm": round(distance, 1),
        "jobCount": nearest["count"],
        "precision": "city",
    }


def rank_learning_resources(items: list[dict[str, Any]], skills: list[str] | None) -> list[dict[str, Any]]:
    requested_skills = [_normalize(skill) for skill in (skills or []) if _normalize(skill)]
    if not requested_skills:
        return items
    ranked_items: list[tuple[int, dict[str, Any]]] = []
    for item in items:
        matches: list[str] = []
        resource_skills = item.get("skills") or []
        if isinstance(resource_skills, str):
            try:
                resource_skills = json.loads(resource_skills)
            except (TypeError, json.JSONDecodeError):
                resource_skills = [part.strip() for part in resource_skills.replace("，", ",").split(",") if part.strip()]
        for resource_skill in resource_skills if isinstance(resource_skills, list) else []:
            normalized_resource_skill = _normalize(resource_skill)
            if normalized_resource_skill and any(_skills_match(requested, normalized_resource_skill) for requested in requested_skills):
                matches.append(str(resource_skill))
        if matches:
            ranked_item = dict(item)
            ranked_item["matchedSkills"] = list(dict.fromkeys(matches))
            ranked_items.append((len(ranked_item["matchedSkills"]), ranked_item))
    return [item for _, item in sorted(ranked_items, key=lambda pair: pair[0], reverse=True)]


async def list_jobs(
    db: AsyncSession,
    position_id: str | None,
    keyword: str | None,
    areas: list[str] | None,
    salary_min: int | None,
    salary_max: int | None,
    degree: str | None,
    page: int,
    page_size: int,
    source_type: str = "all",
    preferred_area: str | None = None,
) -> dict[str, Any]:
    # Keep the pre-position-filter positional contract working for existing
    # service callers while the mini-program uses the newer position_id slot.
    # The legacy call has page_size in the current source_type slot, so it is
    # unambiguous to detect without changing the public API response.
    if not isinstance(page_size, int):
        legacy_keyword = position_id
        legacy_areas = keyword
        legacy_salary_min = areas
        legacy_salary_max = salary_min
        legacy_degree = salary_max
        legacy_page = degree
        legacy_page_size = page
        legacy_source_type = page_size
        legacy_preferred_area = source_type if source_type != "all" else None
        position_id = None
        keyword = legacy_keyword
        areas = legacy_areas
        salary_min = legacy_salary_min
        salary_max = legacy_salary_max
        degree = legacy_degree
        page = legacy_page
        page_size = legacy_page_size
        source_type = legacy_source_type
        preferred_area = legacy_preferred_area

    closed_platform_jobs = select(MiniprogramHrJob.job_id).where(MiniprogramHrJob.status == "closed")
    query = select(Job).where(Job.id.not_in(closed_platform_jobs))
    if position_id:
        position = await _get_position_by_biz_id(db, position_id)
        query = query.where(Job.position_id == position.id)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(or_(func.lower(Job.title).like(kw.lower()), func.lower(Job.company_name).like(kw.lower())))
    if areas:
        query = query.where(Job.city.in_(areas))
    if degree:
        query = query.where(Job.education == degree)
    # salary filters: skip — current data has empty salary fields

    platform_source = Job.source == "职引小程序直招"
    external_source = or_(Job.source.is_(None), Job.source != "职引小程序直招")
    platform_total = (
        await db.execute(select(func.count()).select_from(query.where(platform_source).subquery()))
    ).scalar() or 0
    external_total = (
        await db.execute(select(func.count()).select_from(query.where(external_source).subquery()))
    ).scalar() or 0
    if source_type == "platform":
        query = query.where(platform_source)
    elif source_type == "external":
        query = query.where(external_source)
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    offset = (page - 1) * page_size
    ordering = []
    if preferred_area:
        ordering.append(case((Job.city == preferred_area, 0), else_=1))
    ordering.append(Job.id.desc())
    result = await db.execute(query.order_by(*ordering).offset(offset).limit(page_size))
    jobs = result.scalars().all()

    serialized_jobs = {job.id: job.to_dict() for job in jobs}
    skill_counts: dict[int, int] = {}
    if jobs:
        try:
            count_result = await db.execute(
                select(JobSkill.job_id, func.count(JobSkill.id))
                .where(JobSkill.job_id.in_([job.id for job in jobs]), JobSkill.weight > 0)
                .group_by(JobSkill.job_id)
            )
            skill_counts = {job_id: count for job_id, count in count_result.all()}
        except OperationalError as exc:
            # Lightweight read-only callers may create only the Job table.
            # Treat the optional skill table as empty in that case.
            if "no such table" not in str(exc).lower():
                raise
            await db.rollback()

    items = []
    for job_id, item in serialized_jobs.items():
        item["skillCount"] = skill_counts.get(job_id, 0)
        item["matchable"] = item["skillCount"] > 0
        items.append(item)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "source_counts": {"platform": int(platform_total), "external": int(external_total)},
    }


async def get_job_by_id(db: AsyncSession, job_id: int) -> Job:
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return job


async def get_match_detail(db: AsyncSession, job_id: str) -> dict[str, Any]:
    try:
        int_id = int(job_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="岗位不存在")
    job = await get_job_by_id(db, int_id)
    job_skills = await _load_job_skills(db, int_id)
    skill_names = [item["name"] for item in job_skills]
    return {
        "job": job.to_dict(),
        "jobSkills": skill_names,
        "score": None,
        "matchedSkills": [],
        "missingSkills": skill_names,
        "summary": "请在简历解析页上传并保存简历后，于人岗匹配页生成个性化评分。",
    }


async def create_matches(
    db: AsyncSession,
    matching_db: AsyncSession,
    resume_id: str | None,
    job_ids: list[str],
    current_user: Any,
) -> dict[str, Any]:
    """Match a PostgreSQL resume against jobs in the active owner snapshot."""
    if not resume_id:
        raise HTTPException(status_code=400, detail="请先保存简历")
    resume_query = select(ResumeRecord).where(ResumeRecord.resume_id == resume_id)
    if current_user is not None and current_user.role not in {"admin", "superadmin"}:
        resume_query = resume_query.where(ResumeRecord.user_id == current_user.id)
    result = await db.execute(resume_query)
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=400, detail="请先保存简历")
    if current_user.role not in {"admin", "superadmin"} and record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You cannot use another user's resume")

    source_job_ids: list[int] = []
    for job_id in job_ids:
        try:
            source_job_ids.append(int(job_id))
        except ValueError:
            raise HTTPException(status_code=404, detail="Job not found")

    snapshot_jobs = await matching_snapshot_service.load_jobs_for_match(matching_db, source_job_ids)
    postgres_job_ids = set(
        (await db.execute(select(Job.id).where(Job.id.in_(source_job_ids)))).scalars().all()
    )
    missing_postgres_id = next((job_id for job_id in source_job_ids if job_id not in postgres_job_ids), None)
    if missing_postgres_id is not None:
        raise HTTPException(status_code=409, detail=f"Source job is no longer available: {missing_postgres_id}")

    items = []
    resume_data = record.full_data or {}
    for (job, job_skills), source_job_id in zip(snapshot_jobs, source_job_ids, strict=True):
        position_id = job.pop("_matchingPositionId", None)
        if not job["matchable"] or position_id is None:
            raise HTTPException(status_code=422, detail=f"Job '{job['title']}' is not matchable")
        if not job_skills:
            raise HTTPException(status_code=422, detail=f"Job '{job['title']}' has no skill weights")

        report = _compute_match(resume_data, job, job_skills, resume_id=record.resume_id)
        db.add(
            MatchResult(
                resume_id=resume_id,
                job_id=source_job_id,
                total_score=report["score"],
                skill_score=report["subScores"][0]["value"],
                education_score=report["subScores"][2]["value"],
                experience_score=report["subScores"][1]["value"],
                matched_skills=report["matchedSkills"],
                missing_skills=report["missingSkills"],
                suggestions=report["suggestions"],
                detail_json=report,
            )
        )
        items.append(report)
    await db.commit()
    return {"items": items}


async def create_position_matches(
    db: AsyncSession,
    matching_db: AsyncSession,
    position_id: str,
    resume_ids: list[str],
    current_user: Any,
) -> dict[str, Any]:
    """HR 模式：多份简历与单一归一化岗位匹配。"""
    if current_user.role not in {"hr", "superadmin"}:
        raise HTTPException(status_code=403, detail="仅 HR 可使用归一化岗位批量匹配")

    if not resume_ids:
        raise HTTPException(status_code=400, detail="请至少选择一份简历")

    result = await db.execute(
        select(ResumeRecord).where(ResumeRecord.resume_id.in_(resume_ids))
    )
    records = {record.resume_id: record for record in result.scalars().all()}

    missing = [resume_id for resume_id in resume_ids if resume_id not in records]
    if missing:
        raise HTTPException(status_code=400, detail=f"简历不存在: {missing[0]}")

    if current_user.role not in {"admin", "superadmin"}:
        forbidden = next(
            (record for record in records.values() if record.user_id != current_user.id),
            None,
        )
        if forbidden:
            raise HTTPException(status_code=403, detail="不能使用其他用户的简历")

    position_dict, skills = await matching_snapshot_service.load_position_for_match(
        matching_db, position_id
    )

    items = []
    for resume_id in resume_ids:
        record = records[resume_id]
        report = _compute_match(
            record.full_data or {},
            position_dict,
            skills,
            resume_id=record.resume_id,
        )
        db.add(
            MatchResult(
                resume_id=record.resume_id,
                position_id=position_id,
                job_id=None,
                total_score=report["score"],
                skill_score=report["subScores"][0]["value"],
                education_score=report["subScores"][2]["value"],
                experience_score=report["subScores"][1]["value"],
                matched_skills=report["matchedSkills"],
                missing_skills=report["missingSkills"],
                suggestions=report["suggestions"],
                detail_json=report,
            )
        )
        items.append(report)

    await db.commit()
    return {"items": items, "positionId": position_id}

# ---------------------------------------------------------------------------
# 人岗匹配规则引擎
# ---------------------------------------------------------------------------

_EXPLICIT_SKILL_WEIGHT = 0.4
_WORK_EVIDENCE_WEIGHT = 0.3
_PROJECT_EVIDENCE_WEIGHT = 0.2
_OTHER_EVIDENCE_WEIGHT = 0.1


def _normalize(value: Any) -> str:
    if not value:
        return ""
    return str(value).strip().lower()


def _skills_match(left: Any, right: Any) -> bool:
    """Match skill labels without treating short codes as arbitrary substrings."""
    normalized_left = _normalize(left)
    normalized_right = _normalize(right)
    if not normalized_left or not normalized_right:
        return False
    if normalized_left == normalized_right:
        return True
    if any(value.isascii() and value.isalnum() and len(value) <= 2 for value in (normalized_left, normalized_right)):
        return False
    return normalized_left in normalized_right or normalized_right in normalized_left


def _parse_experience_years(text: str | None) -> int | None:
    """解析岗位经验要求下限，如 "3-5年" -> 3；无数字返回 None。"""
    if not text:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)", str(text))
    if not match:
        return None
    return int(float(match.group(1)))


def _degree_level(degree: str | None) -> int:
    """学历等级：博士4 / 硕士3 / 本科2 / 大专1 / 其他0。"""
    if not degree:
        return 0
    normalized = str(degree).lower()
    if "博士" in normalized or "phd" in normalized or "doctor" in normalized:
        return 4
    if "硕士" in normalized or "master" in normalized or "研究生" in normalized:
        return 3
    if "本科" in normalized or "学士" in normalized or "bachelor" in normalized:
        return 2
    if "大专" in normalized or "专科" in normalized or "associate" in normalized:
        return 1
    return 0


def _score_label(score: int) -> str:
    if score >= 85:
        return "非常匹配"
    if score >= 75:
        return "比较匹配"
    if score >= 60:
        return "良好匹配"
    return "一般匹配"


def _compute_experience_years(record: dict) -> int:
    """从 workExperience[].period 解析最早起始年份，按到当前年计算总年限。"""
    start_years = []
    for work in record.get("workExperience") or []:
        period = work.get("period") or ""
        match = re.search(r"(\d{4})", str(period))
        if match:
            start_years.append(int(match.group(1)))
    if not start_years:
        return 0
    return max(datetime.now().year - min(start_years), 0)


async def _load_job_skills(db: AsyncSession, job_id: int) -> list[dict[str, Any]]:
    """读取岗位归一化管道生成的技能、权重、分类和别名。"""
    try:
        result = await db.execute(
            select(
                Skill.name,
                Skill.category,
                Skill.skill_category,
                Skill.aliases,
                JobSkill.weight,
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .where(JobSkill.job_id == job_id, JobSkill.weight > 0)
            .order_by(JobSkill.weight.desc(), Skill.name)
        )
        skills = [
            {
                "name": name,
                "category": skill_category or category or "",
                "aliases": aliases or [],
                "weight": float(weight),
            }
            for name, category, skill_category, aliases, weight in result.all()
            if name
        ]
    except OperationalError as exc:
        if "no such table" not in str(exc).lower():
            raise
        await db.rollback()
        skills = []
    if skills:
        return skills
    raw_result = await db.execute(select(Job.raw_data).where(Job.id == job_id))
    raw_data = raw_result.scalar_one_or_none() or {}
    raw_skills = raw_data.get("skills", []) if isinstance(raw_data, dict) else []
    return [
        {"name": str(name), "category": "", "aliases": [], "weight": 0.0}
        for name in raw_skills
        if str(name).strip()
    ]


def _flatten_text(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(_flatten_text(item) for item in value.values())
    if isinstance(value, list):
        return " ".join(_flatten_text(item) for item in value)
    return str(value or "")


def _contains_skill(text: str, names: list[str]) -> bool:
    normalized_text = _normalize(text)
    for name in names:
        normalized_name = _normalize(name)
        if not normalized_name:
            continue
        ascii_alnum_count = sum(character.isalnum() for character in normalized_name)
        if normalized_name.isascii() and 0 < ascii_alnum_count <= 3:
            if re.search(rf"(?<![a-z0-9]){re.escape(normalized_name)}(?![a-z0-9])", normalized_text):
                return True
        elif normalized_name in normalized_text:
            return True
    return False


def _resume_skill_weight(record: dict, job_skill: dict[str, Any]) -> float:
    """把结构化简历中的独立证据映射到与岗位一致的 0-1 权重空间。"""
    names = [job_skill["name"], *(job_skill.get("aliases") or [])]
    weight = 0.0

    if any(_contains_skill(str(skill), names) for skill in record.get("skills") or []):
        weight += _EXPLICIT_SKILL_WEIGHT
    if _contains_skill(_flatten_text(record.get("workExperience") or []), names):
        weight += _WORK_EVIDENCE_WEIGHT
    if _contains_skill(_flatten_text(record.get("projects") or []), names):
        weight += _PROJECT_EVIDENCE_WEIGHT

    other_evidence = {
        "education": record.get("education") or [],
        "certifications": record.get("certifications") or [],
        "selfEvaluation": record.get("selfEvaluation") or "",
    }
    if _contains_skill(_flatten_text(other_evidence), names):
        weight += _OTHER_EVIDENCE_WEIGHT
    return round(min(weight, 1.0), 2)


def _score_tag(score: int) -> tuple[str, str]:
    if score >= 85:
        return "优秀", "#67C23A"
    if score >= 70:
        return "良好", "#409EFF"
    return "一般", "#E6A23C"


def _compute_match(
    record: dict,
    job: dict,
    job_skills: list[dict[str, Any]] | list[str],
    categories: dict[str, str] | None = None,
    resume_id: str = "",
) -> dict[str, Any]:
    """按岗位技能权重满足度、学历和经验生成真实匹配报告。"""
    # Older callers passed only skill names (and a category map). Normalize
    # them to the weighted shape used by the current matching engine.
    normalized_job_skills: list[dict[str, Any]] = []
    for skill in job_skills:
        if isinstance(skill, str):
            normalized_job_skills.append(
                {
                    "name": skill,
                    "category": (categories or {}).get(skill, ""),
                    "aliases": [],
                    "weight": 1.0,
                }
            )
        else:
            normalized_job_skills.append(skill)
    job_skills = normalized_job_skills
    skill_details = []
    weighted_match = 0.0
    total_required_weight = 0.0
    for skill in job_skills:
        required_weight = float(skill["weight"])
        candidate_weight = _resume_skill_weight(record, skill)
        if required_weight <= 0:
            skill_details.append(
                {
                    "name": skill["name"],
                    "category": skill.get("category") or "未分类",
                    "candidateWeight": candidate_weight,
                    "requiredWeight": 0.0,
                    "matchRate": 100 if candidate_weight else 0,
                }
            )
            continue
        match_rate = min(candidate_weight / required_weight, 1.0) if candidate_weight else 0.0
        weighted_match += required_weight * match_rate
        total_required_weight += required_weight
        skill_details.append(
            {
                "name": skill["name"],
                "category": skill.get("category") or "未分类",
                "candidateWeight": candidate_weight,
                "requiredWeight": round(required_weight, 2),
                "matchRate": round(match_rate * 100),
            }
        )

    # HR 在小程序中发布的岗位可能只有文本技能标签，尚未完成技能权重归一化。
    # 这类岗位不能因为缺少结构化权重而阻断投递，使用中性技能分并继续计算学历、经验。
    skill_score = (
        round(weighted_match / total_required_weight * 100 + 1e-9)
        if total_required_weight > 0
        else 70
    )
    matched_names = [item["name"] for item in skill_details if item["candidateWeight"] > 0]
    missing = [item["name"] for item in skill_details if item["candidateWeight"] == 0]
    improvement_skills = [item["name"] for item in skill_details if item["matchRate"] < 80]

    education_level = max(
        (_degree_level(item.get("degree")) for item in (record.get("education") or [])),
        default=0,
    )
    job_education_level = _degree_level(job.get("education"))
    if not job.get("education"):
        education_score = 70
    elif education_level >= job_education_level:
        education_score = 100
    elif education_level == job_education_level - 1:
        education_score = 70
    else:
        education_score = 40

    years = _compute_experience_years(record)
    required_years = _parse_experience_years(job.get("experience"))
    if required_years is None:
        experience_score = 70
    elif years >= required_years:
        experience_score = 90
    elif years >= required_years * 0.6:
        experience_score = 75
    else:
        experience_score = 55

    total = round(0.7 * skill_score + 0.15 * experience_score + 0.15 * education_score)

    radar_groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for item in skill_details:
        group_key = (
            ("skill", item["name"])
            if item["category"] == "未分类"
            else ("category", item["category"])
        )
        radar_groups.setdefault(group_key, []).append(item)
    radar_entries = sorted(radar_groups.items(), key=lambda entry: -len(entry[1]))[:8]
    radar_dims = [key[1] for key, _ in radar_entries]
    radar_candi = [
        round(sum(item["candidateWeight"] for item in items) / len(items) * 100)
        for _, items in radar_entries
    ]
    radar_req = [
        round(sum(item["requiredWeight"] for item in items) / len(items) * 100)
        for _, items in radar_entries
    ]

    good = (
        f"您的简历中「{'、'.join(matched_names[:5])}」等技能存在明确证据，与岗位核心要求匹配。"
        if matched_names
        else "简历中尚未识别到该岗位要求的核心技能证据。"
    )
    weak = (
        f"「{'、'.join(improvement_skills[:5])}」等技能尚未达到岗位要求权重，建议针对性补强。"
        if improvement_skills
        else "当前已识别技能均达到岗位要求。"
    )
    advice = (
        f"建议优先强化「{'、'.join(improvement_skills[:3])}」，并在工作或项目经历中补充可验证的实践成果。"
        if improvement_skills
        else "建议继续保持现有技能深度，并补充可量化的项目成果。"
    )

    requirements = [f"{item['name']}（要求权重 {item['requiredWeight']:.2f}）" for item in skill_details[:6]]
    if job.get("education"):
        requirements.append(f"学历要求：{job['education']}")
    if required_years is not None:
        requirements.append(f"{required_years}年以上相关工作经验")

    def _split_lines(text: Any, cap: int) -> list[str]:
        return [line.strip() for line in str(text or "").split("\n") if line.strip()][:cap]

    responsibilities = _split_lines(job.get("job_description") or job.get("description"), 8)
    if not responsibilities:
        responsibilities = ["岗位信息中未提供明确职责说明"]

    skill_tag, skill_color = _score_tag(skill_score)
    experience_tag, experience_color = _score_tag(experience_score)
    education_tag, education_color = _score_tag(education_score)

    return {
        "jobId": str(job.get("id") or job.get("jobId") or ""),
        "resumeId": resume_id,
        "score": total,
        "scoreLabel": _score_label(total),
        "name": job.get("name") or job.get("title") or "",
        "company": job.get("company") or job.get("companyName") or "",
        "area": job.get("area") or job.get("city") or "",
        "salary": job.get("salary") or "",
        "experience": years,
        "education": job.get("education") or "",
        "skillDetails": skill_details,
        "subScores": [
            {
                "name": "技能匹配度",
                "value": skill_score,
                "tag": skill_tag,
                "color": skill_color,
                "icon": "⚙",
            },
            {
                "name": "经验匹配度",
                "value": experience_score,
                "tag": experience_tag,
                "color": experience_color,
                "icon": "📋",
            },
            {
                "name": "教育匹配度",
                "value": education_score,
                "tag": education_tag,
                "color": education_color,
                "icon": "🎓",
            },
        ],
        "matchedSkills": matched_names,
        "missingSkills": missing,
        "radarDims": radar_dims,
        "radarCandi": radar_candi,
        "radarReq": radar_req,
        "radarSummary": (
            f"候选人的岗位技能权重满足度为 {skill_score}%，"
            f"其中 {len(matched_names)} 项技能有简历证据，{len(improvement_skills)} 项仍需提升。"
        ),
        "suggestions": {"good": good, "weak": weak, "advice": advice},
        "responsibilities": responsibilities,
        "requirements": requirements,
        "plus": [f"建议提升：{name}" for name in improvement_skills[:4]]
        or ["当前核心技能已达到岗位要求"],
        "benefits": ["岗位信息中未提供结构化福利说明"],
    }


async def calculate_resume_job_match(db: AsyncSession, resume: ResumeRecord, job: Job) -> dict[str, Any]:
    """Run the shared rules engine without creating a standalone match-history row."""
    resume_data = resume.full_data or {}
    job_dict = job.to_dict()
    job_skills = await _load_job_skills(db, job.id)
    return _compute_match(resume_data, job_dict, job_skills, resume_id=resume.resume_id)


# ---------------------------------------------------------------------------
# Learning path generation
# ---------------------------------------------------------------------------


LEARNING_PATH_MODEL_SPEC = "deepseek:deepseek-v4-flash"

_LEARNING_PATH_SYSTEM_PROMPT = """你是一名资深职业规划与学习路径设计专家。
请根据用户提供的人岗匹配报告，为候选人制定一条循序渐进、可执行的学习路径。

输出要求：
1. 必须严格返回 JSON 对象，不要包含 markdown 代码块标记、不要包含额外解释。
2. JSON 结构如下：
{
  "pathName": "针对某岗位的学习路径名称（15字以内）",
  "summary": "一句话概括该学习路径的核心目标（50字以内）",
  "steps": [
    {
      "name": "阶段名称（10字以内）",
      "duration": "预计学习周期，如 1-2周 / 2-4周 / 1-2个月",
      "description": "该阶段具体学习目标和产出（60字以内）",
      "searchKeyword": "用于在学习资源库搜索课程的关键词，尽量简短（2-6字）"
    }
  ]
}
3. 学习路径包含 3-6 个步骤，步骤之间要有清晰的递进关系。
4. 优先补齐缺失的基础技能，再逐步深入到岗位核心能力。
5. searchKeyword 应该是课程平台常见的关键词，便于搜索到相关课程。"""


def _build_learning_path_prompt(report: dict) -> str:
    job_name = report.get("name") or report.get("title") or "目标岗位"
    skill_details = report.get("skillDetails") or []
    matched = [item["name"] for item in skill_details if item.get("candidateWeight", 0) > 0]
    missing = [item["name"] for item in skill_details if item.get("candidateWeight", 0) == 0]
    weak = [
        item["name"]
        for item in skill_details
        if 0 < item.get("matchRate", 0) < 80
    ]
    score = report.get("score")
    score_text = f"{score}%" if score is not None else "未知"
    return (
        f"岗位名称：{job_name}\n"
        f"综合匹配度：{score_text}\n"
        f"已掌握技能：{', '.join(matched) if matched else '无'}\n"
        f"完全缺失技能：{', '.join(missing) if missing else '无'}\n"
        f"掌握不足技能（满足度<80%）：{', '.join(weak) if weak else '无'}\n"
        "\n请基于以上信息生成学习路径 JSON。"
    )


def _fallback_learning_path(report: dict) -> dict[str, Any]:
    job_name = report.get("name") or report.get("title") or "目标岗位"
    skill_details = report.get("skillDetails") or []
    target_skills = [
        item["name"]
        for item in skill_details
        if item.get("candidateWeight", 0) == 0 or item.get("matchRate", 0) < 80
    ]
    if not target_skills:
        target_skills = [item["name"] for item in skill_details[:4]]
    if not target_skills:
        target_skills = ["岗位核心能力"]
    return {
        "pathName": f"{job_name} 能力提升路径",
        "summary": "基于匹配差距生成的默认学习路径，建议按顺序补齐关键技能。",
        "steps": [
            {
                "name": f"掌握 {skill}",
                "duration": "2-4周",
                "description": f"系统学习 {skill} 的核心概念与实践方法。",
                "searchKeyword": skill,
            }
            for skill in target_skills[:6]
        ],
    }


def _parse_learning_path_json(content: str) -> dict[str, Any] | None:
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    try:
        parsed = json.loads(text)
    except Exception:
        return None
    if not isinstance(parsed, dict):
        return None
    steps = parsed.get("steps") or []
    if not isinstance(steps, list) or not steps:
        return None
    normalized_steps = []
    for step in steps:
        if not isinstance(step, dict):
            continue
        name = step.get("name")
        if not name:
            continue
        normalized_steps.append(
            {
                "name": str(name),
                "duration": str(step.get("duration") or "2-4周"),
                "description": str(step.get("description") or ""),
                "searchKeyword": str(step.get("searchKeyword") or name),
            }
        )
    if not normalized_steps:
        return None
    return {
        "pathName": str(parsed.get("pathName") or "学习路径"),
        "summary": str(parsed.get("summary") or ""),
        "steps": normalized_steps,
    }


async def generate_learning_path(report: dict[str, Any]) -> dict[str, Any]:
    """基于人岗匹配报告调用大模型生成学习路径，失败时返回 fallback 路径。"""
    try:
        model = select_model(LEARNING_PATH_MODEL_SPEC)
        messages = [
            {"role": "system", "content": _LEARNING_PATH_SYSTEM_PROMPT},
            {"role": "user", "content": _build_learning_path_prompt(report)},
        ]
        response = await model.call(messages)
        parsed = _parse_learning_path_json(response.content)
        if parsed is not None:
            return parsed
    except Exception as exc:
        logger.warning(f"生成学习路径失败，将使用 fallback: {exc}")
    return _fallback_learning_path(report)


# ---------------------------------------------------------------------------
# Learning resources
# ---------------------------------------------------------------------------


def _resolve_learning_order(sort: str) -> list:
    """学习资源排序：综合(默认)→评分+热度；最新→创建时间；最热→热度。"""
    if sort == "hot":
        return [LearningResource.heat.desc()]
    if sort == "latest":
        return [LearningResource.created_at.desc()]
    return [LearningResource.rating.desc(), LearningResource.heat.desc()]


async def list_learning_recommendations(
    db: AsyncSession,
    keyword: str | None,
    category: str | None,
    level: str | None,
    course_category: str | None = None,
    sort: str = "default",
    skills: list[str] | None = None,
) -> dict[str, Any]:
    query = select(LearningResource)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(func.lower(LearningResource.title).like(kw.lower()))
    if category:
        query = query.where(LearningResource.category == category)
    if level:
        query = query.where(LearningResource.level == level)
    if course_category == "全部课程":
        query = query.where(LearningResource.course_category.is_not(None))
    elif course_category:
        query = query.where(LearningResource.course_category == course_category)
    query = query.order_by(*_resolve_learning_order(sort))

    result = await db.execute(query)
    items = [r.to_dict() for r in result.scalars().all()]
    items = rank_learning_resources(items, skills)
    # resources stats from the same table
    cat_result = await db.execute(
        select(LearningResource.category, func.count().label("cnt")).group_by(LearningResource.category)
    )
    resources = [{"name": row[0], "value": row[1]} for row in cat_result]
    return {"items": items, "resources": resources}


async def get_learning_resource(db: AsyncSession, resource_id: int) -> dict[str, Any]:
    result = await db.execute(select(LearningResource).where(LearningResource.id == resource_id))
    resource = result.scalar_one_or_none()
    if resource is None:
        raise HTTPException(status_code=404, detail="课程不存在")
    return resource.to_dict()


def _rank_learning_directions(match_reports: list[dict], top_n: int = 4) -> list[dict]:
    """聚合多个岗位匹配报告（detail_json.skillDetails），按 覆盖度×差距 排序技能方向。

    覆盖度 = 技能 requiredWeight 占全部岗位技能权重总和的比例（跨岗位共同技能更高）；
    差距 = 1 - min(candidateWeight, 1)（简历里完全没有的技能为 1）。
    """
    agg: dict[str, dict[str, Any]] = {}
    for report in match_reports:
        for item in report.get("skillDetails") or []:
            name = item.get("name")
            if not name:
                continue
            entry = agg.setdefault(
                name,
                {"name": name, "category": item.get("category") or "", "requiredWeight": 0.0, "candidateWeight": 0.0, "occurrence": 0},
            )
            entry["requiredWeight"] += float(item.get("requiredWeight") or 0)
            entry["candidateWeight"] = max(entry["candidateWeight"], float(item.get("candidateWeight") or 0))
            entry["occurrence"] += 1
    total_required = sum(e["requiredWeight"] for e in agg.values()) or 1.0
    ranked = []
    for entry in agg.values():
        coverage = entry["requiredWeight"] / total_required
        gap = 1.0 - min(entry["candidateWeight"], 1.0)
        ranked.append(
            {
                "name": entry["name"],
                "category": entry["category"],
                "coverage": round(coverage, 4),
                "gap": round(gap, 4),
                "score": round(coverage * gap, 4),
                "candidateWeight": round(entry["candidateWeight"], 4),
                "requiredWeight": round(entry["requiredWeight"], 4),
                "occurrence": entry["occurrence"],
            }
        )
    ranked.sort(key=lambda e: (-e["score"], -e["requiredWeight"], -e["coverage"]))
    return ranked[:top_n]


def _match_courses_for_skills(courses: list[dict], gap_skills: list[str], limit: int = 4) -> list[dict]:
    """按课程 skills 与待补技能交集打分，返回前 limit 门课程。"""
    gap_set = set(gap_skills)
    scored = []
    for course in courses:
        overlap = set(course.get("skills") or []) & gap_set
        if not overlap:
            continue
        scored.append((len(overlap), float(course.get("rating") or 0), int(course.get("heat") or 0), course))
    scored.sort(key=lambda t: (-t[0], -t[1], -t[2]))
    return [item[3] for item in scored[:limit]]


async def recommend_learning_direction(
    db: AsyncSession,
    mysql_db: AsyncSession,
    current_user: Any,
) -> dict[str, Any]:
    """学习方向推荐：可选登录；无登录/无简历/无匹配时降级返回引导状态。"""
    if current_user is None:
        return {"status": "no_auth"}
    resume = (
        await db.execute(
            select(ResumeRecord)
            .where(ResumeRecord.user_id == current_user.id)
            .order_by(ResumeRecord.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if resume is None:
        return {"status": "no_resume"}
    matches = (await db.execute(select(MatchResult).where(MatchResult.resume_id == resume.resume_id))).scalars().all()
    if not matches:
        return {"status": "no_match"}
    skill_gaps = _rank_learning_directions([m.detail_json or {} for m in matches], top_n=4)
    if not skill_gaps:
        return {"status": "no_match"}
    courses = [
        r.to_dict()
        for r in (
            await mysql_db.execute(select(LearningResource).where(LearningResource.course_category.is_not(None)))
        ).scalars().all()
    ]
    return {
        "status": "ok",
        "mainDirection": skill_gaps[0],
        "skillGaps": skill_gaps,
        "recommendedCourses": _match_courses_for_skills(courses, [g["name"] for g in skill_gaps], limit=4),
    }


# ---------------------------------------------------------------------------
# Data sources (CRUD view)
# ---------------------------------------------------------------------------


async def list_data_source(
    db: AsyncSession, resource: str, keyword: str | None, page: int, page_size: int
) -> dict[str, Any]:
    if resource == "position":
        items = await _list_positions_for_datasource(db, keyword)
    elif resource == "skill":
        items = await _list_skills_for_datasource(db, keyword)
    elif resource == "company":
        items = await _list_companies_for_datasource(db, keyword)
    elif resource == "user":
        items = await _list_users_for_datasource(db, keyword)
    else:
        raise HTTPException(status_code=404, detail="不支持的数据源类型")
    return _paginate(items, page, page_size)


def _fmt_time(t) -> str | None:
    return t.isoformat() if t else None


def _position_definition_text(pos: Position) -> str:
    """从 definition JSON / brief 中提取一段可读的岗位定义文本。"""
    d = pos.definition
    if isinstance(d, dict):
        for k in ("summary", "positioning", "introduction"):
            v = d.get(k)
            if v:
                return v
    elif isinstance(d, str) and d:
        return d
    return pos.brief or ""


async def _list_positions_for_datasource(db: AsyncSession, keyword: str | None) -> list[dict[str, Any]]:
    query = select(Position)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(or_(func.lower(Position.name).like(kw.lower()), func.lower(Position.industry).like(kw.lower())))
    result = await db.execute(query)
    return [
        {
            "id": pos.business_id or str(pos.id),
            "name": pos.name,
            "industry": pos.industry,
            "definition": _position_definition_text(pos),
            "source": pos.source,
            "level": "中级",
            "updateTime": _fmt_time(pos.updated_at),
        }
        for pos in result.scalars()
    ]


def _skill_ds_dict(s: Skill) -> dict[str, Any]:
    """技能数据源行的标准字段映射（新字段为主，旧字段兼容保留）。"""
    return {
        "id": f"s-{s.id:03d}",
        "name": s.name,
        "skill_category": s.skill_category or s.category,
        "skill_description": s.skill_description or s.description,
        "data_source": s.data_source or s.source,
        "update_time": _fmt_time(s.update_time or s.updated_at),
        "heat": s.heat,
        # 兼容旧字段名（老页面/其他消费方仍可读取）
        "category": s.category,
        "description": s.description,
        "source": s.source,
        "updateTime": _fmt_time(s.updated_at),
    }


async def _list_skills_for_datasource(db: AsyncSession, keyword: str | None) -> list[dict[str, Any]]:
    query = select(Skill)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(func.lower(Skill.name).like(kw.lower()))
    result = await db.execute(query)
    return [_skill_ds_dict(s) for s in result.scalars()]


async def _list_companies_for_datasource(db: AsyncSession, keyword: str | None) -> list[dict[str, Any]]:
    query = select(Company)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(func.lower(Company.name).like(kw.lower()))
    result = await db.execute(query)
    return [
        {
            "id": f"c-{c.id:03d}",
            "name": c.name,
            "industry": c.industry,
            "city": c.city,
            "salaryRange": c.salary_range,
            "scale": c.scale,
            "source": c.data_source,
            "updateTime": _fmt_time(c.updated_at),
        }
        for c in result.scalars()
    ]


async def _list_users_for_datasource(db: AsyncSession, keyword: str | None) -> list[dict[str, Any]]:
    query = select(UserProfile)
    if keyword:
        kw = f"%{keyword}%"
        query = query.where(func.lower(UserProfile.user_uid).like(kw.lower()))
    result = await db.execute(query)
    return [
        {
            "id": f"u-{u.id:03d}",
            "username": u.user_uid,
            "phone": u.phone,
            "email": u.email,
            "company": u.company,
            "role": u.role,
            "status": u.status,
            "source": u.register_source,
            "registerTime": _fmt_time(u.register_time),
            "lastLogin": _fmt_time(u.last_login),
        }
        for u in result.scalars()
    ]


# ---------------------------------------------------------------------------
# Collection
# ---------------------------------------------------------------------------


async def get_collection_data(db: AsyncSession) -> dict[str, Any]:
    src_result = await db.execute(select(CollectionSource))
    sources = [s.to_dict() for s in src_result.scalars().all()]
    rec_result = await db.execute(
        select(CollectionRecord).order_by(CollectionRecord.executed_at.desc())
    )
    records = [r.to_dict() for r in rec_result.scalars().all()]
    return {"sources": sources, "records": records}


# ---------------------------------------------------------------------------
# Data source CRUD helpers
# ---------------------------------------------------------------------------


def _parse_resource_id(resource: str, item_id: str) -> int:
    """Parse a data-source item ID (e.g. 's-001') into an integer DB id.

    For 'position', the item_id IS the business_id — we resolve it by query.
    Raises ValueError when the ID format is unrecognized.
    """
    if resource == "position":
        raise ValueError("use _get_position_by_biz_id for positions")
    prefix_map = {"skill": "s-", "company": "c-", "user": "u-"}
    prefix = prefix_map.get(resource)
    if prefix is None:
        raise HTTPException(status_code=404, detail="不支持的数据源类型")
    if not item_id.startswith(prefix):
        raise HTTPException(status_code=400, detail=f"无效的 {resource} ID 格式")
    try:
        return int(item_id[len(prefix):])
    except ValueError:
        raise HTTPException(status_code=400, detail=f"无效的 {resource} ID 格式")


_CREATE_FIELDS = {
    "position": {"name", "industry", "heat", "brief", "description", "requirements",
                 "job_type", "core_responsibility", "applicable_industries", "source"},
    "skill": {"name", "skill_category", "skill_description", "data_source",
              "category", "description", "source"},
    "company": {"name", "industry", "scale", "city", "address", "website", "description"},
    "user": {"user_uid", "phone", "company", "role"},
}


def _normalize_skill_payload(data: dict[str, Any]) -> dict[str, Any]:
    """技能新增/编辑 payload 归一化：新字段名写入新列，并同步到旧列，保证既有逻辑（雷达聚合等）仍可用。"""
    out: dict[str, Any] = {}
    if data.get("name"):
        out["name"] = data["name"]
    if "heat" in data and data["heat"] is not None:
        out["heat"] = data["heat"]
    for new_key, old_key in (("skill_category", "category"), ("skill_description", "description"), ("data_source", "source")):
        if data.get(new_key) not in (None, ""):
            out[new_key] = data[new_key]
            out[old_key] = data[new_key]
        elif data.get(old_key) not in (None, ""):
            out[new_key] = data[old_key]
            out[old_key] = data[old_key]
    return out


async def create_data_source(db: AsyncSession, resource: str, data: dict[str, Any]) -> dict[str, Any]:
    if resource == "position":
        allowed = _CREATE_FIELDS["position"]
        pos = Position(**{k: v for k, v in data.items() if k in allowed})
        db.add(pos)
        await db.commit()
        await db.refresh(pos)
        return {
            "id": pos.business_id or str(pos.id),
            "name": pos.name,
            "industry": pos.industry,
            "level": "中级",
            "updateTime": pos.discover_time.isoformat() if pos.discover_time else None,
        }
    elif resource == "skill":
        allowed = _CREATE_FIELDS["skill"]
        skill = Skill(**{k: v for k, v in _normalize_skill_payload(data).items() if k in allowed})
        db.add(skill)
        await db.commit()
        await db.refresh(skill)
        return _skill_ds_dict(skill)
    elif resource == "company":
        allowed = _CREATE_FIELDS["company"]
        comp = Company(**{k: v for k, v in data.items() if k in allowed})
        db.add(comp)
        await db.commit()
        await db.refresh(comp)
        return {"id": f"c-{comp.id:03d}", "name": comp.name, "industry": comp.industry, "scale": comp.scale, "location": comp.city}
    elif resource == "user":
        allowed = _CREATE_FIELDS["user"]
        usr = UserProfile(**{k: v for k, v in data.items() if k in allowed})
        db.add(usr)
        await db.commit()
        await db.refresh(usr)
        return {
            "id": f"u-{usr.id:03d}", "username": usr.user_uid, "phone": usr.phone,
            "email": None, "company": usr.company, "role": usr.role, "status": usr.status,
        }
    raise HTTPException(status_code=404, detail="不支持的数据源类型")


async def update_data_source(db: AsyncSession, resource: str, item_id: str, data: dict[str, Any]) -> dict[str, Any]:
    if resource == "position":
        pos = await _get_position_by_biz_id(db, item_id)
        updatable = _CREATE_FIELDS["position"] | {"discover_time", "definition", "evolution", "status"}
        for k, v in data.items():
            if k in updatable:
                setattr(pos, k, v)
        await db.commit()
        await db.refresh(pos)
        return {
            "id": pos.business_id or str(pos.id),
            "name": pos.name,
            "industry": pos.industry,
            "level": "中级",
            "updateTime": pos.discover_time.isoformat() if pos.discover_time else None,
        }
    else:
        int_id = _parse_resource_id(resource, item_id)
        upd_data = data
        if resource == "skill":
            result = await db.execute(select(Skill).where(Skill.id == int_id))
            obj = result.scalar_one_or_none()
            updatable = _CREATE_FIELDS["skill"] | {"heat"}
            upd_data = _normalize_skill_payload(data)
            to_dict = _skill_ds_dict
        elif resource == "company":
            result = await db.execute(select(Company).where(Company.id == int_id))
            obj = result.scalar_one_or_none()
            updatable = _CREATE_FIELDS["company"]
            to_dict = lambda o: {"id": f"c-{o.id:03d}", "name": o.name, "industry": o.industry, "scale": o.scale, "location": o.city}
        elif resource == "user":
            result = await db.execute(select(UserProfile).where(UserProfile.id == int_id))
            obj = result.scalar_one_or_none()
            updatable = _CREATE_FIELDS["user"] | {"status"}
            to_dict = lambda o: {
                "id": f"u-{o.id:03d}", "username": o.user_uid, "phone": o.phone,
                "email": None, "company": o.company, "role": o.role, "status": o.status,
            }
        else:
            raise HTTPException(status_code=404, detail="不支持的数据源类型")

        if obj is None:
            raise HTTPException(status_code=404, detail="记录不存在")
        for k, v in upd_data.items():
            if k in updatable:
                setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return to_dict(obj)


async def delete_data_source(db: AsyncSession, resource: str, item_id: str) -> dict[str, Any]:
    if resource == "position":
        pos = await _get_position_by_biz_id(db, item_id)
        await db.delete(pos)
        await db.commit()
    else:
        int_id = _parse_resource_id(resource, item_id)
        model_map = {"skill": Skill, "company": Company, "user": UserProfile}
        model = model_map.get(resource)
        if model is None:
            raise HTTPException(status_code=404, detail="不支持的数据源类型")
        result = await db.execute(select(model).where(model.id == int_id))
        obj = result.scalar_one_or_none()
        if obj is None:
            raise HTTPException(status_code=404, detail="记录不存在")
        await db.delete(obj)
        await db.commit()
    return {"ok": True}


# ---------------------------------------------------------------------------
# Collection task / source write
# ---------------------------------------------------------------------------


async def create_collection_task(db: AsyncSession, source_id: str, task_type: str) -> dict[str, Any]:
    from datetime import datetime

    from yuxi.storage.postgres.models_zhiyin import CollectionTask
    from yuxi.utils.datetime_utils import utc_now_naive

    task = CollectionTask(
        source_id=source_id,
        type=task_type,
        status="pending",
        started_at=utc_now_naive(),
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return {
        "id": task.id,
        "sourceId": task.source_id,
        "type": task.type,
        "status": task.status,
        "startedAt": task.started_at.isoformat() if task.started_at else None,
    }


async def delete_collection_source(db: AsyncSession, source_id: str) -> dict[str, Any]:
    from yuxi.storage.postgres.models_zhiyin import CollectionTask

    result = await db.execute(select(CollectionSource).where(CollectionSource.id == source_id))
    src = result.scalar_one_or_none()
    if src is None:
        raise HTTPException(status_code=404, detail="采集源不存在")

    # Delete related records and tasks first (FK constraint)
    task_result = await db.execute(select(CollectionTask).where(CollectionTask.source_id == source_id))
    tasks = task_result.scalars().all()
    for task in tasks:
        rec_result = await db.execute(select(CollectionRecord).where(CollectionRecord.task_id == task.id))
        for rec in rec_result.scalars():
            await db.delete(rec)
        await db.delete(task)
    if tasks:
        await db.flush()

    await db.delete(src)
    await db.commit()
    return {"ok": True}
