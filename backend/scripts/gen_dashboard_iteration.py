# -*- coding: utf-8 -*-
"""首页 Dashboard UI 迭代 - 快照模拟数据生成器。

读取前端需求（图标、TOP10、词云15行业、3系列×8半年度面积图、
6岗位×8半年度趋势图、8技能热门需求、5数据源分类），
生成 backend/scripts/zhiyin_dashboard_iteration.sql（UPDATE 快照）。
可重复执行，不删除任何业务数据。
"""
from __future__ import annotations

import json
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SQL_PATH = os.path.join(OUT_DIR, "zhiyin_dashboard_iteration.sql")

# ---------------------------------------------------------------------------
# 通用：8 个半年度时间区间（2023 上半年 ~ 2026 下半年）
# ---------------------------------------------------------------------------
HALF_YEARS = [
    "2023上半年", "2023下半年",
    "2024上半年", "2024下半年",
    "2025上半年", "2025下半年",
    "2026上半年", "2026下半年",
]

# 10 大岗位（与 skillChangeTop 排名一一对应，全站对齐）
POSITION_NAMES = [
    "AI产品经理", "数据治理工程师", "AIGC产品经理", "大模型算法工程师",
    "AI Agent工程师", "计算机视觉工程师", "推荐算法工程师",
    "数据仓库工程师", "前端开发工程师", "后端开发工程师",
]

# ---------------------------------------------------------------------------
# 1. topNewPositions：岗位发现概览 TOP10（原 3 条 → 10 条）
# ---------------------------------------------------------------------------
def build_top_new() -> list[dict]:
    rows = [
        (1, "ai-agent-engineer", "AI Agent工程师", "人工智能", "2026-08-01", 98),
        (2, "aigc-product-manager", "AIGC产品经理", "互联网", "2026-07-29", 92),
        (3, "data-governance-engineer", "数据治理工程师", "企业服务", "2026-07-25", 86),
        (4, "llm-algo-engineer", "大模型算法工程师", "人工智能", "2026-07-21", 84),
        (5, "ai-product-manager", "AI产品经理", "互联网", "2026-07-18", 81),
        (6, "cv-engineer", "计算机视觉工程师", "人工智能", "2026-07-14", 77),
        (7, "recommend-engineer", "推荐算法工程师", "互联网", "2026-07-10", 72),
        (8, "data-warehouse-engineer", "数据仓库工程师", "大数据", "2026-07-06", 68),
        (9, "frontend-engineer", "前端开发工程师", "互联网", "2026-07-02", 64),
        (10, "backend-engineer", "后端开发工程师", "互联网", "2026-06-28", 61),
    ]
    return [
        {"rank": r, "id": i, "name": n, "industry": ind, "discoverTime": t, "heat": h}
        for r, i, n, ind, t, h in rows
    ]

# ---------------------------------------------------------------------------
# 2. industryCloudData：新岗位行业分布词云（原 5 行业 → 15 行业）
# ---------------------------------------------------------------------------
def build_cloud() -> list[dict]:
    rows = [
        ("人工智能", 98), ("金融", 82), ("电商", 76), ("智能制造", 74), ("新能源", 70),
        ("云计算", 66), ("医疗", 64), ("数据分析", 60), ("教育", 56), ("自动驾驶", 55),
        ("半导体", 50), ("文娱传媒", 46), ("零售", 42), ("生物医药", 38), ("数字营销", 34),
    ]
    return [{"name": n, "value": v} for n, v in rows]

# ---------------------------------------------------------------------------
# 3. positionAreaDataMap：既有岗位能力动态
#    10 岗位 × 3 系列（新增/维持/下降技能数量）× 8 半年度
# ---------------------------------------------------------------------------
def _grow(rank: int, base: int, steps: list[int]) -> list[int]:
    start = base + rank * 0  # rank 只影响起始基准，由 base 决定
    return [start + s for s in steps]


