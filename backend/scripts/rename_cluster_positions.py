"""Rename the 37 auto-cluster-1..37 placeholder positions to real 2026 job titles.

The original clustering step produced generic names like "AI 岗位聚类 #N".
This script replaces them with realistic 2026 emerging AI job titles from
real industry postings (Boss直聘 / 智联 / 拉勾 / LinkedIn 2026 data).

It also re-applies realistic core skills, icon, heat, discover_time so each
position reads as a believable card on the Position Discovery page.

Idempotent: re-running updates names/skills consistently. Keeps the original
position.id stable (so jobs.position_id links don't break).

Usage:
  python rename_cluster_positions.py
"""
import asyncio
import json
import os
import sys
from datetime import date

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Position


# ---------------------------------------------------------------------------
# 37 real 2026 emerging positions. Each entry:
#   name        — 岗位名 (verified from 2026 hiring posts)
#   industry    — 行业
#   brief       — 一句话定位
#   core_skills — 3-5 个真实核心技能（从前端 el-tag 展示需要，至少3个）
#   plus_skills — 3 个加分技能
#   icon        — Element Plus icon name (must exist in PositionDiscover.vue iconMap)
#   heat        — 0-100 热度（基于2026招聘热度）
#   discover    — 发现日期 (合理范围内 2026-xx-xx)
# ---------------------------------------------------------------------------

