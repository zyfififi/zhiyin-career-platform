"""Backfill definition.responsibilitiesList and applicable_industries for positions
whose definition JSON is the empty template ({"codes":[],"positionType":"emerging",...}).

Strategy:
  - For each position, take name / brief / core_skills / industry / source as context
  - Use a keyword-based template to synthesize 3-5 responsibility bullets + 2-3 industry applications
  - Write back into:
      * definition.responsibilitiesList  (jsonb array of strings)
      * definition.industryScenarios     (jsonb array of {name, case, value})
      * applicable_industries            (jsonb array of strings, top-level column)

Idempotent: only fills empty fields; if a position already has responsibilitiesList, skip.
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


# ---------- 关键词 → 模板 ----------
# 模板规则：每个岗位名 / brief / coreSkills 与各组关键词匹配，取所有命中组合并 + 去重

_RESP_TEMPLATES: list[tuple[list[str], list[str]]] = [
    (["agent", "智能体", "agent工程师"],
     ["设计并实现多步骤任务编排与工具调用链路",
      "对接业务系统与外部 API，构建可观测、可回放的智能体执行流程",
      "建立效果评估体系：自动化指标 + 人工评测，持续迭代提示词与工具策略"]),
    (["rag", "检索增强", "知识库"],
     ["设计文档切片、向量化与检索召回策略",
      "搭建端到端问答流水线，结合业务知识持续优化召回准确率",
      "建立评测集与回归测试，跟踪幻觉率与拒答率"]),
    (["提示词", "prompt", "prompt工程师"],
     ["设计与迭代面向业务场景的提示词模板与示例库",
      "建立提示词版本管理与 A/B 评估机制",
      "协同业务方梳理高频场景，沉淀可复用的提示工程最佳实践"]),
    (["大模型应用", "llm应用", "大模型"],
     ["评估并接入主流大模型能力，构建业务化封装",
      "设计成本-质量权衡策略（缓存、路由、降级）",
      "建立可观测体系：调用链路、token 成本、效果指标"]),
    (["多模态", "视觉", "图像", "视频生成", "diffusion"],
     ["设计图文/视频生成链路与质量评估指标",
      "持续迭代模型选型与微调策略",
      "构建内容审核与合规过滤机制"]),
    (["语音", "asr", "tts"],
     ["设计与实现语音识别 / 合成模块的端到端流水线",
      "优化低资源场景下的识别准确率与延迟",
      "构建语音数据采集、标注与评测闭环"]),
    (["产品经理", "产品"],
     ["负责 AI 能力的产品化包装与版本规划",
      "深入业务场景拆解需求，撰写 PRD 与验收标准",
      "跟踪使用数据与用户反馈，驱动产品持续迭代"]),
    (["aigc", "内容运营", "内容生成"],
     ["策划并生产图文/短视频内容，建立内容矩阵",
      "利用 AIGC 工具提升内容生产效率与数据指标",
      "跟踪平台流量与转化数据，迭代内容方向"]),
    (["算法", "推荐", "排序", "搜索"],
     ["设计与优化召回 / 排序 / 重排模型",
      "构建离线 / 在线一致的评测体系",
      "结合业务反馈持续迭代模型与策略"]),
    (["数据", "数仓", "etl", "data"],
     ["设计与维护数据采集、清洗、建模流水线",
      "搭建指标体系与可视化看板",
      "保障数据质量与口径一致性"]),
    (["运维", "devops", "sre", "k8s", "kubernetes"],
     ["保障线上服务稳定性，建立监控、告警与应急响应机制",
      "推进 CI/CD 与自动化运维流程",
      "持续优化资源利用率与成本"]),
    (["测试", "qa", "自动化测试"],
     ["设计与维护自动化测试框架与用例库",
      "推动质量门禁与持续集成落地",
      "组织专项质量改进与缺陷复盘"]),
    (["前端", "react", "vue"],
     ["负责 AI 原生前端的架构设计与核心组件研发",
      "持续优化渲染性能与用户体验",
      "建立组件库与设计规范"]),
    (["后端", "java", "spring", "fastapi", "go"],
     ["设计与实现高并发 AI 服务端架构",
      "保障接口稳定性、扩展性与可观测性",
      "持续优化吞吐与资源利用率"]),
    (["安全", "合规", "风控"],
     ["设计与实现内容安全、模型对齐与合规过滤方案",
      "建立风险评估与应急响应机制",
      "跟踪监管动态，迭代安全策略"]),
    (["数据标注", "标注"],
     ["设计标注规范与质检流程",
      "管理标注团队 / 外包产能与质量",
      "构建数据闭环，支撑模型迭代"]),
    (["合成数据", "数据合成"],
     ["设计与实现合成数据生成流水线",
      "评估合成数据对模型训练的实际增益",
      "建立数据多样性与合规性保障"]),
    (["训练", "微调", "rlhf", "lora", "蒸馏"],
     ["设计与执行模型微调 / 蒸馏 / RLHF 任务",
      "构建训练数据闭环与评测集",
      "跟踪模型版本与效果指标"]),
]

_INDUSTRY_TEMPLATES: list[tuple[list[str], list[dict[str, str]]]] = [
    (["agent", "智能体"],
     [{"name": "金融", "case": "智能投研助理", "value": "降低重复性人工工作"},
      {"name": "客服", "case": "智能客服 Agent", "value": "提升服务响应效率"}]),
    (["rag", "检索增强", "知识库"],
     [{"name": "企业服务", "case": "内部知识问答", "value": "沉淀组织知识资产"},
      {"name": "法律", "case": "法规检索助手", "value": "提高检索准确率"}]),
    (["产品", "产品经理"],
     [{"name": "互联网", "case": "AI 功能落地", "value": "缩短产品上线周期"},
      {"name": "金融", "case": "AI 投顾产品", "value": "提升业务转化"}]),
    (["aigc", "内容生成", "内容运营"],
     [{"name": "电商", "case": "商品文案生成", "value": "提高内容生产效率"},
      {"name": "教育", "case": "教学素材生成", "value": "丰富内容形式"}]),
    (["算法", "推荐", "排序", "搜索"],
     [{"name": "互联网", "case": "个性化推荐", "value": "提升用户停留时长"},
      {"name": "电商", "case": "商品搜索排序", "value": "提高转化率"}]),
    (["数据", "数仓"],
     [{"name": "金融", "case": "风控数据建模", "value": "降低信用风险"},
      {"name": "零售", "case": "经营分析看板", "value": "辅助经营决策"}]),
    (["运维", "devops", "sre"],
     [{"name": "互联网", "case": "在线业务稳定性保障", "value": "降低故障恢复时间"},
      {"name": "金融", "case": "交易链路稳定性", "value": "保障核心业务可用性"}]),
    (["前端"],
     [{"name": "互联网", "case": "AI 原生界面", "value": "提升交互体验"},
      {"name": "企业服务", "case": "B 端工作台", "value": "提升业务办理效率"}]),
    (["后端"],
     [{"name": "互联网", "case": "高并发 AI 服务", "value": "支撑业务规模化"},
      {"name": "金融", "case": "实时风控服务", "value": "保障业务合规"}]),
    (["安全", "合规", "风控"],
     [{"name": "金融", "case": "反欺诈风控", "value": "降低业务损失"},
      {"name": "互联网", "case": "内容安全审核", "value": "降低合规风险"}]),
    (["标注", "合成"],
     [{"name": "自动驾驶", "case": "感知数据标注", "value": "提升模型感知精度"},
      {"name": "医疗", "case": "医学影像标注", "value": "支撑辅助诊断模型"}]),
    (["语音", "asr", "tts"],
     [{"name": "客服", "case": "语音客服质检", "value": "提升质检覆盖率"},
      {"name": "教育", "case": "口语评测", "value": "提供个性化反馈"}]),
    (["多模态", "图像", "视频生成"],
     [{"name": "电商", "case": "商品图生成", "value": "降低拍摄成本"},
      {"name": "广告", "case": "营销视频生成", "value": "提高内容产能"}]),
    (["训练", "微调", "rlhf"],
     [{"name": "互联网", "case": "专属领域模型定制", "value": "提升业务效果"},
      {"name": "金融", "case": "金融垂直模型", "value": "降低合规风险"}]),
    (["提示词"],
     [{"name": "互联网", "case": "AI 功能提示词工程", "value": "提升 AI 功能效果"},
      {"name": "企业服务", "case": "AI 工作流提示词", "value": "沉淀最佳实践"}]),
    (["测试", "qa"],
     [{"name": "互联网", "case": "AI 产品自动化测试", "value": "提升交付质量"},
      {"name": "金融", "case": "交易系统测试", "value": "保障核心链路稳定"}]),
]


def _match_templates(name: str, brief: str | None, core_skills: list[str],
                     templates: list[tuple[list[str], list]],
                     primary_only: bool = False) -> list:
    """按"信号强度"取最匹配的一组。primary_only=True 时只取首个命中组，避免堆积。"""
    blob = " ".join([name, brief or "", *core_skills]).lower()
    out: list = []
    for keys, items in templates:
        if any(k in blob for k in keys):
            out.extend(items)
            if primary_only:
                return out
    return out


def _is_template_empty(definition) -> bool:
    """判断是否是空模板（codes=[] & responsibilitiesList 缺失/空）"""
    if not definition or not isinstance(definition, dict):
        return True
    if not definition.get("responsibilitiesList"):
        return True
    return False


async def backfill(session: AsyncSession):
    pos_result = await session.execute(select(Position))
    positions = pos_result.scalars().all()
    print(f"Inspecting {len(positions)} positions...")

    # 预加载每个岗位的 core skills
    skill_sql = text("""
        SELECT ps.position_id, sk.name
        FROM zhiyin_position_skills ps
        JOIN zhiyin_skills sk ON sk.id = ps.skill_id
        WHERE ps.skill_role = 'core'
        ORDER BY ps.position_id, ps.sort_order
    """)
    pos_to_core_skills: dict[int, list[str]] = {}
    for pid, name in (await session.execute(skill_sql)).all():
        pos_to_core_skills.setdefault(pid, []).append(name)

    updated = 0
    skipped = 0
    for pos in positions:
        definition = pos.definition if isinstance(pos.definition, dict) else {}
        if not _is_template_empty(definition):
            skipped += 1
            continue

        core_skills = pos_to_core_skills.get(pos.id, [])
        # 合成职责 / 行业场景：取首个命中组，避免多组累积导致列表过长
        responsibilities = _match_templates(pos.name, pos.brief, core_skills, _RESP_TEMPLATES, primary_only=True)
        scenarios = _match_templates(pos.name, pos.brief, core_skills, _INDUSTRY_TEMPLATES, primary_only=True)

        # 兜底：模板全无命中时给通用 3 条职责 + 1 个行业
        if not responsibilities:
            responsibilities = [
                f"围绕 {pos.name} 的核心业务场景持续推进落地",
                f"建立评估体系并跟踪关键指标",
                f"沉淀方法论与最佳实践，推动跨团队复用",
            ]
        if not scenarios:
            scenarios = [
                {"name": "互联网", "case": f"{pos.name} 应用落地", "value": "提升业务效率"}
            ]

        # 合并到 definition（保留其它字段）
        new_definition = dict(definition)
        new_definition["responsibilitiesList"] = responsibilities
        new_definition["industryScenarios"] = scenarios
        # 顺手把 positionType / domain 兜底
        new_definition.setdefault("positionType", "emerging")
        new_definition.setdefault("domain", "人工智能")
        new_definition.setdefault("positioning", pos.brief or f"面向业务的 {pos.name} 实践岗")
        new_definition.setdefault("introduction", pos.brief or f"围绕 {pos.name} 的核心场景开展落地工作")

        # applicable_industries 取 industryScenarios 的 name 列表去重
        industries = list({s["name"] for s in scenarios if s.get("name")})

        await session.execute(
            text("""
                UPDATE zhiyin_positions
                SET definition = CAST(:definition AS JSON),
                    applicable_industries = CAST(:industries AS JSON)
                WHERE id = :pid
            """),
            {
                "definition": json.dumps(new_definition, ensure_ascii=False),
                "industries": json.dumps(industries, ensure_ascii=False),
                "pid": pos.id,
            },
        )
        updated += 1

    await session.commit()
    print(f"Updated {updated} positions, skipped {skipped} (already filled)")


async def verify(session: AsyncSession):
    """Print coverage."""
    sql = text("""
        SELECT
          COUNT(*) AS total,
          COUNT(*) FILTER (WHERE definition->>'responsibilitiesList' IS NOT NULL
                            AND json_array_length(definition->'responsibilitiesList') > 0) AS with_resp,
          COUNT(*) FILTER (WHERE json_array_length(COALESCE(applicable_industries, '[]'::json)) > 0) AS with_industries
        FROM zhiyin_positions
    """)
    total, with_resp, with_ind = (await session.execute(sql)).one()
    print(f"\n=== Coverage ===")
    print(f"  Total positions:                {total}")
    print(f"  With responsibilitiesList:      {with_resp}")
    print(f"  With applicable_industries:     {with_ind}")


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)
    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        await backfill(session)
        await verify(session)
    await engine.dispose()
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())