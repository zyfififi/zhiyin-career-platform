# -*- coding: utf-8 -*-
"""学习资源中心表结构迁移 + 数据补种（幂等）。

背景：学习资源推荐页重构为「学习资源中心」，课程需支持分类（大数据/人工智能/后端/
前端开发/移动开发/运维/云计算/软件测试/物联网嵌入式）、能力分级（新手入门/初级/中级/高级）、
综合/最新/最热排序、课程卡片封面与星级评分，以及课程详情页外链跳转与刷题标记。

本脚本只允许改动云端 MySQL 的 zhiyin_learning_resources 一张表：
1. 新增列：course_category / rating / heat / cover / source_platform / quiz_available
2. level 值统一重映射为 新手入门/初级/中级/高级
3. 存量行按 title 补 course_category/rating/heat/source_platform/quiz_available
   （category 列语义冻结：资料/案例/试题行 course_category 置 NULL，不影响仪表盘 5 槽统计）
4. 补充覆盖 9 个分类的新课程（title 已存在则跳过）
"""
import asyncio
import json
import os

os.environ.setdefault('MYSQL_URL', 'mysql+aiomysql://user:password@db-host:3306/test')
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

# (title, category, level, provider, duration, description, skills, course_category, rating, heat, source_platform, quiz_available)
NEW_COURSES = [
    # ---- 大数据 ----
    ("Python 数据分析与 Pandas 入门", "课程", "新手入门", "B站", "8课时", "从零掌握 Pandas/NumPy/Matplotlib，完成数据清洗与可视化分析。", ["Python", "Pandas", "NumPy"], "大数据", 4.6, 15600, "B站", 1),
    ("SQL 数据分析与取数实战", "课程", "初级", "慕课网", "12课时", "掌握多表关联、窗口函数与业务报表取数能力。", ["SQL", "数据分析"], "大数据", 4.7, 13800, "慕课网", 1),
    ("Spark 大数据处理引擎精讲", "课程", "中级", "51CTO", "18课时", "深入 RDD/DataFrame 与集群调优，构建离线与实时处理能力。", ["Spark", "大数据"], "大数据", 4.5, 10200, "51CTO", 0),
    ("Flink 实时计算与湖仓一体实战", "课程", "高级", "极客时间", "20课时", "流批一体架构、状态管理与实时数仓建设实战。", ["Flink", "实时计算", "数据仓库"], "大数据", 4.7, 8900, "极客时间", 1),
    ("数据仓库与建模方法论", "视频", "中级", "知乎课堂", "15课时", "维度建模、数仓分层设计与指标体系落地。", ["数据仓库", "维度建模"], "大数据", 4.4, 7600, "知乎课堂", 0),
    # ---- 人工智能 ----
    ("机器学习入门与实战", "课程", "初级", "慕课网", "20课时", "经典机器学习算法与 sklearn 工程实践。", ["机器学习", "sklearn"], "人工智能", 4.6, 14300, "慕课网", 1),
    ("LangChain + RAG 应用开发实战", "课程", "中级", "慕课网", "16课时", "用 LangChain 搭建检索增强生成应用并落地上线。", ["LangChain", "RAG"], "人工智能", 4.8, 21300, "慕课网", 1),
    ("大模型 Agent 应用开发实战", "课程", "中级", "极客时间", "18课时", "Agent 规划、工具调用与记忆机制，构建多智能体应用。", ["Agent", "工具调用"], "人工智能", 4.8, 16700, "极客时间", 1),
    ("大模型微调与 LoRA 实战", "课程", "高级", "极客时间", "14课时", "PEFT 微调、LoRA 与推理部署全流程。", ["大模型", "微调", "LoRA"], "人工智能", 4.7, 12400, "极客时间", 1),
    ("Prompt 工程高级技巧", "视频", "初级", "B站", "9课时", "结构化提示词、少样本与输出评测方法。", ["Prompt", "上下文管理"], "人工智能", 4.5, 18900, "B站", 1),
    ("计算机视觉入门到实战", "课程", "初级", "华为云学堂", "20课时", "CNN、目标检测与图像分类工程实战。", ["计算机视觉", "CNN"], "人工智能", 4.4, 9800, "华为云学堂", 0),
    # ---- 后端 ----
    ("Java 核心基础与进阶", "课程", "新手入门", "慕课网", "24课时", "面向对象、集合、并发与 JVM 入门。", ["Java"], "后端", 4.6, 17200, "慕课网", 1),
    ("Node.js 服务端开发入门", "课程", "新手入门", "B站", "14课时", "Express/NestJS 快速搭建服务端应用。", ["Node.js", "JavaScript"], "后端", 4.4, 8100, "B站", 0),
    ("Python 后端与 FastAPI 实战", "课程", "初级", "知乎课堂", "15课时", "从零构建可扩展的 FastAPI 服务。", ["Python", "FastAPI"], "后端", 4.5, 9600, "知乎课堂", 1),
    ("Spring Boot 微服务架构实战", "课程", "中级", "慕课网", "28课时", "REST、安全、配置中心与微服务治理。", ["Spring Boot", "Java", "微服务"], "后端", 4.6, 12400, "慕课网", 0),
    ("Go 语言高性能后端开发", "课程", "中级", "极客时间", "18课时", "并发模型、网络编程与高可用服务。", ["Go", "高并发"], "后端", 4.7, 10800, "极客时间", 1),
    ("分布式系统设计原理", "视频", "高级", "InfoQ", "12课时", "一致性、分片与容灾架构设计。", ["分布式", "架构"], "后端", 4.6, 7200, "InfoQ", 0),
    # ---- 前端开发 ----
    ("HTML/CSS/JavaScript 基础", "课程", "新手入门", "B站", "20课时", "前端三件套基础与页面布局实战。", ["HTML", "CSS", "JavaScript"], "前端开发", 4.7, 19800, "B站", 1),
    ("CSS 进阶与动画实战", "视频", "初级", "B站", "8课时", "现代 CSS、Flex/Grid 布局与动效。", ["CSS", "动效"], "前端开发", 4.5, 11600, "B站", 1),
    ("Vue3 + TypeScript 企业级开发", "课程", "中级", "慕课网", "22课时", "组合式 API、状态管理与前端工程化。", ["Vue3", "TypeScript"], "前端开发", 4.8, 18300, "慕课网", 1),
    ("React 18 实战与性能优化", "课程", "中级", "极客时间", "20课时", "Hooks、数据流与渲染性能优化。", ["React", "JavaScript"], "前端开发", 4.6, 12700, "极客时间", 0),
    ("Webpack/Vite 构建工具精讲", "视频", "高级", "慕课网", "10课时", "构建原理、分包与产物优化。", ["Vite", "Webpack"], "前端开发", 4.5, 6800, "慕课网", 0),
    ("移动端 H5 与小程序开发", "课程", "初级", "腾讯课堂", "16课时", "响应式布局与小程序框架开发。", ["小程序", "H5"], "前端开发", 4.4, 9300, "腾讯课堂", 0),
    # ---- 移动开发 ----
    ("iOS/Swift 应用开发入门", "课程", "新手入门", "慕课网", "18课时", "SwiftUI 与 iOS 应用基础。", ["Swift", "iOS"], "移动开发", 4.4, 8200, "慕课网", 0),
    ("React Native 混合开发进阶", "视频", "初级", "B站", "12课时", "原生桥接、热更新与性能优化。", ["React Native"], "移动开发", 4.3, 6500, "B站", 0),
    ("Android/Kotlin 移动端开发", "课程", "中级", "腾讯课堂", "24课时", "四大组件、协程与 Jetpack 实战。", ["Kotlin", "Android"], "移动开发", 4.5, 9700, "腾讯课堂", 0),
    ("Flutter 跨平台开发实战", "课程", "中级", "极客时间", "20课时", "Widget、状态管理与打包发布。", ["Flutter", "Dart"], "移动开发", 4.6, 11400, "极客时间", 1),
    ("鸿蒙应用开发与生态入门", "课程", "初级", "华为云学堂", "16课时", "ArkTS 与 HarmonyOS 应用开发。", ["鸿蒙", "ArkTS"], "移动开发", 4.5, 8900, "华为云学堂", 1),
    # ---- 运维 ----
    ("Linux 系统管理与运维", "课程", "新手入门", "51CTO", "20课时", "Shell、权限与常用服务管理。", ["Linux", "Shell"], "运维", 4.6, 13900, "51CTO", 1),
    ("Docker 容器化部署实战", "课程", "初级", "B站", "12课时", "镜像、Compose 与 CI/CD 集成。", ["Docker", "CI/CD"], "运维", 4.6, 15200, "B站", 1),
    ("数据库运维与调优", "课程", "中级", "慕课网", "16课时", "MySQL 主从、备份与慢查询优化。", ["MySQL", "数据库", "调优"], "运维", 4.5, 9200, "慕课网", 0),
    ("监控告警体系与可观测性", "视频", "中级", "InfoQ", "14课时", "Prometheus/Grafana 与链路追踪。", ["Prometheus", "监控", "可观测性"], "运维", 4.5, 7300, "InfoQ", 0),
    ("Kubernetes 集群运维与故障排查", "课程", "高级", "51CTO", "24课时", "Pod 调度、存储、网络与故障排查。", ["Kubernetes", "Docker"], "运维", 4.7, 8600, "51CTO", 1),
    # ---- 云计算 ----
    ("云计算基础与虚拟化入门", "课程", "新手入门", "阿里云学堂", "14课时", "IaaS/PaaS 与虚拟化原理。", ["云计算", "虚拟化"], "云计算", 4.4, 10500, "阿里云学堂", 0),
    ("公有云容器与 Serverless 实践", "课程", "中级", "华为云学堂", "16课时", "云容器、Serverless 与云原生实践。", ["Serverless", "云原生"], "云计算", 4.5, 8300, "华为云学堂", 0),
    ("多云与 FinOps 成本优化", "视频", "高级", "InfoQ", "10课时", "成本归因、预留实例与优化策略。", ["FinOps", "云成本"], "云计算", 4.4, 5900, "InfoQ", 0),
    ("阿里云架构师认证备考", "课程", "高级", "阿里云学堂", "20课时", "高可用架构设计与认证考点精讲。", ["云计算", "云架构"], "云计算", 4.6, 7400, "阿里云学堂", 1),
    # ---- 软件测试 ----
    ("软件测试基础与用例设计", "课程", "新手入门", "拉勾教育", "14课时", "测试流程、用例设计与缺陷管理。", ["测试", "用例设计"], "软件测试", 4.4, 8700, "拉勾教育", 1),
    ("接口自动化测试与质量保障", "课程", "中级", "拉勾教育", "16课时", "Postman/Pytest 与持续集成实践。", ["测试", "Postman", "Pytest"], "软件测试", 4.5, 6800, "拉勾教育", 1),
    ("自动化测试框架搭建", "课程", "中级", "慕课网", "18课时", "Selenium/Appium 与数据驱动测试。", ["自动化测试", "Selenium"], "软件测试", 4.4, 7600, "慕课网", 0),
    ("测试左移与质量内建实践", "视频", "中级", "InfoQ", "8课时", "单元测试覆盖率与质量门禁实践。", ["测试", "质量内建"], "软件测试", 4.3, 5200, "InfoQ", 0),
    ("性能测试与压测实战", "视频", "高级", "51CTO", "12课时", "JMeter、瓶颈分析与性能调优。", ["性能测试", "JMeter"], "软件测试", 4.5, 6100, "51CTO", 0),
    # ---- 物联网嵌入式 ----
    ("嵌入式 C 语言与单片机开发", "课程", "新手入门", "华清远见", "22课时", "指针、外设驱动与 STM32 开发。", ["C", "嵌入式", "STM32"], "物联网嵌入式", 4.5, 7400, "华清远见", 0),
    ("传感器与智能硬件入门", "视频", "初级", "B站", "9课时", "常见传感器原理与 Arduino 实战。", ["传感器", "Arduino"], "物联网嵌入式", 4.3, 5800, "B站", 1),
    ("物联网云平台接入与数据上云", "课程", "中级", "华为云学堂", "14课时", "设备接入、物模型与规则引擎。", ["物联网", "云平台"], "物联网嵌入式", 4.5, 6100, "华为云学堂", 1),
    ("嵌入式 Linux 与物联网通信", "课程", "高级", "华清远见", "24课时", "交叉编译、驱动开发与 MQTT 通信。", ["嵌入式", "Linux", "MQTT"], "物联网嵌入式", 4.4, 5200, "华清远见", 0),
    ("RTOS 实时操作系统原理", "视频", "高级", "华清远见", "10课时", "任务调度、信号量与内存管理。", ["RTOS", "嵌入式"], "物联网嵌入式", 4.4, 4600, "华清远见", 0),
]

