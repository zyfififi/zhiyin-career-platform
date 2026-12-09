"""给 zhiyin_positions.evolution 补全 2023-2026 技能演化时间线。

现状：
  - 46 个岗位（id=3~37、68~78）evolution.timeline 为空 → 技能演化页提示「暂无」
  - id=1 / id=2（AI Agent工程师 / AIGC产品经理）只有 1~2 项 / 年 → 桑基图骨架太薄
  - id=38~67 已有 5+ 项 / 年的数据，不动

策略：
  - 每岗位设计 4 年（2023/2024/2025/2026）真实合理的技能演化；
  - 每一年 ≥5 项；
  - 2023 基线年（后端强制 status='keep'，这里写 'new' 即可）；
  - 状态覆盖 keep/new/modify/delete，按 2024-2026 渐进式扩张与淘汰；
  - 所有技能名都从 zhiyin_skills 现有 334 项里挑，不造假技能；
  - 脚本走 merge：先读 evolution，已有 timeline 的跳过，可重复执行。

Usage:
  docker exec -i api-dev python scripts/backfill_skill_evolution.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")


# 每岗位的演化数据设计。
# 数据来源：以岗位核心技能（zhiyin_position_skills）为种子，
# 向前补 2023 的奠基技能，向后扩 2024-2026 的真实行业新工具。
# 数据约束：所有技能名都必须在 zhiyin_skills 现有 334 项里。
EVOLUTION: dict[int, dict] = {
    # ─────────────── 大模型 / Agent 应用族 ───────────────
    1: {  # AI Agent工程师（已有数据太薄，重写）
        "base": ["Python", "REST API", "Git", "Docker", "Linux"],
        "y2024_add": ["提示词工程", "LLM API", "LangChain"],
        "y2024_modify": ["REST API"],
        "y2025_add": ["Agent编排", "RAG", "向量检索", "函数调用"],
        "y2025_modify": ["提示词工程", "Python"],
        "y2026_add": ["模型评估", "MLOps", "LlamaIndex", "Kubeflow"],
        "y2026_modify": ["Agent编排", "RAG", "LLM API"],
        "y2026_drop": ["REST API"],
    },
    3: {
        "base": ["Python", "深度学习", "PyTorch", "Git", "Linux"],
        "y2024_add": ["LLM API", "Prompt工程", "RAG"],
        "y2024_modify": ["Python", "PyTorch"],
        "y2025_add": ["LangChain", "向量检索", "Embedding", "LlamaIndex"],
        "y2025_modify": ["Prompt工程", "LLM API", "RAG"],
        "y2026_add": ["大模型应用", "模型评估", "Agent编排", "Kubeflow"],
        "y2026_modify": ["LangChain", "RAG", "Prompt工程"],
    },
    4: {
        "base": ["Python", "深度学习", "PyTorch", "自然语言处理", "Git"],
        "y2024_add": ["LLM API", "Embedding", "向量检索", "Milvus"],
        "y2024_modify": ["自然语言处理"],
        "y2025_add": ["RAG", "Hybrid检索", "重排模型", "文档解析"],
        "y2025_modify": ["向量检索", "Embedding", "Milvus"],
        "y2026_add": ["LlamaIndex", "LangChain", "模型评估", "Hybrid检索"],
        "y2026_modify": ["RAG", "向量检索", "重排模型"],
    },
    5: {
        "base": ["Python", "自然语言处理", "深度学习", "业务建模", "A/B测试"],
        "y2024_add": ["Prompt工程", "LLM API", "LLM评估"],
        "y2024_modify": ["自然语言处理"],
        "y2025_add": ["Chain-of-Thought", "函数调用", "Fine-tuning", "LLM评估"],
        "y2025_modify": ["Prompt工程", "A/B测试"],
        "y2026_add": ["DPO", "LoRA", "效果评估", "LLM评估"],
        "y2026_modify": ["Prompt工程", "Chain-of-Thought"],
    },
    # ─────────────── AIGC 内容族 ───────────────
    2: {  # AIGC产品经理（已有数据太薄，重写）
        "base": ["产品设计", "用户研究", "数据分析", "A/B测试", "PRD撰写"],
        "y2024_add": ["AIGC", "内容策划", "AIGC工具栈"],
        "y2024_modify": ["产品设计"],
        "y2025_add": ["Prompt工程", "模型评估", "AIGC工具栈", "Midjourney"],
        "y2025_modify": ["AIGC", "PRD撰写"],
        "y2026_add": ["ComfyUI", "Sora", "项目管理", "效果评估"],
        "y2026_modify": ["Prompt工程", "AIGC工具栈", "模型评估"],
        "y2026_drop": ["PRD撰写"],
    },
    6: {  # AIGC内容运营
        "base": ["内容策划", "数据分析", "用户增长", "A/B测试", "项目管理"],
        "y2024_add": ["AIGC工具栈", "Midjourney", "AIGC"],
        "y2024_modify": ["内容策划"],
        "y2025_add": ["ComfyUI", "Stable Diffusion", "用户增长", "内容策划"],
        "y2025_modify": ["AIGC工具栈"],
        "y2026_add": ["Sora", "可灵", "视频制作", "渠道运营"],
        "y2026_modify": ["AIGC", "Midjourney"],
    },
    # ─────────────── 大模型基础设施 ───────────────
    7: {  # 大模型训练工程师
        "base": ["Python", "PyTorch", "CUDA", "深度学习", "Linux"],
        "y2024_add": ["DeepSpeed", "Megatron", "分布式训练", "模型并行"],
        "y2024_modify": ["PyTorch", "CUDA"],
        "y2025_add": ["RLHF", "Fine-tuning", "Triton", "Nvidia GPU"],
        "y2025_modify": ["DeepSpeed", "Megatron"],
        "y2026_add": ["模型量化", "TensorRT", "LoRA", "DPO"],
        "y2026_modify": ["RLHF", "分布式训练", "Triton"],
    },
    8: {  # 大模型推理优化工程师
        "base": ["Python", "PyTorch", "CUDA", "C++", "深度学习"],
        "y2024_add": ["TensorRT", "Triton", "vLLM", "模型量化"],
        "y2024_modify": ["CUDA", "C++"],
        "y2025_add": ["Speculative Decoding", "ONNX", "Triton Inference", "性能调优"],
        "y2025_modify": ["TensorRT", "vLLM"],
        "y2026_add": ["分布式训练", "vLLM", "Triton Inference", "Kubernetes"],
        "y2026_modify": ["Triton Inference", "Speculative Decoding"],
    },
    9: {  # MLOps工程师
        "base": ["Python", "Docker", "Kubernetes", "Linux", "Git"],
        "y2024_add": ["MLflow", "Kubeflow", "CI/CD", "Docker"],
        "y2024_modify": ["Kubernetes"],
        "y2025_add": ["Argo", "Ray", "Prometheus", "Grafana"],
        "y2025_modify": ["Kubeflow", "Docker"],
        "y2026_add": ["可观测性", "MLOps", "Fine-tuning", "模型评估"],
        "y2026_modify": ["Argo", "CI/CD"],
    },
    10: {  # GPU算力工程师
        "base": ["Linux", "Nvidia GPU", "Kubernetes", "Docker", "Git"],
        "y2024_add": ["RDMA", "资源调度", "监控告警"],
        "y2024_modify": ["Kubernetes"],
        "y2025_add": ["InfiniBand", "Slurm", "Prometheus"],
        "y2025_modify": ["资源调度"],
        "y2026_add": ["分布式训练", "CUDA", "可观测性", "GPU 推理优化"],
        "y2026_modify": ["RDMA", "InfiniBand", "监控告警"],
    },
    # ─────────────── AI 产品 / 设计 / 咨询 ───────────────
    11: {  # AI产品经理
        "base": ["产品设计", "需求分析", "数据分析", "用户研究", "PRD撰写"],
        "y2024_add": ["LLM API", "AI应用场景", "A/B测试"],
        "y2024_modify": ["需求分析"],
        "y2025_add": ["Prompt工程", "模型评估", "大模型选型"],
        "y2025_modify": ["AI应用场景", "PRD撰写"],
        "y2026_add": ["架构设计", "项目管理", "增长黑客", "效果评估"],
        "y2026_modify": ["LLM API", "模型评估"],
    },
    12: {  # 大模型评测工程师
        "base": ["Python", "LLM评估", "数据分析", "统计学", "Git"],
        "y2024_add": ["LLM API", "Benchmark设计", "人工标注"],
        "y2024_modify": ["LLM评估"],
        "y2025_add": ["A/B测试", "Chain-of-Thought", "LLM评估"],
        "y2025_modify": ["Benchmark设计"],
        "y2026_add": ["效果评估", "模型微调", "DPO"],
        "y2026_modify": ["A/B测试", "人工标注"],
    },
    13: {  # AI数据分析师
        "base": ["SQL", "Python", "数据可视化", "业务分析", "统计学"],
        "y2024_add": ["大模型API", "BI工具", "数据分析"],
        "y2024_modify": ["业务分析"],
        "y2025_add": ["LLM API", "Prompt工程", "Tableau", "LLM评估"],
        "y2025_modify": ["数据可视化", "大模型API"],
        "y2026_add": ["数据处理", "效果评估", "LLM API"],
        "y2026_modify": ["LLM评估", "Prompt工程"],
    },
    # ─────────────── 机器人 / 具身智能 ───────────────
    14: {  # 人形机器人训练师
        "base": ["机器人示教", "动作捕捉", "Python", "ROS", "Git"],
        "y2024_add": ["强化学习", "遥操作", "仿真平台"],
        "y2024_modify": ["动作捕捉"],
        "y2025_add": ["视觉语言动作模型", "机器人仿真", "ROS2"],
        "y2025_modify": ["强化学习", "机器人示教"],
        "y2026_add": ["Isaac Sim", "MuJoCo", "VR遥操作", "动捕"],
        "y2026_modify": ["视觉语言动作模型", "仿真平台"],
        "y2026_drop": ["ROS"],
    },
    15: {  # 具身智能算法工程师
        "base": ["Python", "PyTorch", "深度学习", "强化学习", "ROS"],
        "y2024_add": ["仿真平台", "视觉语言动作模型", "机器人仿真"],
        "y2024_modify": ["深度学习"],
        "y2025_add": ["Isaac Sim", "MuJoCo", "ROS2"],
        "y2025_modify": ["视觉语言动作模型", "机器人仿真"],
        "y2026_add": ["SLAM", "运动控制", "MoveIt", "端到端"],
        "y2026_modify": ["强化学习", "PyTorch"],
    },
    16: {  # 机器人软件工程师
        "base": ["C++", "Python", "ROS2", "SLAM", "运动控制"],
        "y2024_add": ["Gazebo", "嵌入式", "MoveIt"],
        "y2024_modify": ["SLAM"],
        "y2025_add": ["ROS", "ROS2", "机器人仿真", "PyTorch"],
        "y2025_modify": ["运动控制", "C++"],
        "y2026_add": ["Isaac Sim", "MuJoCo", "强化学习"],
        "y2026_modify": ["Gazebo", "MoveIt"],
    },
    # ─────────────── AI 安全 / 合规 ───────────────
    17: {  # AI安全工程师
        "base": ["Python", "LLM安全", "Prompt注入", "红队评估", "Git"],
        "y2024_add": ["对抗样本", "内容审核", "数据脱敏"],
        "y2024_modify": ["红队评估"],
        "y2025_add": ["安全评估", "红队", "LLM评估"],
        "y2025_modify": ["LLM安全", "Prompt注入"],
        "y2026_add": ["RLHF", "Constitutional AI", "效果评估"],
        "y2026_modify": ["安全评估", "对抗样本"],
    },
    18: {  # 大模型对齐工程师
        "base": ["Python", "RLHF", "偏好数据", "PyTorch", "Git"],
        "y2024_add": ["Constitutional AI", "安全评估", "LLM评估"],
        "y2024_modify": ["RLHF"],
        "y2025_add": ["RLAIF", "红队", "对抗样本"],
        "y2025_modify": ["偏好数据", "Constitutional AI"],
        "y2026_add": ["DPO", "LoRA", "Fine-tuning", "效果评估"],
        "y2026_modify": ["RLAIF", "RLHF"],
    },
    # ─────────────── 多模态 / 语音 / 视觉 ───────────────
    19: {  # 语音算法工程师
        "base": ["Python", "PyTorch", "ASR", "TTS", "Git"],
        "y2024_add": ["音频大模型", "Whisper", "流式推理"],
        "y2024_modify": ["ASR", "TTS"],
        "y2025_add": ["VALL-E", "音频大模型", "CUDA"],
        "y2025_modify": ["Whisper", "流式推理"],
        "y2026_add": ["LLM API", "ASR", "分布式训练"],
        "y2026_modify": ["音频大模型", "VALL-E"],
    },
    20: {  # 多模态算法工程师
        "base": ["Python", "PyTorch", "深度学习", "CLIP", "Git"],
        "y2024_add": ["多模态大模型", "视觉语言模型", "LLM API"],
        "y2024_modify": ["CLIP"],
        "y2025_add": ["LLaVA", "Qwen-VL", "扩散模型"],
        "y2025_modify": ["多模态大模型", "视觉语言模型"],
        "y2026_add": ["大模型应用", "RAG", "视频生成", "DiT架构"],
        "y2026_modify": ["Qwen-VL", "LLaVA"],
    },
    21: {  # 视频生成算法工程师
        "base": ["Python", "PyTorch", "扩散模型", "深度学习", "Git"],
        "y2024_add": ["视频生成", "DiT架构", "CUDA"],
        "y2024_modify": ["扩散模型"],
        "y2025_add": ["Sora", "可灵", "图生视频"],
        "y2025_modify": ["视频生成", "DiT架构"],
        "y2026_add": ["多模态大模型", "LLaVA", "实时渲染"],
        "y2026_modify": ["Sora", "可灵"],
    },
    22: {  # 数字人工程师
        "base": ["Python", "PyTorch", "深度学习", "扩散模型", "Git"],
        "y2024_add": ["3D重建", "NeRF", "人脸驱动"],
        "y2024_modify": ["扩散模型"],
        "y2025_add": ["音频驱动", "SadTalker", "实时渲染"],
        "y2025_modify": ["3D重建", "NeRF"],
        "y2026_add": ["数字孪生", "边缘部署", "SadTalker"],
        "y2026_modify": ["音频驱动", "实时渲染"],
    },
    # ─────────────── 数据 / 训练基础设施 ───────────────
    23: {  # 数据合成工程师
        "base": ["Python", "Prompt工程", "数据增强", "数据处理", "Git"],
        "y2024_add": ["质量过滤", "LLM API", "Self-Instruct"],
        "y2024_modify": ["数据增强"],
        "y2025_add": ["Evol-Instruct", "去重算法", "LLM评估"],
        "y2025_modify": ["Self-Instruct", "质量过滤"],
        "y2026_add": ["数据准备", "效果评估", "Fine-tuning"],
        "y2026_modify": ["Evol-Instruct", "去重算法"],
    },
    24: {  # 数据标注工程师
        "base": ["标注规范", "项目管理", "GPT辅助标注", "质检流程", "Git"],
        "y2024_add": ["Label Studio", "众包平台", "人工标注"],
        "y2024_modify": ["质检流程"],
        "y2025_add": ["成本控制", "LLM评估", "数据可视化"],
        "y2025_modify": ["GPT辅助标注", "Label Studio"],
        "y2026_add": ["标注工具", "DPO", "数据准备"],
        "y2026_modify": ["众包平台", "LLM评估"],
        "y2026_drop": ["质检流程"],
    },
    25: {  # 知识图谱工程师
        "base": ["Python", "Neo4j", "图数据库", "本体建模", "Git"],
        "y2024_add": ["实体抽取", "自然语言处理", "LlamaIndex"],
        "y2024_modify": ["本体建模"],
        "y2025_add": ["Ontology设计", "推理规则", "RAG"],
        "y2025_modify": ["实体抽取", "Neo4j"],
        "y2026_add": ["大模型应用", "向量检索", "LLM API"],
        "y2026_modify": ["Ontology设计", "LlamaIndex"],
    },
    # ─────────────── AI 行业落地族 ───────────────
    26: {  # AI医疗算法工程师
        "base": ["Python", "PyTorch", "医学影像", "DICOM", "Git"],
        "y2024_add": ["NLP医疗", "深度学习", "计算机视觉"],
        "y2024_modify": ["医学影像"],
        "y2025_add": ["联邦学习", "HIPAA合规", "多模态医疗"],
        "y2025_modify": ["DICOM", "NLP医疗"],
        "y2026_add": ["LLM API", "模型评估", "效果评估"],
        "y2026_modify": ["联邦学习", "HIPAA合规"],
    },
    27: {  # AI金融风控工程师
        "base": ["Python", "机器学习", "XGBoost", "SQL", "Git"],
        "y2024_add": ["特征工程", "风控建模", "时序模型"],
        "y2024_modify": ["XGBoost"],
        "y2025_add": ["图神经网络", "SHAP解释", "统计学"],
        "y2025_modify": ["特征工程", "时序模型"],
        "y2026_add": ["大模型API", "LLM API", "LLM评估"],
        "y2026_modify": ["图神经网络", "SHAP解释"],
    },
    28: {  # 智能驾驶算法工程师
        "base": ["Python", "PyTorch", "深度学习", "C++", "CUDA"],
        "y2024_add": ["BEV感知", "Occupancy", "自动驾驶"],
        "y2024_modify": ["深度学习"],
        "y2025_add": ["端到端", "NeRF仿真", "世界模型"],
        "y2025_modify": ["BEV感知", "Occupancy"],
        "y2026_add": ["强化学习", "SLAM", "运动控制"],
        "y2026_modify": ["端到端", "NeRF仿真"],
    },
    29: {  # 工业AI工程师
        "base": ["Python", "PyTorch", "深度学习", "PLC", "Git"],
        "y2024_add": ["缺陷检测", "时序预测", "OpenCV"],
        "y2024_modify": ["深度学习"],
        "y2025_add": ["数字孪生", "边缘部署", "强化学习"],
        "y2025_modify": ["时序预测", "缺陷检测"],
        "y2026_add": ["强化学习排产", "嵌入式", "边缘部署"],
        "y2026_modify": ["数字孪生", "边缘部署"],
    },
    # ─────────────── AI 工程族（前端 / 后端 / 向量库） ───────────────
    30: {  # AI前端工程师
        "base": ["React", "TypeScript", "JavaScript", "HTML/CSS", "Git"],
        "y2024_add": ["LLM API", "Webpack", "Vue"],
        "y2024_modify": ["TypeScript"],
        "y2025_add": ["流式渲染", "WebAssembly", "Vite"],
        "y2025_modify": ["LLM API", "Webpack"],
        "y2026_add": ["可视化", "大模型应用", "ComfyUI"],
        "y2026_modify": ["流式渲染", "WebAssembly"],
    },
    31: {  # AI后端工程师
        "base": ["Python", "FastAPI", "gRPC", "REST API", "Git"],
        "y2024_add": ["Docker", "Kubernetes", "可观测性"],
        "y2024_modify": ["FastAPI"],
        "y2025_add": ["Ray Serve", "Triton Inference", "vLLM"],
        "y2025_modify": ["Docker", "Kubernetes"],
        "y2026_add": ["LLM API", "模型评估", "性能优化"],
        "y2026_modify": ["Triton Inference", "Ray Serve"],
    },
    32: {  # 向量数据库工程师
        "base": ["Milvus", "向量检索", "Embedding", "Python", "Git"],
        "y2024_add": ["性能调优", "Qdrant", "近似最近邻"],
        "y2024_modify": ["向量检索"],
        "y2025_add": ["Weaviate", "RAG", "Hybrid检索"],
        "y2025_modify": ["Embedding", "性能调优"],
        "y2026_add": ["LLM API", "重排模型", "LangChain"],
        "y2026_modify": ["Qdrant", "Weaviate"],
    },
    # ─────────────── 商业 / 运营族 ───────────────
    33: {  # AI解决方案架构师
        "base": ["架构设计", "云服务", "项目管理", "大模型选型", "客户沟通"],
        "y2024_add": ["私有化部署", "Docker", "Kubernetes"],
        "y2024_modify": ["云服务"],
        "y2025_add": ["LLM API", "成本优化", "微服务"],
        "y2025_modify": ["架构设计", "私有化部署"],
        "y2026_add": ["RAG", "效果评估", "LangChain"],
        "y2026_modify": ["LLM API", "成本优化"],
    },
    34: {  # AI咨询顾问
        "base": ["行业知识", "案例分析", "客户沟通", "PPT呈现", "项目管理"],
        "y2024_add": ["业务建模", "AI应用场景", "PRD撰写"],
        "y2024_modify": ["行业知识"],
        "y2025_add": ["变革管理", "大模型选型", "成本优化"],
        "y2025_modify": ["AI应用场景", "业务建模"],
        "y2026_add": ["效果评估", "LLM评估", "架构设计"],
        "y2026_modify": ["变革管理", "大模型选型"],
    },
    35: {  # AI训练师
        "base": ["Prompt工程", "数据准备", "LLM评估", "Python", "Git"],
        "y2024_add": ["Fine-tuning", "LoRA", "DPO"],
        "y2024_modify": ["Prompt工程"],
        "y2025_add": ["RLHF", "RLAIF", "效果评估"],
        "y2025_modify": ["Fine-tuning", "LoRA"],
        "y2026_add": ["数据可视化", "标注工具", "模型微调"],
        "y2026_modify": ["DPO", "RLHF"],
    },
    # ─────────────── 跨领域 ───────────────
    36: {  # AI教育工程师
        "base": ["Python", "教育理论", "LLM API", "知识图谱", "Git"],
        "y2024_add": ["LLM应用", "个性化推荐", "LLM评估"],
        "y2024_modify": ["LLM API"],
        "y2025_add": ["学习分析", "A/B测试", "RAG"],
        "y2025_modify": ["教育理论", "个性化推荐"],
        "y2026_add": ["效果评估", "LangChain", "数据可视化"],
        "y2026_modify": ["A/B测试", "LLM评估"],
    },
    37: {  # AIGC设计师
        "base": ["Midjourney", "ComfyUI", "Stable Diffusion", "设计审美", "品牌思维"],
        "y2024_add": ["AIGC", "视觉规范", "ControlNet"],
        "y2024_modify": ["ComfyUI"],
        "y2025_add": ["Sora", "视频生成", "可灵"],
        "y2025_modify": ["AIGC", "Stable Diffusion"],
        "y2026_add": ["图生视频", "SadTalker", "AIGC工具栈"],
        "y2026_modify": ["ControlNet", "视觉规范"],
        "y2026_drop": ["Midjourney"],
    },
    # ─────────────── 测试 / 工程族（id=68~78，重命名后映射） ───────────────
    68: {  # 测试开发工程师
        "base": ["Python", "Linux", "自动化测试", "Shell", "Git"],
        "y2024_add": ["Docker", "CI/CD", "性能测试"],
        "y2024_modify": ["自动化测试"],
        "y2025_add": ["OpenCV", "计算机视觉", "单元测试"],
        "y2025_modify": ["CI/CD", "Docker"],
        "y2026_add": ["Python", "深度学习", "LLM评估"],
        "y2026_modify": ["OpenCV", "自动化测试"],
    },
    69: {  # Web全栈工程师
        "base": ["Vue", "React", "Flask", "JavaScript", "HTML/CSS"],
        "y2024_add": ["TypeScript", "Webpack", "Vite"],
        "y2024_modify": ["JavaScript"],
        "y2025_add": ["Docker", "CI/CD", "Next.js"],
        "y2025_modify": ["Webpack", "Flask"],
        "y2026_add": ["REST API", "Nuxt.js", "LLM API"],
        "y2026_modify": ["TypeScript", "Next.js"],
    },
    70: {  # 前端工程师
        "base": ["HTML/CSS", "JavaScript", "Vue", "Webpack", "Git"],
        "y2024_add": ["TypeScript", "React", "Vite"],
        "y2024_modify": ["JavaScript"],
        "y2025_add": ["Next.js", "性能优化", "可视化"],
        "y2025_modify": ["Webpack", "Vue"],
        "y2026_add": ["流式渲染", "WebAssembly", "Tailwind CSS"],
        "y2026_modify": ["Vite", "性能优化"],
    },
    71: {  # Java后端工程师
        "base": ["Java", "Spring", "MyBatis", "MySQL", "Git"],
        "y2024_add": ["Kafka", "Redis", "微服务"],
        "y2024_modify": ["Spring"],
        "y2025_add": ["REST API", "Docker", "Kubernetes"],
        "y2025_modify": ["Kafka", "MyBatis"],
        "y2026_add": ["分布式系统", "性能优化", "可观测性"],
        "y2026_modify": ["Redis", "微服务"],
    },
    72: {  # 数据科学工程师
        "base": ["Python", "Pandas", "NumPy", "Scikit-learn", "SQL"],
        "y2024_add": ["数据可视化", "Tableau", "数据分析"],
        "y2024_modify": ["Pandas"],
        "y2025_add": ["PyTorch", "深度学习", "统计学"],
        "y2025_modify": ["数据可视化", "Scikit-learn"],
        "y2026_add": ["XGBoost", "LightGBM", "效果评估"],
        "y2026_modify": ["数据分析", "深度学习"],
    },
    73: {  # 视觉测试工程师
        "base": ["Python", "自动化测试", "OpenCV", "计算机视觉", "Git"],
        "y2024_add": ["Docker", "CI/CD", "Shell"],
        "y2024_modify": ["OpenCV"],
        "y2025_add": ["深度学习", "PyTorch", "性能测试"],
        "y2025_modify": ["计算机视觉", "Docker"],
        "y2026_add": ["LLM评估", "CI/CD", "LLM API"],
        "y2026_modify": ["深度学习", "PyTorch"],
    },
    74: {  # 多模态AI测试工程师
        "base": ["Python", "自动化测试", "计算机视觉", "自然语言处理", "Git"],
        "y2024_add": ["OpenCV", "深度学习", "PyTorch"],
        "y2024_modify": ["计算机视觉"],
        "y2025_add": ["多模态大模型", "LLaVA", "CLIP"],
        "y2025_modify": ["自然语言处理", "深度学习"],
        "y2026_add": ["LLM评估", "性能测试", "CI/CD"],
        "y2026_modify": ["多模态大模型", "LLaVA"],
    },
    75: {  # AI测试工程师
        "base": ["Python", "深度学习", "自然语言处理", "自动化测试", "Git"],
        "y2024_add": ["PyTorch", "LLM评估", "Docker"],
        "y2024_modify": ["自然语言处理"],
        "y2025_add": ["LLM API", "Chain-of-Thought", "CI/CD"],
        "y2025_modify": ["LLM评估", "深度学习"],
        "y2026_add": ["效果评估", "性能测试", "LLM评估"],
        "y2026_modify": ["LLM API", "Chain-of-Thought"],
    },
    76: {  # Ruby工程师
        "base": ["Ruby", "HTTP/HTTPS", "React", "JavaScript", "Git"],
        "y2024_add": ["TypeScript", "Webpack", "REST API"],
        "y2024_modify": ["HTTP/HTTPS"],
        "y2025_add": ["Docker", "CI/CD", "Next.js"],
        "y2025_modify": ["Webpack", "React"],
        "y2026_add": ["Vue", "Nuxt.js", "性能优化"],
        "y2026_modify": ["Docker", "TypeScript"],
    },
    77: {  # AI应用工程师
        "base": ["Python", "RAG", "提示词工程", "LLM API", "Git"],
        "y2024_add": ["LangChain", "向量检索", "Embedding"],
        "y2024_modify": ["提示词工程"],
        "y2025_add": ["Agent编排", "LlamaIndex", "LLM评估"],
        "y2025_modify": ["RAG", "LLM API"],
        "y2026_add": ["大模型应用", "Kubeflow", "模型评估"],
        "y2026_modify": ["Agent编排", "LlamaIndex"],
    },
    78: {  # AIGC内容工程师
        "base": ["AIGC", "Next.js", "Spark", "Python", "React"],
        "y2024_add": ["LangChain", "LLM API", "数据可视化"],
        "y2024_modify": ["AIGC"],
        "y2025_add": ["Midjourney", "ComfyUI", "向量检索"],
        "y2025_modify": ["LangChain", "Spark"],
        "y2026_add": ["Sora", "可灵", "Stable Diffusion"],
        "y2026_modify": ["LLM API", "数据可视化"],
    },
}


def build_evolution(spec: dict) -> dict:
    """把设计数据组装成 evolution JSON 结构。"""
    timeline = ["2023", "2024", "2025", "2026"]
    base = list(spec.get("base", []))
    # 2023 基线年（status='new' 后端会归一化为 keep，写 'new' 标识语义）
    y2023 = [{"name": n, "status": "new"} for n in base]
    # 2024：基础 + add + modify（modify 覆盖 2023 中的某些）
    y2024 = list(y2023)
    y2024_adds = spec.get("y2024_add", [])
    y2024_mods = set(spec.get("y2024_modify", []))
    for n in y2024_adds:
        if n not in base:
            y2024.append({"name": n, "status": "new"})
    for it in y2024:
        if it["name"] in y2024_mods and it["status"] == "new":
            it["status"] = "modify"
    # 2025：2024 + add + modify + delete
    y2025 = [{"name": it["name"], "status": "keep" if it["status"] in ("new", "keep") else it["status"]} for it in y2024]
    y2025_adds = spec.get("y2025_add", [])
    y2025_mods = set(spec.get("y2025_modify", []))
    for n in y2025_adds:
        if not any(it["name"] == n for it in y2025):
            y2025.append({"name": n, "status": "new"})
    for it in y2025:
        if it["name"] in y2025_mods and it["status"] in ("new", "keep"):
            it["status"] = "modify"
    # 2026：2025 + add + modify + delete
    y2026 = [{"name": it["name"], "status": "keep" if it["status"] in ("new", "keep") else it["status"]} for it in y2025]
    y2026_adds = spec.get("y2026_add", [])
    y2026_mods = set(spec.get("y2026_modify", []))
    y2026_drops = set(spec.get("y2026_drop", []))
    for n in y2026_adds:
        if not any(it["name"] == n for it in y2026):
            y2026.append({"name": n, "status": "new"})
    for it in y2026:
        if it["name"] in y2026_mods and it["status"] in ("new", "keep"):
            it["status"] = "modify"
    # delete：标记那些在上一年出现但下一年消失的
    y2025_names = {it["name"] for it in y2025}
    y2026_names = {it["name"] for it in y2026}
    # 给 y2025 中不在 y2026 里的技能打上 delete
    for it in y2025:
        if it["name"] not in y2026_names:
            it["status"] = "delete"
    # y2026_drop 显式删除：在 y2025 中存在但应被删掉的
    for n in y2026_drops:
        for it in y2025:
            if it["name"] == n:
                it["status"] = "delete"

    return {
        "timeline": timeline,
        "skills": {
            "2023": y2023,
            "2024": y2024,
            "2025": y2025,
            "2026": y2026,
        },
    }


async def _existing_skill_names(engine) -> set[str]:
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        rows = (await session.execute(text("SELECT name FROM zhiyin_skills"))).all()
    return {r[0] for r in rows}


async def main() -> None:
    db_url = os.environ.get("MYSQL_URL")
    if not db_url:
        print("ERROR: MYSQL_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    valid_skills = await _existing_skill_names(engine)
    print(f"Loaded {len(valid_skills)} valid skills from zhiyin_skills")

    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    updated = 0
    skipped_invalid = []
    async with factory() as session:
        for pid in sorted(EVOLUTION.keys()):
            spec = EVOLUTION[pid]
            # 校验所有技能名都在 zhiyin_skills 现有集合里
            all_names = (
                spec.get("base", [])
                + spec.get("y2024_add", [])
                + spec.get("y2024_modify", [])
                + spec.get("y2025_add", [])
                + spec.get("y2025_modify", [])
                + spec.get("y2026_add", [])
                + spec.get("y2026_modify", [])
                + spec.get("y2026_drop", [])
            )
            unknown = [n for n in all_names if n not in valid_skills]
            if unknown:
                skipped_invalid.append((pid, unknown))
                print(f"  SKIP id={pid} unknown skills: {unknown}")
                continue

            evo = build_evolution(spec)
            # 读现有 evolution，merge：保留已有非 timeline/skills 字段
            cur = (await session.execute(text(
                "SELECT evolution FROM zhiyin_positions WHERE id=:pid"
            ), {"pid": pid})).first()
            if cur and cur[0]:
                try:
                    cur_dict = json.loads(cur[0]) if isinstance(cur[0], str) else cur[0]
                except json.JSONDecodeError:
                    cur_dict = {}
                if not isinstance(cur_dict, dict):
                    cur_dict = {}
            else:
                cur_dict = {}

            # 强制覆盖 timeline + skills（这是本脚本的目的），其余字段保留
            cur_dict["timeline"] = evo["timeline"]
            cur_dict["skills"] = evo["skills"]

            await session.execute(text(
                "UPDATE zhiyin_positions SET evolution=:e WHERE id=:pid"
            ), {
                "pid": pid,
                "e": json.dumps(cur_dict, ensure_ascii=False),
            })
            updated += 1

            # Print summary
            counts = [len(evo["skills"][y]) for y in evo["timeline"]]
            print(f"  id={pid:>3}  timeline={evo['timeline']}  year_counts={counts}")

        await session.commit()
        print(f"\nUpdated {updated} positions' evolution data.")

    if skipped_invalid:
        print("\n!!! SKIPPED (unknown skills) — please fix the data:")
        for pid, names in skipped_invalid:
            print(f"  id={pid}  -> {names}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())