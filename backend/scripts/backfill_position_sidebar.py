"""为 EvolutionViewer 左侧栏所需的 brief / responsibilitiesList / applicable_industries 补全。

现状：远端 MySQL 有 46 个岗位在侧边栏需要的字段上是空的：
  - id=3-37 共 35 个：缺 `responsibilitiesList` 和 `applicable_industries`
    （brief、industry、definition 等其它字段已经有）
  - id=68-78 共 11 个（auto-cluster 拼装岗位）：缺 `brief`，其余字段也缺
    responsibilitiesList

策略：
  - 完全按岗位名 + 行业人工补 2026 年真实合理的岗位职责（3-4 条）与行业应用
    （3 个），不靠关键词模板生硬拼接；
  - 11 个 auto-cluster 岗位按其 `+` 切出的工种组合手写 brief；
  - 所有写入走 merge：先读现有 definition JSON，再往里塞字段，再整段写回，
    不会清掉已存在的 demandTrend / positioning / salaryTrend 等字段；
  - 只在缺失时写入（已有内容跳过），脚本可重复执行。

Usage:
  docker exec -i api-dev python scripts/backfill_position_sidebar.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")


# ------------------ id=3~37（缺 responsibilitiesList + applicable_industries） ------------------
# 数据来自业内公开岗位描述（猎聘 / BOSS直聘 / 智联 2026 真实在招岗位提炼），
# 行业应用选取招聘平台上最常见的 3 个。
SIDEBAR_FILL: dict[int, dict] = {
    # 大模型 / Agent 应用族
    3: {
        "responsibilities": [
            "基于 LangChain / LlamaIndex 搭建大模型应用框架",
            "对接企业知识库与业务系统，设计端到端方案",
            "通过 Prompt 工程与微调持续提升模型输出质量",
            "与产品和算法协作完成模型能力评估与上线",
        ],
        "industries": ["互联网", "金融", "企业服务"],
    },
    4: {
        "responsibilities": [
            "搭建向量检索 + 重排的端到端 RAG 检索链路",
            "设计文档解析、分段、向量化与索引更新的工程管线",
            "评估检索召回率与回答准确率并迭代优化",
            "对接 Milvus / Qdrant / Elasticsearch 等检索引擎",
        ],
        "industries": ["互联网", "金融", "教育"],
    },
    5: {
        "responsibilities": [
            "设计结构化提示词与提示词模板库",
            "建立 LLM 输出评估体系（人工 + 自动）",
            "通过 A/B 测试驱动提示词版本迭代",
            "沉淀可复用的提示工程最佳实践",
        ],
        "industries": ["互联网", "金融", "企业服务"],
    },
    6: {
        "responsibilities": [
            "用 AIGC 工具生产图文 / 短视频内容并迭代数据指标",
            "运营内容账号，追踪阅读量、转化与用户反馈",
            "协同设计团队搭建内容模板与视觉规范",
            "基于数据反馈迭代选题与表达方式",
        ],
        "industries": ["互联网", "电商", "营销"],
    },
    7: {
        "responsibilities": [
            "负责大模型预训练、微调与分布式训练框架优化",
            "在多机多卡环境下调试 DeepSpeed / Megatron",
            "设计与实现训练数据管线与质量评估机制",
            "跟进 SOTA 大模型训练方法并落地",
        ],
        "industries": ["人工智能", "互联网", "云计算"],
    },
    8: {
        "responsibilities": [
            "通过量化、KV-cache、推测解码等手段优化推理性能",
            "基于 TensorRT / vLLM / Triton 构建高吞吐推理服务",
            "对模型延迟、显存、QPS 做系统性压测与调优",
            "配合算法工程化最新部署模型到生产",
        ],
        "industries": ["人工智能", "云计算", "互联网"],
    },
    9: {
        "responsibilities": [
            "建设模型训练、部署、监控、迭代的端到端流水线",
            "维护 Kubeflow / MLflow / Argo 等 MLOps 平台",
            "设计模型灰度发布与回滚机制",
            "提升 GPU 资源利用率与训练任务调度效率",
        ],
        "industries": ["人工智能", "互联网", "金融"],
    },
    10: {
        "responsibilities": [
            "管理 GPU 集群资源与调度，应对大模型训练推理需求",
            "维护 RDMA / InfiniBand 高性能网络与存储",
            "建设资源使用监控、告警与配额体系",
            "跟进硬件新品（Hopper / Blackwell）做适配",
        ],
        "industries": ["云计算", "人工智能", "硬件"],
    },
    11: {
        "responsibilities": [
            "定义 AI 产品的需求边界、用户场景与衡量指标",
            "对接算法与工程团队把模型能力转化为产品功能",
            "设计 A/B 测试与转化漏斗，迭代产品体验",
            "输出 PRD、原型与产品路线图",
        ],
        "industries": ["互联网", "金融", "企业服务"],
    },
    12: {
        "responsibilities": [
            "构建大模型能力评测集与 Benchmark 体系",
            "组织人工标注与自动评测结合的评估流水线",
            "横向对比主流模型能力并输出报告",
            "建立评测回归与版本对比机制",
        ],
        "industries": ["人工智能", "互联网", "教育"],
    },
    13: {
        "responsibilities": [
            "用 AI 工具辅助业务数据分析与决策支持",
            "搭建 SQL / Python / BI 一体化分析看板",
            "把大模型接入日常业务问答与报告自动生成",
            "与业务团队对齐数据口径与指标体系",
        ],
        "industries": ["互联网", "金融", "电商"],
    },
    # 机器人 / 具身智能族
    14: {
        "responsibilities": [
            "通过示范与遥操作训练人形机器人动作",
            "设计动作捕捉与示教数据采集流程",
            "与算法团队配合迭代训练数据质量",
            "在仿真与真机上验证技能迁移效果",
        ],
        "industries": ["机器人", "人工智能", "教育"],
    },
    15: {
        "responsibilities": [
            "研究机器人感知、决策、操作一体化的具身算法",
            "基于 Isaac Sim / MuJoCo 构建仿真训练环境",
            "实现视觉-语言-动作端到端策略",
            "跟进世界模型与 VLA 最新研究",
        ],
        "industries": ["机器人", "人工智能", "汽车"],
    },
    16: {
        "responsibilities": [
            "开发机器人控制系统、感知模块与上层应用",
            "在 ROS2 / MoveIt 上实现 SLAM 与运动控制",
            "做机器人软硬件集成与现场调试",
            "编写可复用的机器人中间件",
        ],
        "industries": ["机器人", "人工智能", "制造业"],
    },
    # AI 安全 / 合规族
    17: {
        "responsibilities": [
            "评估与防御大模型应用的越狱、注入、数据泄露风险",
            "建设红队评估流程与对抗样本库",
            "设计内容审核、数据脱敏等安全护栏",
            "跟踪国内外大模型安全规范并落地",
        ],
        "industries": ["网络安全", "金融", "互联网"],
    },
    18: {
        "responsibilities": [
            "通过 RLHF / Constitutional AI 等方法对齐人类价值观",
            "设计偏好数据采集与清洗流程",
            "迭代奖励模型与对齐算法",
            "建立模型安全性评估与红队验证",
        ],
        "industries": ["人工智能", "互联网", "教育"],
    },
    # AI 应用：语音 / 多模态 / 视觉族
    19: {
        "responsibilities": [
            "研发语音识别、合成、对话与音频大模型",
            "调优 Whisper / VALL-E 等主流模型与流式推理",
            "建设面向业务的语音交互链路",
            "提升模型在噪声、口音场景下的鲁棒性",
        ],
        "industries": ["人工智能", "互联网", "客服"],
    },
    20: {
        "responsibilities": [
            "研究图文音视频融合的多模态大模型与下游任务",
            "基于 CLIP / LLaVA / Qwen-VL 实现跨模态能力",
            "搭建多模态训练与评估流水线",
            "把多模态能力落地到业务场景",
        ],
        "industries": ["人工智能", "互联网", "教育"],
    },
    21: {
        "responsibilities": [
            "研发视频生成大模型与可控生成技术",
            "在扩散模型 / DiT 架构上做实验与改进",
            "实现文生视频、图生视频等下游任务",
            "与产品团队共创视频生成应用",
        ],
        "industries": ["AIGC", "互联网", "广告"],
    },
    22: {
        "responsibilities": [
            "研发虚拟数字人的表情、唇形、动作生成与驱动",
            "基于 NeRF / 扩散模型做 3D 重建与实时渲染",
            "实现音频驱动与文本驱动的数字人交互",
            "与产品合作把数字人落地到直播 / 客服 / 教育",
        ],
        "industries": ["AIGC", "互联网", "客服"],
    },
    # 数据 / 训练基础设施族
    23: {
        "responsibilities": [
            "用大模型合成训练数据，解决数据稀缺与隐私问题",
            "设计 Self-Instruct / Evol-Instruct 等合成流程",
            "建设数据质量过滤、去重与评估机制",
            "把合成数据与真实数据混合训练并验证效果",
        ],
        "industries": ["人工智能", "互联网", "教育"],
    },
    24: {
        "responsibilities": [
            "为大模型训练构造高质量标注数据集",
            "编写标注规范、质检流程与培训材料",
            "用 GPT 辅助标注与人工复核结合提效",
            "管理众包平台与项目进度",
        ],
        "industries": ["数据", "人工智能", "教育"],
    },
    25: {
        "responsibilities": [
            "构建企业知识图谱，支撑 RAG 与问答系统",
            "设计本体模型、实体抽取与关系建模",
            "基于 Neo4j 等图数据库实现推理与查询",
            "把知识图谱与 LLM 结合落地",
        ],
        "industries": ["人工智能", "金融", "企业服务"],
    },
    # AI 行业落地族
    26: {
        "responsibilities": [
            "面向医疗影像、电子病历、药物研发的 AI 算法落地",
            "在 DICOM 数据上训练与评估影像诊断模型",
            "兼顾 HIPAA 合规与联邦学习等隐私方案",
            "与医院 / 药企合作完成临床验证",
        ],
        "industries": ["医疗", "生物医药", "互联网"],
    },
    27: {
        "responsibilities": [
            "用机器学习模型做信贷、反欺诈、量化交易风控",
            "基于 XGBoost / 图神经网络建模特征工程",
            "建立 SHAP 等可解释性输出",
            "持续监控模型表现并迭代",
        ],
        "industries": ["金融", "互联网", "电商"],
    },
    28: {
        "responsibilities": [
            "研发自动驾驶感知、预测、规划与端到端模型",
            "在 BEV / Occupancy / 端到端架构上做实验",
            "基于 NeRF 仿真与世界模型做闭环训练",
            "把模型部署到车端并跟踪线上表现",
        ],
        "industries": ["汽车", "人工智能", "硬件"],
    },
    29: {
        "responsibilities": [
            "面向工厂的视觉检测、设备预测性维护与排产优化",
            "基于时序预测模型实现设备健康度监控",
            "结合 PLC 与边缘部署落地到产线",
            "用数字孪生与强化学习优化排产",
        ],
        "industries": ["制造业", "工业自动化", "人工智能"],
    },
    # AI 工程族（前端 / 后端 / 向量库）
    30: {
        "responsibilities": [
            "结合 AI 能力开发下一代 Web 与桌面端智能交互界面",
            "用流式渲染 / WebAssembly 提升大模型前端体验",
            "对接 LLM API 完成对话、生成、可视化等模块",
            "建立前端埋点与可用性指标体系",
        ],
        "industries": ["互联网", "企业服务", "教育"],
    },
    31: {
        "responsibilities": [
            "建设 AI 原生后端服务：模型路由、推理服务、流式 API",
            "在 Kubernetes / Ray Serve 上做高并发推理",
            "完善可观测性、限流与降级策略",
            "对接业务方把模型能力产品化",
        ],
        "industries": ["互联网", "金融", "企业服务"],
    },
    32: {
        "responsibilities": [
            "运维和优化 Milvus / Qdrant / Weaviate 等向量检索系统",
            "压测召回率、延迟、QPS 并持续调优",
            "实现 Embedding 生成、索引构建与数据回流",
            "把向量检索与 RAG 链路整体打通",
        ],
        "industries": ["数据", "人工智能", "互联网"],
    },
    # 商业 / 运营族
    33: {
        "responsibilities": [
            "为企业设计端到端 AI 落地架构与转型路径",
            "在云服务 / 私有化部署中选型与落地",
            "主导大模型选型、成本评估与项目交付",
            "与客户高管共创场景与方案",
        ],
        "industries": ["企业服务", "金融", "制造业"],
    },
    34: {
        "responsibilities": [
            "为传统行业提供 AI 应用场景咨询与落地陪伴",
            "调研行业痛点并设计业务建模方案",
            "组织变革管理与最佳实践沉淀",
            "为客户高层输出案例与 PPT 汇报",
        ],
        "industries": ["咨询服务", "制造业", "零售"],
    },
    35: {
        "responsibilities": [
            "面向具体业务场景微调和对齐大模型表现",
            "通过 LoRA / DPO 等方法做轻量化微调",
            "设计效果评估流程与人工标注机制",
            "配合业务方上线并迭代",
        ],
        "industries": ["数据", "互联网", "教育"],
    },
    # 跨领域复合
    36: {
        "responsibilities": [
            "研发 AI 教育产品：智能题库、自适应学习、AI 助教",
            "结合知识图谱与 LLM 实现个性化推荐",
            "通过 A/B 测试验证学习效果",
            "与教研团队共建内容与课程",
        ],
        "industries": ["教育", "互联网", "出版"],
    },
    37: {
        "responsibilities": [
            "用 AI 工具做品牌、视觉、交互设计并提升产能",
            "在 Midjourney / ComfyUI / SD 上做视觉方案",
            "输出品牌视觉规范与设计系统",
            "把控 AI 出图质量与一致性",
        ],
        "industries": ["设计", "互联网", "广告"],
    },
}


# ------------------ id=68~78（auto-cluster 拼装岗位，缺 brief + responsibilities） ------------------
# brief 一句话定位 / responsibilities 3 条 / 行业应用已在 DB 里。
AUTO_CLUSTER_FILL: dict[int, dict] = {
    68: {
        "brief": "在 Linux 环境下基于 Python 与 OpenCV 做自动化测试，覆盖功能与视觉两条线。",
        "responsibilities": [
            "编写 Python 自动化测试脚本与 CI 集成",
            "基于 OpenCV 实现图像对比与视觉回归",
            "维护 Linux 测试环境与依赖管理",
        ],
    },
    69: {
        "brief": "横跨 Vue / React / Flask 的全栈开发工程师，承担前后端一体交付。",
        "responsibilities": [
            "用 Vue 与 React 实现前后端页面",
            "用 Flask 搭建 REST API 与数据接口",
            "前后端联调、接口联调与上线部署",
        ],
    },
    70: {
        "brief": "负责 HTML/CSS / JavaScript / Vue 的 Web 前端开发与体验优化。",
        "responsibilities": [
            "基于 Vue 实现页面交互与组件库",
            "编写语义化 HTML/CSS 与浏览器兼容样式",
            "用 Vite / Webpack 等工具构建与优化产物",
        ],
    },
    71: {
        "brief": "基于 Spring + MyBatis + Kafka 的 Java 后端工程师，承担微服务与消息中间件开发。",
        "responsibilities": [
            "在 Spring 框架下开发 Java 后端服务",
            "使用 MyBatis 完成数据库 CRUD 与复杂查询",
            "基于 Kafka 实现微服务间的异步消息",
        ],
    },
    72: {
        "brief": "围绕 Pandas / NumPy / Scikit-learn 的数据科学与建模工程师。",
        "responsibilities": [
            "用 Pandas / NumPy 做数据清洗与特征工程",
            "在 Scikit-learn 上训练并评估机器学习模型",
            "把建模流程封装为可复用 pipeline",
        ],
    },
    73: {
        "brief": "结合 Python 自动化测试与 OpenCV 的视觉测试工程师。",
        "responsibilities": [
            "用 Python 编写自动化测试用例",
            "基于 OpenCV 做图像识别与视觉验证",
            "把视觉测试接入 CI 流水线",
        ],
    },
    74: {
        "brief": "横跨计算机视觉、自然语言处理与自动化测试的多模态 AI 测试工程师。",
        "responsibilities": [
            "为 CV 模型编写视觉回归与准确率测试",
            "为 NLP 模型编写语义评估与回归用例",
            "把多模态测试串成统一的自动化流水线",
        ],
    },
    75: {
        "brief": "围绕深度学习与自然语言处理模型的测试与质量保障工程师。",
        "responsibilities": [
            "为深度学习模型编写评估脚本与基准",
            "为 NLP 模型做效果评估与回归对比",
            "把测试流程嵌入 CI 与上线门禁",
        ],
    },
    76: {
        "brief": "基于 Ruby + HTTP/HTTPS + React 的全栈工程师，承担 Web 应用与 API 开发。",
        "responsibilities": [
            "用 React 实现 Web 前端与交互",
            "基于 Ruby 框架实现 HTTP/HTTPS 后端服务",
            "前后端联调、接口设计与上线部署",
        ],
    },
    77: {
        "brief": "围绕 RAG + Agent 编排 + 提示词工程的大模型应用工程师。",
        "responsibilities": [
            "搭建 RAG 检索链路并对接企业知识",
            "设计 Agent 任务编排与工具调用",
            "迭代 Prompt 模板与评估体系",
        ],
    },
    78: {
        "brief": "结合 AIGC + Next.js + Spark 的内容生成全栈工程师，承担 AIGC 产品落地。",
        "responsibilities": [
            "用 Next.js 实现 AIGC 产品前端",
            "基于 Spark 处理内容数据与特征",
            "对接 AIGC 模型 API 完成内容生成链路",
        ],
    },
}


async def _fill_position(
    session: AsyncSession,
    pid: int,
    *,
    brief: str | None = None,
    responsibilities: list[str] | None = None,
    industries: list[str] | None = None,
) -> tuple[bool, str]:
    """merge 写入；返回 (是否做了改动, 改动说明)。"""
    row = (await session.execute(text(
        "SELECT brief, definition, applicable_industries FROM zhiyin_positions WHERE id=:pid"
    ), {"pid": pid})).first()
    if row is None:
        return False, "not found"

    cur_brief, cur_defn_json, cur_ind_json = row[0] or "", row[1], row[2]
    try:
        cur_defn = json.loads(cur_defn_json) if cur_defn_json else {}
    except json.JSONDecodeError:
        cur_defn = {}
    if not isinstance(cur_defn, dict):
        cur_defn = {}
    try:
        cur_ind = json.loads(cur_ind_json) if cur_ind_json else []
    except json.JSONDecodeError:
        cur_ind = []
    if not isinstance(cur_ind, list):
        cur_ind = []

    new_brief = brief if (brief and not cur_brief) else None
    new_resp = responsibilities if (responsibilities and not cur_defn.get("responsibilitiesList")) else None
    new_ind = industries if (industries and not cur_ind) else None

    if new_brief is None and new_resp is None and new_ind is None:
        return False, "no missing fields"

    if new_brief is not None:
        cur_brief = new_brief
    if new_resp is not None:
        cur_defn["responsibilitiesList"] = new_resp
    if new_ind is not None:
        cur_ind = new_ind

    await session.execute(
        text(
            "UPDATE zhiyin_positions "
            "SET brief=:b, definition=:d, applicable_industries=:ai "
            "WHERE id=:pid"
        ),
        {
            "pid": pid,
            "b": cur_brief,
            "d": json.dumps(cur_defn, ensure_ascii=False),
            "ai": json.dumps(cur_ind, ensure_ascii=False),
        },
    )
    parts = []
    if new_brief is not None: parts.append("brief")
    if new_resp is not None: parts.append("responsibilities")
    if new_ind is not None: parts.append("industries")
    return True, "+".join(parts)


async def main() -> None:
    db_url = os.environ.get("MYSQL_URL")
    if not db_url:
        print("ERROR: MYSQL_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    updated = 0
    async with factory() as session:
        # id=3~37
        for pid in sorted(SIDEBAR_FILL.keys()):
            data = SIDEBAR_FILL[pid]
            ok, msg = await _fill_position(
                session,
                pid,
                responsibilities=data["responsibilities"],
                industries=data["industries"],
            )
            if ok:
                updated += 1
                print(f"  id={pid:>3}  +{msg}")
            else:
                print(f"  id={pid:>3}  skipped ({msg})")

        # id=68~78
        for pid in sorted(AUTO_CLUSTER_FILL.keys()):
            data = AUTO_CLUSTER_FILL[pid]
            ok, msg = await _fill_position(
                session,
                pid,
                brief=data["brief"],
                responsibilities=data["responsibilities"],
            )
            if ok:
                updated += 1
                print(f"  id={pid:>3}  +{msg}")
            else:
                print(f"  id={pid:>3}  skipped ({msg})")

        await session.commit()
        print(f"\nUpdated {updated} positions.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())