# 存量行（title -> course_category）——资料/案例/试题行不进课程网格，保持 NULL
EXISTING_CATEGORY = {
    "企业智能体开发实战": "人工智能",
    "生成式 AI 产品设计": "人工智能",
    "AI Agent 从零到一：多智能体编排实战": "人工智能",
    "大模型 RAG 检索增强生成原理与落地": "人工智能",
    "Prompt 工程进阶：让模型输出更稳定": "人工智能",
    "向量数据库选型与性能调优": "大数据",
    "数字人技术：NeRF 与实时渲染": "人工智能",
    "大模型应用开发工程师训练营": "人工智能",
    "RAG 知识库工程从入门到精通": "人工智能",
    "LangGraph 智能体开发实战": "人工智能",
    "AI 产品经理能力进阶": "人工智能",
    "MLOps 模型部署与推理优化": "云计算",
    "AI 安全与红队评估基础": "人工智能",
}

LEVEL_REMAP = {"入门": "新手入门", "进阶": "高级"}

# 存量行补 rating/heat/source_platform/quiz_available（title -> (rating, heat, source_platform, quiz_available)）
EXISTING_EXTRA = {
    "企业智能体开发实战": (4.6, 12800, "智引学院", 1),
    "生成式 AI 产品设计": (4.4, 9200, "产品实验室", 0),
    "数据治理与合规指南": (4.4, 8700, "数据研究院", 0),
    "AI Agent 从零到一：多智能体编排实战": (4.7, 17600, "B站", 1),
    "大模型 RAG 检索增强生成原理与落地": (4.7, 16100, "慕课网", 1),
    "Prompt 工程进阶：让模型输出更稳定": (4.6, 14400, "知乎课堂", 1),
    "向量数据库选型与性能调优": (4.6, 9800, "InfoQ", 0),
    "数字人技术：NeRF 与实时渲染": (4.3, 5600, "腾讯课堂", 0),
    "大模型应用开发工程师训练营": (4.8, 21600, "极客时间", 1),
    "RAG 知识库工程从入门到精通": (4.7, 13900, "51CTO", 1),
    "LangGraph 智能体开发实战": (4.7, 11300, "拉勾教育", 1),
    "AI 产品经理能力进阶": (4.5, 8700, "三节课", 0),
    "MLOps 模型部署与推理优化": (4.6, 7800, "华为云学堂", 1),
    "AI 安全与红队评估基础": (4.5, 6600, "安全客", 0),
    "2026 大模型行业落地白皮书": (4.5, 12800, "信通院", 0),
    "RAG 系统架构设计指南": (4.6, 7400, "开源社区", 0),
    "智能体评测体系与回归测试规范": (4.5, 5900, "行业标准", 0),
    "AI 岗位技能图谱 2026": (4.4, 10200, "职引未来", 0),
    "多模态大模型应用开发手册": (4.5, 8100, "企业官网", 0),
    "金融风控：反欺诈实时识别实战案例": (4.6, 6800, "企业官网", 0),
    "医疗影像 AI 辅助诊断落地案例": (4.6, 6200, "行业报告", 0),
    "电商智能客服 Agent 上线复盘": (4.5, 7300, "行业报告", 0),
    "RAG 工程师技能测评（30题）": (4.5, 5400, "职引未来", 1),
    "Prompt 工程基础测试（20题）": (4.4, 7600, "职引未来", 1),
    "AI Agent 架构设计模拟题（25题）": (4.6, 4900, "职引未来", 1),
}