def build_area_map() -> dict:
    new_steps = [0, 5, 11, 18, 26, 35, 45, 56]
    keep_steps = [0, 3, 6, 9, 13, 17, 21, 25]
    down_steps = [0, 1, 2, 3, 5, 7, 9, 11]

    milestones = {
        "AI产品经理": [
            {"time": "2023下半年", "event": "大模型技术成熟，AI 产品经理岗位需求萌芽"},
            {"time": "2024下半年", "event": "AIGC 技术爆发带动产品经理需求激增"},
            {"time": "2026上半年", "event": "复合型 AI 产品人才供不应求"},
        ],
        "数据治理工程师": [
            {"time": "2023下半年", "event": "数据合规监管体系初步建立"},
            {"time": "2024下半年", "event": "数据要素市场化建设加速"},
            {"time": "2026上半年", "event": "数据治理岗位跃升为企业标配"},
        ],
        "AIGC产品经理": [
            {"time": "2023下半年", "event": "大模型应用场景集中爆发"},
            {"time": "2024下半年", "event": "Agent 产品形态开始兴起"},
            {"time": "2026上半年", "event": "多模态产品经理成为稀缺人才"},
        ],
        "大模型算法工程师": [
            {"time": "2023下半年", "event": "GPT 类大模型席卷各行业"},
            {"time": "2024下半年", "event": "开源模型降低训练门槛，微调需求旺盛"},
            {"time": "2026上半年", "event": "推理优化成为降本增效关键能力"},
        ],
        "AI Agent工程师": [
            {"time": "2023下半年", "event": "Agent 概念在业内首次升温"},
            {"time": "2024下半年", "event": "工具调用范式落地，Agent 开发需求激增"},
            {"time": "2026上半年", "event": "多智能体协作成为企业标配"},
        ],
        "计算机视觉工程师": [
            {"time": "2023下半年", "event": "视觉大模型重构传统 CV 技术栈"},
            {"time": "2024下半年", "event": "多模态融合应用快速落地"},
            {"time": "2026上半年", "event": "端侧视觉推理需求上升"},
        ],
        "推荐算法工程师": [
            {"time": "2023下半年", "event": "推荐系统进入深度学习深水区"},
            {"time": "2024下半年", "event": "大模型赋能个性化推荐"},
            {"time": "2026上半年", "event": "内容理解与推荐一体化成为趋势"},
        ],
        "数据仓库工程师": [
            {"time": "2023下半年", "event": "实时数仓架构逐步普及"},
            {"time": "2024下半年", "event": "数据湖仓一体理念落地"},
            {"time": "2026上半年", "event": "湖仓一体化平台成为主流"},
        ],
        "前端开发工程师": [
            {"time": "2023下半年", "event": "微前端与跨端技术持续演进"},
            {"time": "2024下半年", "event": "AI 辅助编程工具渗透前端开发"},
            {"time": "2026上半年", "event": "低代码平台分流部分前端需求"},
        ],
        "后端开发工程师": [
            {"time": "2023下半年", "event": "云原生架构成为后端主流"},
            {"time": "2024下半年", "event": "AI 代码助手提升开发效率"},
            {"time": "2026上半年", "event": "智能体服务端需求催生新方向"},
        ],
    }

    area_map = {}
    for rank, name in enumerate(POSITION_NAMES, start=1):
        # 新增/维持/下降：起始值随排名升高，整体趋势与岗位热度一致
        new = [8 + 2 * rank + s for s in new_steps]
        keep = [22 + rank + s for s in keep_steps]
        down = [5 + rank + s for s in down_steps]
        area_map[f"pos-{rank}"] = {
            "categories": HALF_YEARS,
            "series": [
                {"name": "新增技能数量", "data": new},
                {"name": "维持技能数量", "data": keep},
                {"name": "下降技能数量", "data": down},
            ],
            "milestones": milestones[name],
        }
    return area_map

