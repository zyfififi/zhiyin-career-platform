# -*- coding: utf-8 -*-
"""为首页「学习资源库」补充符合 2026 AI 主题的假数据。

背景：zhiyin_learning_resources 仅 3 条（课程1/视频1/资料1），案例/试题为 0，
首页学习资源库的 5 个统计数 + 环形图看起来空。本脚本按分类补齐一批资源，
只插入 title 尚不存在的记录（幂等）。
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

# (title, category, level, provider, duration, description, skills)
RESOURCES = [
    # ---- 视频 ----
    ("AI Agent 从零到一：多智能体编排实战", "视频", "初级", "B站", "45分钟", "以招聘场景为例讲解多智能体协作、任务拆解与工具调用，含代码演示。", "Agent、多智能体编排"),
    ("大模型 RAG 检索增强生成原理与落地", "视频", "中级", "慕课网", "60分钟", "讲解 RAG 的检索、重排、生成全链路，结合向量库给出工程化落地步骤。", "RAG、向量检索"),
    ("Prompt 工程进阶：让模型输出更稳定", "视频", "初级", "知乎课堂", "40分钟", "覆盖提示词结构、少样本示例、输出约束与评测回退等实用技巧。", "Prompt、上下文管理"),
    ("向量数据库选型与性能调优", "视频", "高级", "InfoQ", "50分钟", "对比主流向量库的索引策略、召回率与吞吐，给出大规模场景调优建议。", "向量库、性能优化"),
    ("数字人技术：NeRF 与实时渲染", "视频", "高级", "腾讯课堂", "55分钟", "介绍数字人建模、NeRF 渲染、动作驱动与实时交互的工程实现。", "数字人、NeRF"),
    # ---- 课程 ----
    ("大模型应用开发工程师训练营", "课程", "中级", "极客时间", "12课时", "从模型调用、函数调用到智能体编排，系统培养大模型应用开发能力。", "LangChain、Agent"),
    ("RAG 知识库工程从入门到精通", "课程", "中级", "51CTO", "20课时", "覆盖文档解析、分块、向量化、混合检索与评测，交付可上线的知识库系统。", "RAG、知识库"),
    ("LangGraph 智能体开发实战", "课程", "高级", "拉勾教育", "16课时", "深入 LangGraph 状态机、条件边与子图，构建可维护的生产级智能体。", "LangGraph、Agent"),
    ("AI 产品经理能力进阶", "课程", "初级", "三节课", "10课时", "面向 AI 产品的需求拆解、指标设计与落地复盘，含真实案例拆解。", "产品设计、指标"),
    ("MLOps 模型部署与推理优化", "课程", "高级", "华为云学堂", "18课时", "讲解模型打包、服务化、量化与弹性伸缩，降低推理成本。", "MLOps、推理优化"),
    ("AI 安全与红队评估基础", "课程", "中级", "安全客", "8课时", "覆盖注入攻击、越权利用与红队评测流程，建立 AI 安全基线。", "安全、红队"),
    # ---- 资料 ----
    ("2026 大模型行业落地白皮书", "资料", "中级", "信通院", "80页", "梳理金融、医疗、制造等行业的落地路径、挑战与最佳实践。", "行业落地"),
    ("RAG 系统架构设计指南", "资料", "高级", "开源社区", "60页", "给出高可用 RAG 系统的分层架构、缓存与回退设计，附架构图。", "RAG、架构"),
    ("智能体评测体系与回归测试规范", "资料", "高级", "行业标准", "40页", "定义任务集、指标口径与回归门槛，规范智能体上线质量。", "评测、回归"),
    ("AI 岗位技能图谱 2026", "资料", "初级", "职引未来", "30页", "按岗位聚类呈现 2026 主流 AI 岗位的技能构成与演化方向。", "技能图谱"),
    ("多模态大模型应用开发手册", "资料", "中级", "企业官网", "70页", "覆盖图文、语音、视频等多模态输入的接入与工程实践。", "多模态"),
    # ---- 案例 ----
    ("金融风控：反欺诈实时识别实战案例", "案例", "高级", "企业官网", "1个", "展示实时反欺诈链路从特征、模型到决策引擎的完整落地过程。", "金融、风控"),
    ("医疗影像 AI 辅助诊断落地案例", "案例", "高级", "行业报告", "1个", "影像标注、模型训练到临床辅助决策的医院落地复盘。", "医疗、影像"),
    ("电商智能客服 Agent 上线复盘", "案例", "中级", "行业报告", "1个", "客服 Agent 的意图识别、工单闭环与业务指标提升的复盘。", "电商、客服"),
    # ---- 试题 ----
    ("RAG 工程师技能测评（30题）", "试题", "中级", "职引未来", "30题", "覆盖检索、重排、评估与工程实践的客观题与场景题。", "RAG、测评"),
    ("Prompt 工程基础测试（20题）", "试题", "初级", "职引未来", "20题", "考察提示词结构、上下文管理与常见陷阱。", "Prompt、测评"),
    ("AI Agent 架构设计模拟题（25题）", "试题", "高级", "职引未来", "25题", "模拟智能体系统设计、多智能体协作与失败恢复的场景题。", "Agent、架构"),
]


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    async with eng.connect() as conn:
        existing = set(row[0] for row in (await conn.execute(text("SELECT title FROM zhiyin_learning_resources"))).all())
    inserted = 0
    async with eng.begin() as conn:
        for title, category, level, provider, duration, desc, skills in RESOURCES:
            if title in existing:
                continue
            await conn.execute(
                text(
                    "INSERT INTO zhiyin_learning_resources "
                    "(title, category, level, provider, duration, description, url, skills, created_at, updated_at) "
                    "VALUES (:t, :c, :l, :p, :du, :de, '', :sk, NOW(), NOW())"
                ),
                {'t': title, 'c': category, 'l': level, 'p': provider, 'du': duration, 'de': desc, 'sk': json.dumps([s for s in skills.split('、') if s])},
            )
            inserted += 1
    print(f'共新增 {inserted} 条学习资源（已存在 {len(RESOURCES) - inserted} 条跳过）')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
