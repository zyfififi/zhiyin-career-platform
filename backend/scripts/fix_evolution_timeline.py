"""修正 evolution.skills 中两处不符合 2026 真实招聘逻辑的字段：

1. 新兴岗位的「过早存在」：AI Agent 工程师 2023/2024 就有技能是错的（这个岗位
   真正起步是 2025）；具身智能 / 人形机器人训练师 2023 就有技能也是错的（这些
   岗位 2024 才随 Tesla Optimus / Figure 01 等热度起来）。修正：把这些岗位
   在「真正开始存在的年份」之前的 `skills[year]` 清空（设为 `[]`）；`timeline`
   仍保留 4 个年份标签，让桑基图的大框还在、前端只显示空年份。

2. 「常青技能」被错误标记为 delete：Python / Java / REST API / PRD 撰写 等
   大家一眼就觉得不该消失的技能，被打上 delete 是反常识的（最多 modify）。
   修正：把这些「常见 / 通用」技能的 status 从 delete 改为 modify。

约束：
  - 不动 zhiyin_positions 总数（78 → 78）；
  - 仍然存在的年份（start_year 及之后）每一年 ≥5 个技能（沿用之前的口径）。

Usage:
  docker exec -i api-dev python /app/scripts/fix_evolution_timeline.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


# ---------------------------------------------------------------------------
# 每个岗位的「真实开始存在」年份（该年之前的 skills[y] 一律置空）
# 2026-08-12 重新核对：仅少量 2024+ 出现的真正新兴岗位需要清空早年；其余 67 个
# 岗位（含 2023 因 ChatGPT 兴起的 AIGC / RAG / 提示词工程 / 多模态 等）2023
# 出现均合理，不动。
# ---------------------------------------------------------------------------
START_YEAR: dict[int, str] = {
    1:  "2025",   # AI Agent 工程师 —— 2024 末至 2025 才真正兴起
    14: "2024",   # 人形机器人训练师 —— 2024 随 Tesla Optimus / Figure 01
    15: "2024",   # 具身智能算法工程师 —— 2024
    47: "2024",   # 人形机器人训练师（重复 id）
    48: "2024",   # 具身智能算法工程师（重复 id）
    66: "2024",   # 具身数据采集工程师 —— 2024
}


# ---------------------------------------------------------------------------
# 「常青 / 通用 / 行业通用基线」技能集合：这些技能不应被标记为 delete，
# 把它们的 status 改为 modify（保留跨年的演化痕迹，纠正"被淘汰"的不实表达）。
# ---------------------------------------------------------------------------
EVERGREEN: set[str] = {
    # 主流编程语言
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Ruby", "PHP",
    "Rust", "Scala", "Kotlin", "Swift",
    # 数据库 / 数据栈
    "SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "Oracle", "Elasticsearch",
    "HTML/CSS", "HTML5", "CSS3", "Sass/Less", "Tailwind",
    # 基础工程
    "Git", "GitHub", "Linux", "Shell", "Bash", "PowerShell",
    "Docker", "Kubernetes", "Nginx", "Docker Compose", "CI/CD", "Jenkins", "GitLab CI", "GitHub Actions",
    # 网络 / 协议
    "REST API", "GraphQL", "gRPC", "JSON", "XML", "HTTP/HTTPS", "WebSocket", "OAuth",
    # 数据科学 / 经典 ML
    "NumPy", "Pandas", "Scikit-learn", "Matplotlib", "Seaborn",
    # 前端框架
    "React", "Vue", "Angular", "Next.js", "Nuxt.js", "Node.js", "Express", "Koa",
    # 后端框架
    "Spring", "Spring Boot", "MyBatis", "Hibernate", "Flask", "Django", "FastAPI", "Tornado", "Rails",
    # 深度学习
    "PyTorch", "TensorFlow", "Keras", "OpenCV", "NLTK", "spaCy",
    # 工具 / IDE
    "Vim", "VSCode", "IntelliJ", "PyCharm", "WebStorm",
    # 产品 / 协作
    "敏捷开发", "Scrum", "产品设计", "用户研究", "数据分析", "A/B测试", "PRD撰写", "项目管理", "团队协作", "需求分析",
    # 测试
    "单元测试", "集成测试", "性能测试", "压力测试", "接口测试", "自动化测试", "测试用例", "测试报告", "Bug跟踪",
    # 云
    "AWS", "Azure", "GCP", "阿里云", "腾讯云",
}

YEARS = ["2023", "2024", "2025", "2026"]


async def main() -> None:
    db_url = os.environ.get("MYSQL_URL")
    if not db_url:
        print("ERROR: MYSQL_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    n_positions = 0
    n_started_year_clears = 0
    n_evergreen_promotions = 0
    n_under5_year_warnings: list[str] = []

    async with factory() as session:
        rows = (await session.execute(text(
            "SELECT id, name, evolution FROM zhiyin_positions ORDER BY id"
        ))).all()

        updates: list[tuple[int, str, str, dict]] = []  # (id, name, new_evolution_json, summary)

        for r in rows:
            pid, name, ev = r
            n_positions += 1
            if not ev:
                continue
            try:
                evo = json.loads(ev)
            except json.JSONDecodeError:
                continue
            if not isinstance(evo, dict):
                continue

            skills = evo.get("skills")
            if not isinstance(skills, dict):
                continue

            changed = False
            summary_parts: list[str] = []

            # 1) 清空 START_YEAR 之前的 skills[year]
            start_yr = START_YEAR.get(pid, "2023")
            for y in YEARS:
                if y < start_yr and isinstance(skills.get(y), list) and skills[y]:
                    skills[y] = []
                    changed = True
                    n_started_year_clears += 1
                    summary_parts.append(f"清空{y}")

            # 2) 修正常青技能的 delete → modify
            for y in YEARS:
                lst = skills.get(y)
                if not isinstance(lst, list):
                    continue
                for item in lst:
                    if not isinstance(item, dict):
                        continue
                    sk_name = item.get("name")
                    if item.get("status") == "delete" and sk_name in EVERGREEN:
                        item["status"] = "modify"
                        changed = True
                        n_evergreen_promotions += 1
                        summary_parts.append(f"{y}-{sk_name}:delete→modify")

            # 3) 校验：现存年份（>= start_yr）的 skills 数量仍 ≥5
            for y in YEARS:
                if y < start_yr:
                    continue  # 允许为空（用户确认）
                lst = skills.get(y)
                if isinstance(lst, list) and 0 < len(lst) < 5:
                    n_under5_year_warnings.append(
                        f"id={pid} {name} {y} 仅 {len(lst)} 项（≥5 才正常）"
                    )

            if changed:
                evo["skills"] = skills
                updates.append((pid, name, json.dumps(evo, ensure_ascii=False), summary_parts))

        # 写回（仅写有变化的行）
        for pid, _name, new_json, _parts in updates:
            await session.execute(
                text("UPDATE zhiyin_positions SET evolution=:ev WHERE id=:pid"),
                {"ev": new_json, "pid": pid},
            )

        await session.commit()

    print(f"扫描岗位: {n_positions}")
    print(f"1) 清空「岗位未出现年份」的 skills: {n_started_year_clears} 处")
    print(f"2) 常青技能 delete → modify:        {n_evergreen_promotions} 处")
    print(f"实际 UPDATE 行数:                   {len(updates)}")
    if n_under5_year_warnings:
        print("\n⚠️  以下岗位在「存在年份」出现 <5 项：")
        for w in n_under5_year_warnings:
            print(f"  {w}")
    else:
        print("\n✓ 所有存在年份的 skills 数量均 ≥5")

    print("\n=== 改动详情 ===")
    for pid, name, _, parts in updates:
        print(f"  id={pid:>3}  {name:<22}  {', '.join(parts)}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())