# ---------------------------------------------------------------------------
# 4. positionTrendData：岗位需求趋势（原 3 条 → 6 条 · 3 升 3 降 · 8 半年度）
# ---------------------------------------------------------------------------
def build_trend() -> dict:
    series = [
        # ---- 整体上升 ----
        {"name": "AI产品经理", "data": [22, 28, 36, 45, 58, 74, 95, 120]},
        {"name": "大模型算法工程师", "data": [18, 26, 38, 52, 70, 88, 105, 128]},
        {"name": "AI Agent工程师", "data": [10, 18, 30, 46, 64, 85, 110, 140]},
        # ---- 整体下降 ----
        {"name": "前端开发工程师", "data": [48, 45, 42, 38, 35, 31, 28, 25]},
        {"name": "后端开发工程师", "data": [52, 50, 47, 44, 40, 37, 34, 31]},
        {"name": "推荐算法工程师", "data": [40, 39, 36, 32, 28, 24, 20, 17]},
    ]
    return {"years": HALF_YEARS, "series": series}

# ---------------------------------------------------------------------------
# 5. hotSkillsData：热门技能需求（原 5 项 → 8 项/岗位 × 10 岗位）
# ---------------------------------------------------------------------------
def build_hot_skills() -> dict:
    return {
        "AI产品经理": [
            {"name": "需求分析", "value": 92}, {"name": "产品设计", "value": 88},
            {"name": "AIGC应用", "value": 85}, {"name": "数据分析", "value": 78},
            {"name": "用户研究", "value": 72}, {"name": "项目管理", "value": 66},
            {"name": "商业分析", "value": 62}, {"name": "原型设计", "value": 58},
        ],
        "数据治理工程师": [
            {"name": "数据质量管理", "value": 90}, {"name": "元数据管理", "value": 85},
            {"name": "数据安全", "value": 82}, {"name": "ETL", "value": 76},
            {"name": "数据血缘", "value": 70}, {"name": "数据标准", "value": 66},
            {"name": "数据分类分级", "value": 62}, {"name": "数据合规", "value": 58},
        ],
        "AIGC产品经理": [
            {"name": "提示词工程", "value": 91}, {"name": "多模态应用", "value": 86},
            {"name": "Agent编排", "value": 83}, {"name": "产品设计", "value": 77},
            {"name": "模型评估", "value": 71}, {"name": "需求分析", "value": 67},
            {"name": "数据标注", "value": 63}, {"name": "内容策划", "value": 59},
        ],
        "大模型算法工程师": [
            {"name": "大模型微调", "value": 94}, {"name": "Prompt工程", "value": 89},
            {"name": "分布式训练", "value": 84}, {"name": "推理优化", "value": 80},
            {"name": "模型评估", "value": 75}, {"name": "数据处理", "value": 70},
            {"name": "RAG应用", "value": 66}, {"name": "模型安全", "value": 62},
        ],
        "AI Agent工程师": [
            {"name": "Agent框架", "value": 90}, {"name": "工具调用", "value": 85},
            {"name": "多智能体协作", "value": 81}, {"name": "大模型应用", "value": 78},
            {"name": "函数调用", "value": 72}, {"name": "提示工程", "value": 68},
            {"name": "工作流编排", "value": 64}, {"name": "记忆管理", "value": 60},
        ],
        "计算机视觉工程师": [
            {"name": "目标检测", "value": 89}, {"name": "图像分割", "value": 84},
            {"name": "多模态理解", "value": 79}, {"name": "模型压缩", "value": 74},
            {"name": "数据标注", "value": 68}, {"name": "3D视觉", "value": 65},
            {"name": "视频理解", "value": 61}, {"name": "端侧部署", "value": 57},
        ],
        "推荐算法工程师": [
            {"name": "召回算法", "value": 88}, {"name": "排序模型", "value": 84},
            {"name": "特征工程", "value": 79}, {"name": "多目标优化", "value": 74},
            {"name": "冷启动策略", "value": 68}, {"name": "用户画像", "value": 65},
            {"name": "实时计算", "value": 61}, {"name": "大模型推荐", "value": 58},
        ],
        "数据仓库工程师": [
            {"name": "数仓建模", "value": 86}, {"name": "ETL调度", "value": 82},
            {"name": "数据湖", "value": 77}, {"name": "实时计算", "value": 72},
            {"name": "数据血缘", "value": 66}, {"name": "SQL优化", "value": 62},
            {"name": "数据可视化", "value": 58}, {"name": "湖仓一体", "value": 54},
        ],
        "前端开发工程师": [
            {"name": "微前端架构", "value": 85}, {"name": "可视化大屏", "value": 80},
            {"name": "跨端开发", "value": 76}, {"name": "TypeScript", "value": 72},
            {"name": "Vite构建", "value": 66}, {"name": "性能优化", "value": 63},
            {"name": "组件库开发", "value": 59}, {"name": "WebGL", "value": 55},
        ],
        "后端开发工程师": [
            {"name": "高并发架构", "value": 84}, {"name": "微服务治理", "value": 80},
            {"name": "云原生", "value": 75}, {"name": "Go语言", "value": 71},
            {"name": "分布式事务", "value": 67}, {"name": "消息队列", "value": 63},
            {"name": "容器编排", "value": 59}, {"name": "可观测性", "value": 55},
        ],
    }

