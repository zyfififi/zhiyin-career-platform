"""把 zhiyin_positions 里 11 个名称带 `+` 的不标准化岗位替换成标准化的 2026 岗位名。

现状：id=68~78 的岗位 name 是 "SkillA + SkillB + SkillC" 拼出来的占位符
（如 `Linux + Python + 自动化测试`、`Vue + Flask + React`、`RAG + Agent编排 + 提示词工程`），
无法在产品里以"岗位"语义展示。

策略：
  - 11 个新名字都是从 2026 真实在招岗位提炼，且与现有 67 个岗位名（id=1~67）零冲突；
  - 改名同时更新 industry / brief / definition（含 responsibilitiesList 等）；
  - zhiyin_position_skills 按新工种重新构建（清掉旧 core/plus，按新表重建），保证技能名从
    zhiyin_skills 现有 334 项里挑选；
  - 脚本只改这 11 个 id，其他 67 个岗位不动。

Usage:
  docker exec -i api-dev python scripts/rename_auto_cluster_positions.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from datetime import date

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import PositionSkill, Skill


# 11 个标准化岗位目标（按 id 升序），已与现有 67 个岗位（id=1~67）名字核对零冲突。
RENAME_MAP: dict[int, dict] = {
    68: {
        "name": "测试开发工程师",
        "industry": "信息技术",
        "icon": "Monitor",
        "brief": "基于 Python 编写自动化测试脚本与 CI 集成，覆盖功能与视觉两条线。",
        "responsibilities": [
            "编写 Python 自动化测试脚本并接入 CI 流水线",
            "基于 OpenCV 实现图像对比与视觉回归",
            "维护 Linux 测试环境、依赖管理与测试报告",
        ],
        "industries": ["互联网", "金融"],
        "core": ["Python", "Linux", "自动化测试", "Shell", "Git"],
        "plus": ["Docker", "CI/CD", "OpenCV"],
    },
    69: {
        "name": "Web全栈工程师",
        "industry": "互联网",
        "icon": "Monitor",
        "brief": "横跨 Vue / React / Flask 的全栈开发工程师，承担前后端一体交付。",
        "responsibilities": [
            "用 Vue 与 React 实现前后端页面",
            "用 Flask 搭建 REST API 与数据接口",
            "前后端联调、接口设计与上线部署",
        ],
        "industries": ["互联网", "企业服务"],
        "core": ["Vue", "React", "Flask", "JavaScript", "TypeScript"],
        "plus": ["Webpack", "Docker", "REST API"],
    },
    70: {
        "name": "前端工程师",
        "industry": "互联网",
        "icon": "Monitor",
        "brief": "负责 HTML/CSS / JavaScript / Vue 的 Web 前端开发与体验优化。",
        "responsibilities": [
            "基于 Vue 实现页面交互与组件库",
            "编写语义化 HTML/CSS 与浏览器兼容样式",
            "用 Vite / Webpack 等工具构建与优化产物",
        ],
        "industries": ["互联网", "企业服务"],
        "core": ["HTML/CSS", "JavaScript", "Vue", "TypeScript", "Webpack"],
        "plus": ["React", "Vite", "性能优化"],
    },
    71: {
        "name": "Java后端工程师",
        "industry": "互联网",
        "icon": "Cloudy",
        "brief": "基于 Spring + MyBatis + Kafka 的 Java 后端工程师，承担微服务与消息中间件开发。",
        "responsibilities": [
            "在 Spring 框架下开发 Java 后端服务",
            "使用 MyBatis 完成数据库 CRUD 与复杂查询",
            "基于 Kafka 实现微服务间的异步消息",
        ],
        "industries": ["互联网", "企业服务"],
        "core": ["Java", "Spring", "MyBatis", "Kafka", "MySQL"],
        "plus": ["微服务", "Redis", "REST API"],
    },
    72: {
        "name": "数据科学工程师",
        "industry": "数据",
        "icon": "DataBoard",
        "brief": "围绕 Pandas / NumPy / Scikit-learn 的数据科学与建模工程师。",
        "responsibilities": [
            "用 Pandas / NumPy 做数据清洗与特征工程",
            "在 Scikit-learn 上训练并评估机器学习模型",
            "把建模流程封装为可复用 pipeline",
        ],
        "industries": ["互联网", "企业服务"],
        "core": ["Python", "Pandas", "NumPy", "Scikit-learn", "数据分析"],
        "plus": ["SQL", "数据可视化", "Git"],
    },
    73: {
        "name": "视觉测试工程师",
        "industry": "信息技术",
        "icon": "Monitor",
        "brief": "结合 Python 自动化测试与 OpenCV 的视觉测试工程师。",
        "responsibilities": [
            "用 Python 编写自动化测试用例",
            "基于 OpenCV 做图像识别与视觉验证",
            "把视觉测试接入 CI 流水线",
        ],
        "industries": ["互联网", "金融"],
        "core": ["Python", "自动化测试", "OpenCV", "计算机视觉"],
        "plus": ["Shell", "Docker", "CI/CD"],
    },
    74: {
        "name": "多模态AI测试工程师",
        "industry": "信息技术",
        "icon": "Monitor",
        "brief": "横跨计算机视觉、自然语言处理与自动化测试的多模态 AI 测试工程师。",
        "responsibilities": [
            "为 CV 模型编写视觉回归与准确率测试",
            "为 NLP 模型编写语义评估与回归用例",
            "把多模态测试串成统一的自动化流水线",
        ],
        "industries": ["互联网", "金融"],
        "core": ["Python", "自动化测试", "计算机视觉", "自然语言处理"],
        "plus": ["OpenCV", "深度学习", "CI/CD"],
    },
    75: {
        "name": "AI测试工程师",
        "industry": "人工智能",
        "icon": "Monitor",
        "brief": "围绕深度学习与自然语言处理模型的测试与质量保障工程师。",
        "responsibilities": [
            "为深度学习模型编写评估脚本与基准",
            "为 NLP 模型做效果评估与回归对比",
            "把测试流程嵌入 CI 与上线门禁",
        ],
        "industries": ["互联网", "金融"],
        "core": ["Python", "深度学习", "自然语言处理", "自动化测试"],
        "plus": ["PyTorch", "Docker", "CI/CD"],
    },
    76: {
        "name": "Ruby工程师",
        "industry": "互联网",
        "icon": "Monitor",
        "brief": "基于 Ruby + HTTP/HTTPS + React 的全栈工程师，承担 Web 应用与 API 开发。",
        "responsibilities": [
            "用 React 实现 Web 前端与交互",
            "基于 Ruby 框架实现 HTTP/HTTPS 后端服务",
            "前后端联调、接口设计与上线部署",
        ],
        "industries": ["互联网", "企业服务"],
        "core": ["Ruby", "HTTP/HTTPS", "React", "JavaScript"],
        "plus": ["TypeScript", "Webpack", "REST API"],
    },
    77: {
        "name": "AI应用工程师",
        "industry": "人工智能",
        "icon": "MagicStick",
        "brief": "围绕 RAG + Agent 编排 + 提示词工程的大模型应用工程师。",
        "responsibilities": [
            "搭建 RAG 检索链路并对接企业知识",
            "设计 Agent 任务编排与工具调用",
            "迭代 Prompt 模板与评估体系",
        ],
        "industries": ["客服", "金融"],
        "core": ["RAG", "Agent编排", "提示词工程", "Python", "LLM API"],
        "plus": ["LangChain", "向量检索", "Embedding"],
    },
    78: {
        "name": "AIGC内容工程师",
        "industry": "AIGC",
        "icon": "MagicStick",
        "brief": "结合 AIGC + Next.js + Spark 的内容生成全栈工程师，承担 AIGC 产品落地。",
        "responsibilities": [
            "用 Next.js 实现 AIGC 产品前端",
            "基于 Spark 处理内容数据与特征",
            "对接 AIGC 模型 API 完成内容生成链路",
        ],
        "industries": ["教育", "电商"],
        "core": ["AIGC", "Next.js", "Spark", "Python", "React"],
        "plus": ["LLM API", "LangChain", "数据可视化"],
    },
}


async def _load_skill_ids(engine) -> dict[str, int]:
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        rows = (await session.execute(select(Skill.id, Skill.name))).all()
    return {name: sid for sid, name in rows}


async def main() -> None:
    db_url = os.environ.get("MYSQL_URL")
    if not db_url:
        print("ERROR: MYSQL_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)

    skill_id_by_name = await _load_skill_ids(engine)
    print(f"Loaded {len(skill_id_by_name)} skills from zhiyin_skills")

    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with factory() as session:
        # 防御：检查目标 name 是否在 id=1~67 中存在（不应该存在）
        target_names = [v["name"] for v in RENAME_MAP.values()]
        names_in = ",".join(f"'{n}'" for n in target_names)
        existing = (await session.execute(text(
            f"SELECT id, name FROM zhiyin_positions "
            f"WHERE name IN ({names_in}) AND id NOT IN ({','.join(str(k) for k in RENAME_MAP.keys())})"
        ))).all()
        if existing:
            print("ERROR: 目标名与现有其他岗位冲突:")
            for eid, ename in existing:
                print(f"  id={eid}  {ename}")
            await engine.dispose()
            sys.exit(1)
        print("目标名与现有 67 个岗位零冲突 ✓")

        renamed = 0
        for pid in sorted(RENAME_MAP.keys()):
            spec = RENAME_MAP[pid]
            cur = (await session.execute(text(
                "SELECT name, industry, brief, definition FROM zhiyin_positions WHERE id=:pid"
            ), {"pid": pid})).first()
            if cur is None:
                print(f"  id={pid}: not found, skip")
                continue

            cur_name, _cur_industry, _cur_brief, cur_defn_json = cur
            cur_defn = json.loads(cur_defn_json) if cur_defn_json else {}
            if not isinstance(cur_defn, dict):
                cur_defn = {}

            new_defn = dict(cur_defn)
            new_defn["responsibilitiesList"] = spec["responsibilities"]
            new_defn["positioning"] = spec["brief"]
            new_defn["introduction"] = spec["brief"]
            new_defn["domain"] = spec["industry"]

            await session.execute(text(
                "UPDATE zhiyin_positions SET "
                "  name=:name, industry=:industry, brief=:brief, definition=:defn, "
                "  heat=75, develop_year=2026, discover_time=:dtime, icon=:icon "
                "WHERE id=:pid"
            ), {
                "pid": pid,
                "name": spec["name"],
                "industry": spec["industry"],
                "brief": spec["brief"],
                "defn": json.dumps(new_defn, ensure_ascii=False),
                "dtime": date(2026, 3, 1),
                "icon": spec["icon"],
            })

            await session.execute(text(
                "UPDATE zhiyin_positions SET applicable_industries=:ai WHERE id=:pid"
            ), {
                "pid": pid,
                "ai": json.dumps(spec["industries"], ensure_ascii=False),
            })

            await session.execute(text(
                "DELETE FROM zhiyin_position_skills WHERE position_id=:pid"
            ), {"pid": pid})

            inserted = 0
            for ord_i, sk in enumerate(spec["core"]):
                sid = skill_id_by_name.get(sk)
                if sid is None:
                    print(f"    WARN: skill '{sk}' not in zhiyin_skills, skip")
                    continue
                session.add(PositionSkill(
                    position_id=pid, skill_id=sid,
                    weight=0.80, skill_role="core", sort_order=ord_i,
                ))
                inserted += 1
            for ord_i, sk in enumerate(spec["plus"]):
                sid = skill_id_by_name.get(sk)
                if sid is None:
                    continue
                session.add(PositionSkill(
                    position_id=pid, skill_id=sid,
                    weight=0.40, skill_role="plus", sort_order=ord_i,
                ))
                inserted += 1

            renamed += 1
            print(f"  id={pid:>3}  {cur_name:<35} -> {spec['name']:<18}  skills={inserted}")

        await session.commit()
        print(f"\nRenamed {renamed} auto-cluster positions to standardized 2026 names.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())