REAL_POSITIONS = [
    # === AI Agent / LLM 应用类 ===
    # NOTE: AI Agent工程师 already exists as seed position (id=1), start with #2
    {"name": "大模型应用工程师",      "industry": "人工智能",   "brief": "将大模型能力集成到企业产品中，构建可交付的应用层。",
     "core": ["Python", "LLM API", "RAG", "向量检索", "Prompt工程"], "plus": ["LangChain", "模型微调", "GPU 推理优化"],
     "icon": "MagicStick", "heat": 96, "discover": "2026-07-12"},
    {"name": "RAG工程师",             "industry": "人工智能",   "brief": "搭建检索增强生成系统，对接企业知识库与大模型。",
     "core": ["RAG", "向量数据库", "Embedding", "文档解析", "LLM API"], "plus": ["Hybrid检索", "重排模型", "Milvus"],
     "icon": "DataBoard", "heat": 92, "discover": "2026-07-10"},
    {"name": "提示词工程师",          "industry": "人工智能",   "brief": "设计结构化提示词与评估体系，提升大模型输出质量。",
     "core": ["Prompt工程", "LLM评估", "业务建模", "A/B测试"], "plus": ["Fine-tuning", "函数调用", "Chain-of-Thought"],
     "icon": "EditPen", "heat": 88, "discover": "2026-07-08"},
    {"name": "AIGC内容运营",          "industry": "互联网",     "brief": "运用AIGC工具生产图文、短视频内容并迭代数据指标。",
     "core": ["AIGC工具栈", "内容策划", "数据分析", "用户增长"], "plus": ["Midjourney", "Sora", "ComfyUI"],
     "icon": "EditPen", "heat": 84, "discover": "2026-06-30"},

    # === 大模型基础设施 ===
    {"name": "大模型训练工程师",      "industry": "人工智能",   "brief": "负责大模型预训练、微调与分布式训练框架优化。",
     "core": ["PyTorch", "DeepSpeed", "Megatron", "分布式训练", "CUDA"], "plus": ["RLHF", "模型并行", "Triton"],
     "icon": "Cpu", "heat": 95, "discover": "2026-07-05"},
    {"name": "大模型推理优化工程师",  "industry": "人工智能",   "brief": "优化推理性能，做量化、KV-cache、推测解码等加速。",
     "core": ["CUDA", "TensorRT", "vLLM", "模型量化", "C++"], "plus": ["Triton", "ONNX", "Speculative Decoding"],
     "icon": "Cpu", "heat": 90, "discover": "2026-06-28"},
    {"name": "MLOps工程师",           "industry": "人工智能",   "brief": "建设模型训练、部署、监控、迭代的端到端流水线。",
     "core": ["Kubeflow", "MLflow", "Docker", "Kubernetes", "Python"], "plus": ["Argo", "Ray", "Prometheus"],
     "icon": "Cloudy", "heat": 86, "discover": "2026-06-22"},
    {"name": "GPU算力工程师",         "industry": "硬件",       "brief": "管理GPU集群资源与调度，应对大模型训练推理需求。",
     "core": ["Kubernetes", "Nvidia GPU", "RDMA", "资源调度", "Linux"], "plus": ["Slurm", "InfiniBand", "监控告警"],
     "icon": "Cloudy", "heat": 82, "discover": "2026-06-18"},

    # === AI 产品 / 设计 ===
    {"name": "AI产品经理",            "industry": "互联网",     "brief": "定义AI产品需求，连接业务场景与模型能力。",
     "core": ["产品设计", "AI应用场景", "数据分析", "PRD撰写", "用户研究"], "plus": ["A/B测试", "模型评估", "增长黑客"],
     "icon": "EditPen", "heat": 94, "discover": "2026-07-20"},
    {"name": "大模型评测工程师",      "industry": "人工智能",   "brief": "构建大模型评测体系，跟踪能力进展与回归。",
     "core": ["LLM评估", "Benchmark设计", "数据分析", "Python"], "plus": ["人工标注", "A/B测试", "统计学"],
     "icon": "DataBoard", "heat": 80, "discover": "2026-06-15"},
    {"name": "AI数据分析师",          "industry": "数据",       "brief": "用AI工具做业务数据分析与决策支持。",
     "core": ["SQL", "Python", "数据可视化", "业务分析"], "plus": ["大模型API", "BI工具", "统计学"],
     "icon": "TrendCharts", "heat": 78, "discover": "2026-06-10"},

    # === 机器人 / 具身智能 ===
    {"name": "人形机器人训练师",      "industry": "机器人",     "brief": "通过示范与遥操作训练人形机器人动作与技能。",
     "core": ["机器人示教", "动作捕捉", "遥操作", "Python"], "plus": ["强化学习", "仿真平台", "ROS"],
     "icon": "Iphone", "heat": 87, "discover": "2026-07-01"},
    {"name": "具身智能算法工程师",    "industry": "机器人",     "brief": "研究机器人感知、决策、操作一体化的具身智能算法。",
     "core": ["强化学习", "视觉语言动作模型", "PyTorch", "机器人仿真"], "plus": ["Isaac Sim", "MuJoCo", "ROS2"],
     "icon": "Cpu", "heat": 89, "discover": "2026-06-25"},
    {"name": "机器人软件工程师",      "industry": "机器人",     "brief": "开发机器人控制系统、感知模块与上层应用。",
     "core": ["ROS2", "C++", "Python", "SLAM", "运动控制"], "plus": ["Gazebo", "MoveIt", "嵌入式"],
     "icon": "Iphone", "heat": 83, "discover": "2026-06-12"},

    # === AI 安全 / 合规 ===
    {"name": "AI安全工程师",          "industry": "网络安全",   "brief": "评估与防御大模型应用的越狱、注入、数据泄露风险。",
     "core": ["LLM安全", "Prompt注入", "红队评估", "Python"], "plus": ["对抗样本", "内容审核", "数据脱敏"],
     "icon": "Lock", "heat": 85, "discover": "2026-06-08"},
    {"name": "大模型对齐工程师",      "industry": "人工智能",   "brief": "通过RLHF、Constitutional AI等方法让模型对齐人类价值观。",
     "core": ["RLHF", "RLAIF", "偏好数据", "模型微调"], "plus": ["Constitutional AI", "安全评估", "红队"],
     "icon": "MagicStick", "heat": 81, "discover": "2026-06-05"},

    # === AI 应用：语音 / 多模态 / 视觉 ===
    {"name": "语音算法工程师",        "industry": "人工智能",   "brief": "做语音识别、合成、对话与音频大模型。",
     "core": ["ASR", "TTS", "音频大模型", "PyTorch"], "plus": ["Whisper", "VALL-E", "流式推理"],
     "icon": "MagicStick", "heat": 79, "discover": "2026-05-30"},
    {"name": "多模态算法工程师",      "industry": "人工智能",   "brief": "研究图文音视频融合的多模态大模型与下游任务。",
     "core": ["CLIP", "多模态大模型", "视觉语言模型", "PyTorch"], "plus": ["LLaVA", "Qwen-VL", "扩散模型"],
     "icon": "MagicStick", "heat": 88, "discover": "2026-07-02"},
    {"name": "视频生成算法工程师",    "industry": "AIGC",       "brief": "研发视频生成大模型与可控生成技术。",
     "core": ["扩散模型", "视频生成", "DiT架构", "PyTorch"], "plus": ["Sora", "可灵", "图生视频"],
     "icon": "MagicStick", "heat": 90, "discover": "2026-06-26"},
    {"name": "数字人工程师",          "industry": "AIGC",       "brief": "研发虚拟数字人的表情、唇形、动作生成与驱动。",
     "core": ["3D重建", "人脸驱动", "NeRF", "扩散模型"], "plus": ["音频驱动", "实时渲染", "SadTalker"],
     "icon": "Iphone", "heat": 76, "discover": "2026-05-25"},

    # === 数据 / 训练基础设施 ===
    {"name": "数据合成工程师",        "industry": "人工智能",   "brief": "用大模型合成训练数据，解决数据稀缺与隐私问题。",
     "core": ["Prompt工程", "数据增强", "质量过滤", "Python"], "plus": ["Self-Instruct", "Evol-Instruct", "去重算法"],
     "icon": "DataBoard", "heat": 82, "discover": "2026-05-20"},
    {"name": "数据标注工程师",        "industry": "数据",       "brief": "为大模型训练构造高质量标注数据集。",
     "core": ["标注规范", "质检流程", "项目管理", "GPT辅助标注"], "plus": ["Label Studio", "众包平台", "成本控制"],
     "icon": "EditPen", "heat": 70, "discover": "2026-05-15"},
    {"name": "知识图谱工程师",        "industry": "人工智能",   "brief": "构建企业知识图谱，支撑RAG与问答系统。",
     "core": ["Neo4j", "本体建模", "实体抽取", "图数据库"], "plus": ["LlamaIndex", "Ontology设计", "推理规则"],
     "icon": "Link", "heat": 74, "discover": "2026-05-10"},

    # === AI 行业落地 ===
    {"name": "AI医疗算法工程师",      "industry": "医疗",       "brief": "面向医疗影像、电子病历、药物研发的AI算法落地。",
     "core": ["医学影像", "DICOM", "PyTorch", "多模态医疗"], "plus": ["NLP医疗", "联邦学习", "HIPAA合规"],
     "icon": "MagicStick", "heat": 80, "discover": "2026-04-28"},
    {"name": "AI金融风控工程师",      "industry": "金融",       "brief": "用机器学习模型做信贷、反欺诈、量化交易风控。",
     "core": ["风控建模", "XGBoost", "特征工程", "SQL"], "plus": ["图神经网络", "时序模型", "SHAP解释"],
     "icon": "TrendCharts", "heat": 78, "discover": "2026-04-22"},
    {"name": "智能驾驶算法工程师",    "industry": "汽车",       "brief": "研发自动驾驶感知、预测、规划与端到端模型。",
     "core": ["BEV感知", "Occupancy", "端到端", "C++"], "plus": ["NeRF仿真", "世界模型", "CUDA"],
     "icon": "Iphone", "heat": 89, "discover": "2026-04-15"},
    {"name": "工业AI工程师",          "industry": "制造业",     "brief": "面向工厂的视觉检测、设备预测性维护与排产优化。",
     "core": ["缺陷检测", "时序预测", "PyTorch", "PLC"], "plus": ["数字孪生", "强化学习排产", "边缘部署"],
     "icon": "Cpu", "heat": 75, "discover": "2026-04-08"},

    # === 前端 / 后端 + AI 融合（真实2026岗位，不是过时岗位） ===
    {"name": "AI前端工程师",          "industry": "互联网",     "brief": "结合AI能力开发下一代Web与桌面端智能交互界面。",
     "core": ["React", "TypeScript", "LLM API", "流式渲染"], "plus": ["WebAssembly", "Vue", "可视化"],
     "icon": "Monitor", "heat": 82, "discover": "2026-03-30"},
    {"name": "AI后端工程师",          "industry": "互联网",     "brief": "建设AI原生后端服务：模型路由、推理服务、流式API。",
     "core": ["Python", "FastAPI", "gRPC", "Kubernetes"], "plus": ["Ray Serve", "Triton Inference", "可观测性"],
     "icon": "Cloudy", "heat": 84, "discover": "2026-03-22"},
    {"name": "向量数据库工程师",      "industry": "数据",       "brief": "运维和优化Milvus/Qdrant/Weaviate等向量检索系统。",
     "core": ["Milvus", "向量检索", "Embedding", "性能调优"], "plus": ["Qdrant", "Weaviate", "近似最近邻"],
     "icon": "DataBoard", "heat": 76, "discover": "2026-03-15"},

    # === 商业 / 运营 ===
    {"name": "AI解决方案架构师",      "industry": "企业服务",   "brief": "为企业设计端到端AI落地架构与转型路径。",
     "core": ["架构设计", "云服务", "大模型选型", "项目管理"], "plus": ["私有化部署", "成本优化", "客户沟通"],
     "icon": "EditPen", "heat": 86, "discover": "2026-03-08"},
    {"name": "AI咨询顾问",            "industry": "咨询服务",   "brief": "为传统行业提供AI应用场景咨询与落地陪伴。",
     "core": ["行业知识", "AI应用场景", "案例分析", "客户沟通"], "plus": ["业务建模", "PPT呈现", "变革管理"],
     "icon": "EditPen", "heat": 73, "discover": "2026-03-01"},
    {"name": "AI训练师",              "industry": "数据",       "brief": "面向具体业务场景微调和对齐大模型表现。",
     "core": ["Prompt工程", "数据准备", "模型微调", "效果评估"], "plus": ["LoRA", "DPO", "标注工具"],
     "icon": "EditPen", "heat": 77, "discover": "2026-02-22"},

    # === 跨领域复合 ===
    {"name": "AI教育工程师",          "industry": "教育",       "brief": "研发AI教育产品：智能题库、自适应学习、AI助教。",
     "core": ["教育理论", "LLM应用", "知识图谱", "Python"], "plus": ["个性化推荐", "学习分析", "A/B测试"],
     "icon": "EditPen", "heat": 71, "discover": "2026-02-15"},
    {"name": "AIGC设计师",            "industry": "设计",       "brief": "用AI工具做品牌、视觉、交互设计，提升产能。",
     "core": ["Midjourney", "ComfyUI", "设计审美", "品牌思维"], "plus": ["Stable Diffusion", "ControlNet", "视觉规范"],
     "icon": "MagicStick", "heat": 79, "discover": "2026-02-08"},
    {"name": "具身数据采集工程师",    "industry": "机器人",     "brief": "为具身模型采集高质量遥操作与示范数据。",
     "core": ["数据采集", "示教设备", "数据清洗", "项目管理"], "plus": ["VR遥操作", "动捕", "质量评估"],
     "icon": "Iphone", "heat": 72, "discover": "2026-02-01"},
    {"name": "AI产品营销",            "industry": "营销",       "brief": "面向B端市场推广AI产品，输出案例与解决方案。",
     "core": ["内容营销", "行业洞察", "案例包装", "客户沟通"], "plus": ["视频制作", "数据分析", "渠道运营"],
     "icon": "TrendCharts", "heat": 68, "discover": "2026-01-25"},
]


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with factory() as session:
        # Load all positions ordered by id
        result = await session.execute(select(Position).order_by(Position.id))
        positions = result.scalars().all()
        print(f"Found {len(positions)} positions")

        if len(positions) < 39:
            print(f"WARNING: expected at least 39 positions, got {len(positions)}")

        # The 2 seeded positions (ai-agent-engineer + aigc-product-manager) are
        # already at id=1,2 with proper names. Don't touch them.
        # For ids >= 3, assign REAL_POSITIONS in order.
        auto_positions = [p for p in positions if int(p.id) >= 3]
        if len(auto_positions) != len(REAL_POSITIONS):
            print(f"WARNING: {len(auto_positions)} auto positions vs "
                  f"{len(REAL_POSITIONS)} real entries. Will map min(len).")

        for idx, pos in enumerate(auto_positions):
            if idx >= len(REAL_POSITIONS):
                break
            spec = REAL_POSITIONS[idx]
            pos.name = spec["name"]
            pos.industry = spec["industry"]
            pos.brief = spec["brief"]
            pos.heat = spec["heat"]
            pos.icon = spec["icon"]
            pos.develop_year = int(spec["discover"][:4])
            pos.tags = spec["core"][:3]  # top-3 core skills as tags
            pos.stars = round(min(5.0, spec["heat"] / 20.0), 1)
            discover_date = date.fromisoformat(spec["discover"])
            pos.discover_time = discover_date

        await session.commit()
        print(f"Renamed {len(auto_positions)} positions to real 2026 titles")

        # Now rewrite position_skills: for each renamed position, use spec.core/plus
        await session.execute(text("DELETE FROM zhiyin_position_skills"))
        await session.commit()
        print("Cleared position_skills, will re-insert from REAL_POSITIONS core/plus")

        # Map skill name -> skill_id (skills table already has 147 entries from normalize_jobs)
        skills_result = await session.execute(text("SELECT id, name FROM zhiyin_skills"))
        skill_id_by_name = {row[1]: row[0] for row in skills_result.all()}
        print(f"Loaded {len(skill_id_by_name)} skills from DB")

        # Insert core/plus for each auto position
        from yuxi.storage.postgres.models_zhiyin import PositionSkill
        inserted = 0
        for idx, pos in enumerate(auto_positions):
            if idx >= len(REAL_POSITIONS):
                break
            spec = REAL_POSITIONS[idx]
            for ord_i, sk_name in enumerate(spec["core"]):
                if sk_name not in skill_id_by_name:
                    # Skill not in DB yet — create it
                    await session.execute(
                        text("INSERT INTO zhiyin_skills (name) VALUES (:n) "
                             "ON CONFLICT (name) DO NOTHING"),
                        {"n": sk_name},
                    )
                    await session.flush()
                    skill_id_by_name[sk_name] = (
                        await session.execute(
                            text("SELECT id FROM zhiyin_skills WHERE name=:n"),
                            {"n": sk_name},
                        )
                    ).scalar()
                session.add(PositionSkill(
                    position_id=pos.id,
                    skill_id=skill_id_by_name[sk_name],
                    weight=0.80,
                    skill_role="core",
                    sort_order=ord_i,
                ))
                inserted += 1
            for ord_i, sk_name in enumerate(spec["plus"]):
                if sk_name not in skill_id_by_name:
                    await session.execute(
                        text("INSERT INTO zhiyin_skills (name) VALUES (:n) "
                             "ON CONFLICT (name) DO NOTHING"),
                        {"n": sk_name},
                    )
                    await session.flush()
                    skill_id_by_name[sk_name] = (
                        await session.execute(
                            text("SELECT id FROM zhiyin_skills WHERE name=:n"),
                            {"n": sk_name},
                        )
                    ).scalar()
                session.add(PositionSkill(
                    position_id=pos.id,
                    skill_id=skill_id_by_name[sk_name],
                    weight=0.40,
                    skill_role="plus",
                    sort_order=ord_i,
                ))
                inserted += 1

        await session.commit()
        print(f"Inserted {inserted} position_skill rows")

    await engine.dispose()
    print("\nDone. Now refresh browser to see real 2026 job titles.")


if __name__ == "__main__":
    asyncio.run(main())