# ---------------------------------------------------------------------------
# 6. dataSourceCategoryList：数据源管理概览（原 岗位/技能/公司/用户 → 5 数据源分类）
# ---------------------------------------------------------------------------
def build_ds_categories() -> list[dict]:
    return [
        {"name": "招聘网站", "value": 35, "color": "#F56C2D"},
        {"name": "企业官网", "value": 24, "color": "#409EFF"},
        {"name": "行业报告", "value": 18, "color": "#67C23A"},
        {"name": "社区数据", "value": 13, "color": "#E6A23C"},
        {"name": "政策数据", "value": 10, "color": "#9B59B6"},
    ]

# ---------------------------------------------------------------------------
# 组装 SQL
# ---------------------------------------------------------------------------
def _update_sql(snapshot_type: str, data) -> str:
    json_str = json.dumps(data, ensure_ascii=False)
    return (
        f"UPDATE zhiyin_dashboard_snapshots\n"
        f"SET data = '{json_str}'::json, generated_at = now()\n"
        f"WHERE snapshot_type = '{snapshot_type}' AND snapshot_key = 'seed';\n"
    )


def main() -> None:
    snapshots = {
        "topNewPositions": build_top_new(),
        "industryCloudData": build_cloud(),
        "positionAreaDataMap": build_area_map(),
        "positionTrendData": build_trend(),
        "hotSkillsData": build_hot_skills(),
        "dataSourceCategoryList": build_ds_categories(),
    }

    lines = [
        "-- ============================================================",
        "-- 首页 Dashboard UI 迭代 · 快照模拟数据更新",
        "-- 生成日期：2026-08-07",
        "-- 更新范围：topNewPositions / industryCloudData / positionAreaDataMap",
        "--           / positionTrendData / hotSkillsData / dataSourceCategoryList",
        "-- 说明：仅 UPDATE 快照 JSON，不删除/不新增业务数据，可重复执行。",
        "-- ============================================================",
        "BEGIN;",
    ]
    for stype, data in snapshots.items():
        if isinstance(data, list):
            desc = f"{len(data)} 条"
        elif stype == "positionTrendData":
            desc = f"{len(data['series'])} 条折线 · {len(data['years'])} 个区间"
        else:
            desc = f"{len(data)} 个岗位"
        lines.append("")
        lines.append(f"-- ----- {stype} ({desc}) -----")
        lines.append(_update_sql(stype, data))
    lines.append("")
    lines.append("COMMIT;")
    lines.append("")

    sql = "\n".join(lines)
    with open(SQL_PATH, "w", encoding="utf-8") as fh:
        fh.write(sql)

    # 控制台摘要（Windows 控制台编码受限，仅打印 ASCII 信息）
    print(f"SQL written to {SQL_PATH} ({len(sql)} chars)")
    for stype, data in snapshots.items():
        if isinstance(data, list):
            print(f"  {stype}: {len(data)} items")
        elif isinstance(data, dict):
            print(f"  {stype}: {len(data)} keys")
    print("HALF_YEARS =", len(HALF_YEARS), "| top-new =", len(build_top_new()))


if __name__ == "__main__":
    main()