async def _ensure_columns(conn) -> list[str]:
    cols = set(
        row[0]
        for row in await conn.execute(
            text("SELECT COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='zhiyin_learning_resources'")
        )
    )
    ddl = [
        ("course_category", "VARCHAR(50) NULL COMMENT '课程方向：大数据/人工智能/后端/前端开发/移动开发/运维/云计算/软件测试/物联网嵌入式'"),
        ("rating", "DECIMAL(3,1) NOT NULL DEFAULT 4.5 COMMENT '五星评分 0-5'"),
        ("heat", "INT NOT NULL DEFAULT 0 COMMENT '热度/学习人数（最热排序）'"),
        ("cover", "VARCHAR(500) NULL COMMENT '封面图 URL（可空，前端兜底）'"),
        ("source_platform", "VARCHAR(100) NULL COMMENT '来源平台（B站/人才网/慕课网/极客时间等）'"),
        ("quiz_available", "TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否可刷题 0/1'"),
    ]
    added = []
    for name, decl in ddl:
        if name not in cols:
            await conn.execute(text(f"ALTER TABLE zhiyin_learning_resources ADD COLUMN {name} {decl}"))
            added.append(name)
    return added


async def main():
    eng = create_async_engine(os.environ["MYSQL_URL"])
    async with eng.begin() as conn:
        added = await _ensure_columns(conn)
        print("新增列:", added or "无（已存在）")

        # level 重映射
        for old, new in LEVEL_REMAP.items():
            r = await conn.execute(text("UPDATE zhiyin_learning_resources SET level=:new WHERE level=:old"), {"new": new, "old": old})
            if r.rowcount:
                print(f"level 重映射 {old} -> {new}: {r.rowcount} 行")

        # 存量 re-map
        for title, cat in EXISTING_CATEGORY.items():
            await conn.execute(
                text("UPDATE zhiyin_learning_resources SET course_category=:c WHERE title=:t AND course_category IS NULL"),
                {"c": cat, "t": title},
            )
        for title, (rating, heat, platform, quiz) in EXISTING_EXTRA.items():
            await conn.execute(
                text(
                    "UPDATE zhiyin_learning_resources SET rating=:r, heat=:h, source_platform=:p, quiz_available=:q WHERE title=:t AND rating=4.5"
                ),
                {"r": rating, "h": heat, "p": platform, "q": quiz, "t": title},
            )

        # 补种新课程（title 已存在则跳过）
        existing = set(
            row[0]
            for row in await conn.execute(text("SELECT title FROM zhiyin_learning_resources"))
        )
        inserted = 0
        for title, category, level, provider, duration, desc, skills, course_cat, rating, heat, platform, quiz in NEW_COURSES:
            if title in existing:
                continue
            await conn.execute(
                text(
                    "INSERT INTO zhiyin_learning_resources "
                    "(title, category, level, provider, duration, description, url, skills, course_category, rating, heat, source_platform, quiz_available, created_at, updated_at) "
                    "VALUES (:t, :c, :l, :p, :du, :de, '', :sk, :cc, :r, :h, :sp, :q, NOW(), NOW())"
                ),
                {
                    "t": title, "c": category, "l": level, "p": provider, "du": duration,
                    "de": desc, "sk": json.dumps(skills), "cc": course_cat,
                    "r": rating, "h": heat, "sp": platform, "q": quiz,
                },
            )
            inserted += 1
        print(f"补种新课程: {inserted} 条（{len(NEW_COURSES) - inserted} 条已存在跳过）")

        # 汇总验证
        print("\n=== 汇总 ===")
        rows = (
            await conn.execute(
                text("SELECT course_category, level, COUNT(*) FROM zhiyin_learning_resources WHERE course_category IS NOT NULL GROUP BY course_category, level ORDER BY course_category")
            )
        ).all()
        totals: dict[str, int] = {}
        for cat, level, cnt in rows:
            totals[cat] = totals.get(cat, 0) + cnt
            print(f"  {cat or '(null)'} / {level}: {cnt}")
        print("各分类合计:", totals)
        total = (await conn.execute(text("SELECT COUNT(*) FROM zhiyin_learning_resources"))).scalar_one()
        print(f"总记录数: {total}")
    await eng.dispose()


if __name__ == "__main__":
    asyncio.run(main())
