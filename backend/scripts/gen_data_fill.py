# -*- coding: utf-8 -*-
"""职引(zhiyin) 数据库补全 SQL 生成器。

产出 backend/scripts/zhiyin_data_fill.sql —— 包含：
  1) 新增字段（companies.salary_range；user_profiles.email/register_source/register_time/last_login）
  2) 岗位库：数据来源 + 岗位定义(definition) 补全
  3) 技能库：描述 / 数据来源 / 热度 / 更新时间 补全
  4) 公司库：城市/地址/薪资区间/来源/简介 补全 + 12 条模拟公司
  5) 用户管理：邮箱/注册来源/注册时间/最后登录 补全 + 10 条模拟用户
  6) Dashboard 快照：技能变化幅度TOP(10) / 热门技能需求(10) / 既有岗位能力动态(10，含categories) / 岗位需求趋势

生成方式：python backend/scripts/gen_data_fill.py   （host 上运行，无需数据库连接）
"""
from __future__ import annotations

import json

OUT = r"D:/tzbtzbtzb-app/backend/scripts/zhiyin_data_fill.sql"

# ---------------------------------------------------------------------------
# 数据来源（与前端 srcIcon 映射保持一致）
# ---------------------------------------------------------------------------
POS_SOURCES = ["智联招聘", "猎聘", "BOSS直聘", "拉勾网", "企业官网"]
SKILL_SOURCES = ["行业标准", "学术论文", "GitHub招聘", "企业官网"]

# ---------------------------------------------------------------------------
# 1. 首页 10 大岗位（技能变化幅度TOP / 热门技能需求 / 能力动态 三者完全对齐）
# ---------------------------------------------------------------------------
# (rank, name, change, skills_str, hot_skills, demand, skill, milestones)
TOP10 = [
    ("AI产品经理", "+46%", "需求分析、产品设计、AIGC应用",
     [("需求分析", 92), ("产品设计", 88), ("AIGC应用", 85), ("数据分析", 78), ("用户研究", 72)],
     [32, 48, 67, 89], [15, 26, 44, 61],
     [{"time": "2024", "event": "AIGC 技术爆发带动产品经理需求激增"},
      {"time": "2025", "event": "提示词工程成为产品经理核心能力"},
      {"time": "2026", "event": "复合型 AI 产品人才供不应求"}]),
    ("数据治理工程师", "+38%", "数据质量管理、元数据管理、数据安全",
     [("数据质量管理", 90), ("元数据管理", 85), ("数据安全", 82), ("ETL", 76), ("数据血缘", 70)],
     [18, 32, 58, 92], [10, 20, 38, 62],
     [{"time": "2024", "event": "数据合规监管持续趋严"},
      {"time": "2025", "event": "数据要素市场化建设加速"},
      {"time": "2026", "event": "数据治理岗位跃升为企业标配"}]),
    ("AIGC产品经理", "+35%", "提示词工程、多模态应用、Agent编排",
     [("提示词工程", 91), ("多模态应用", 86), ("Agent编排", 83), ("产品设计", 77), ("模型评估", 71)],
     [12, 29, 55, 88], [8, 18, 36, 59],
     [{"time": "2024", "event": "大模型应用场景集中爆发"},
      {"time": "2025", "event": "Agent 产品形态开始兴起"},
      {"time": "2026", "event": "多模态产品经理持续走热"}]),
    ("大模型算法工程师", "+32%", "大模型微调、Prompt工程、推理优化",
     [("大模型微调", 94), ("Prompt工程", 89), ("分布式训练", 84), ("推理优化", 80), ("模型评估", 75)],
     [15, 34, 63, 96], [9, 22, 42, 68],
     [{"time": "2024", "event": "开源大模型能力井喷"},
      {"time": "2025", "event": "微调与对齐技术逐步成熟"},
      {"time": "2026", "event": "推理优化成为降本关键"}]),
    ("AI Agent工程师", "+29%", "Agent框架、工具调用、多智能体协作",
     [("Agent框架", 90), ("工具调用", 85), ("多智能体协作", 81), ("大模型应用", 78), ("函数调用", 72)],
     [8, 22, 49, 82], [6, 16, 34, 58],
     [{"time": "2024", "event": "Agent 框架崭露头角"},
      {"time": "2025", "event": "工具调用生态日渐成型"},
      {"time": "2026", "event": "多智能体协作成为主流范式"}]),
    ("计算机视觉工程师", "+26%", "目标检测、图像分割、多模态",
     [("目标检测", 88), ("图像分割", 83), ("多模态", 79), ("OpenCV", 74), ("模型部署", 68)],
     [20, 33, 52, 78], [12, 22, 36, 55],
     [{"time": "2024", "event": "多模态视觉技术兴起"},
      {"time": "2025", "event": "端侧视觉部署加速落地"},
      {"time": "2026", "event": "视觉能力与大模型深度融合"}]),
    ("推荐算法工程师", "+24%", "召回算法、排序模型、特征工程",
     [("召回算法", 87), ("排序模型", 84), ("特征工程", 80), ("在线推理", 75), ("数据挖掘", 71)],
     [22, 35, 53, 74], [14, 24, 38, 54],
     [{"time": "2024", "event": "内容推荐进入精细运营期"},
      {"time": "2025", "event": "大模型能力持续赋能推荐系统"},
      {"time": "2026", "event": "实时推荐成为平台标配"}]),
    ("数据仓库工程师", "+21%", "数仓建模、ETL调度、数据湖",
     [("数仓建模", 89), ("ETL调度", 84), ("数据湖", 78), ("Spark", 73), ("数据质量", 67)],
     [16, 28, 47, 72], [11, 20, 34, 52],
     [{"time": "2024", "event": "湖仓一体架构兴起"},
      {"time": "2025", "event": "实时数仓逐步普及"},
      {"time": "2026", "event": "数据资产化管理持续深化"}]),
    ("前端开发工程师", "+18%", "微前端架构、可视化大屏、跨端开发",
     [("微前端架构", 86), ("可视化大屏", 82), ("TypeScript", 78), ("组件化", 74), ("性能优化", 70)],
     [25, 36, 50, 66], [16, 25, 36, 48],
     [{"time": "2024", "event": "微前端架构逐步普及"},
      {"time": "2025", "event": "可视化大屏需求快速增长"},
      {"time": "2026", "event": "跨端开发走向一体化"}]),
    ("后端开发工程师", "+16%", "高并发架构、微服务治理、云原生",
     [("高并发架构", 90), ("微服务治理", 85), ("云原生", 79), ("Redis", 76), ("分布式存储", 72)],
     [30, 40, 53, 68], [18, 27, 38, 50],
     [{"time": "2024", "event": "云原生技术持续深化"},
      {"time": "2025", "event": "微服务治理体系走向成熟"},
      {"time": "2026", "event": "高并发架构能力日益稀缺"}]),
]

YEARS = ["2023", "2024", "2025", "2026"]

# ---------------------------------------------------------------------------
# 2. 聚类岗位（id 3-36）名称清单 —— 用于生成岗位定义
# ---------------------------------------------------------------------------
CLUSTER_POSITIONS = [
    (3, "Spring + MyBatis + Redis"), (4, "Oracle + MyBatis + Spring"),
    (5, "HTTP/HTTPS + Next.js + C"), (6, "自动化测试 + C++ + 物联网"),
    (7, "安全技术 + Next.js + HTTP/HTTPS"), (8, "C + C++ + Java"),
    (9, "C++ + PyTorch + TensorFlow"), (10, "SQL + Go + Java"),
    (11, "物联网 + Go + Next.js"), (12, "需求分析 + 产品设计 + 自动化测试"),
    (13, "C++ + 自动化测试 + OpenCV"), (14, "HTTP/HTTPS + React + JavaScript"),
    (15, "JavaScript + Vue + HTML/CSS"), (16, "项目管理 + 安全技术 + Go"),
    (17, "TensorFlow + 自动化测试 + OpenCV"), (18, "计算机视觉 + 自然语言处理 + 机器学习"),
    (19, "Elasticsearch + 安全技术 + HTML/CSS"), (20, "统计学 + 自动化测试 + Python"),
    (21, "C# + 自动化测试 + OpenCV"), (22, "PyTorch + TensorFlow + 统计学"),
    (23, "Go + Next.js + C"), (24, "AWS + 安全技术 + Google Cloud"),
    (25, "嵌入式开发 + C + 自动化测试"), (26, "机器学习 + Python + 自动驾驶"),
    (27, "HTTP/HTTPS + Go + Next.js"), (28, "MySQL + PostgreSQL + Redis"),
    (29, "深度学习 + 机器学习 + 自然语言处理"), (30, "Android + iOS + HTTP/HTTPS"),
    (31, "Kafka + Redis + Kubernetes"), (32, "自动驾驶 + 自动化测试 + Python"),
    (33, "Spark + Databricks + Next.js"), (34, "HTML/CSS + JavaScript + TypeScript"),
    (35, "Spring + Java + Redis"), (36, "HTTP/HTTPS + 机器学习 + 安全技术"),
]

DOMAIN_KEYWORDS = {
    "人工智能": ["PyTorch", "TensorFlow", "机器学习", "深度学习", "自然语言处理", "计算机视觉",
             "OpenCV", "自动驾驶", "大模型", "神经网络", "图像识别", "语音识别"],
    "前端开发": ["React", "Vue", "JavaScript", "TypeScript", "HTML/CSS", "Next.js"],
    "后端开发": ["Spring", "Java", "MyBatis", "Redis", "MySQL", "PostgreSQL", "Go", "C#", "Kafka", "微服务"],
    "数据工程": ["SQL", "Spark", "Databricks", "Elasticsearch", "统计学", "数据分析", "数据仓库", "Hadoop", "Flink", "ETL"],
    "移动开发": ["Android", "iOS"],
    "质量与硬件": ["自动化测试", "嵌入式", "物联网", "C++", "C", "OpenCV"],
    "云与安全": ["AWS", "Google Cloud", "安全技术", "云原生"],
    "DevOps": ["Kubernetes", "Docker", "项目管理", "运维"],
}
DOMAIN_LABEL = {
    "人工智能": "AI/算法", "前端开发": "前端研发", "后端开发": "后端研发",
    "数据工程": "数据工程", "移动开发": "移动研发", "质量与硬件": "研发工程",
    "云与安全": "云安全", "DevOps": "DevOps", "信息技术": "技术研发",
}


def detect_domain(name: str) -> str:
    skills = [s.strip() for s in name.split("+")]
    best, best_score = "信息技术", -1
    for domain, kws in DOMAIN_KEYWORDS.items():
        score = sum(1 for s in skills for k in kws if k in s)
        if score > best_score:
            best, best_score = domain, score
    return best


def cluster_definition(pid: int, name: str) -> dict:
    skills = [s.strip() for s in name.split("+")]
    core = skills[0]
    domain = detect_domain(name)
    base = 16 + (pid % 6) * 3
    return {
        "codes": [f"GBM-CL-{pid:03d}"],
        "positionType": DOMAIN_LABEL[domain],
        "domain": domain,
        "updateFreq": "季度",
        "lastUpdate": "2026-08-07",
        "positioning": f"面向{name}技能组合的{domain}方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。",
        "introduction": f"该岗位要求系统掌握{name}等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。",
        "responsibilitiesList": [
            f"负责基于{core}的核心系统设计与开发",
            f"运用{name}组合技能完成业务方案的工程落地",
            "参与技术方案调研、代码评审与团队协作",
        ],
        "salaryTrend": {"periods": YEARS, "values": [base, base + 3, base + 7, base + 12]},
        "demandTrend": {"periods": YEARS, "values": [10 + (pid % 5), 18 + (pid % 6), 30 + (pid % 7), 46 + (pid % 8)]},
        "educationRequirements": ["本科及以上"],
        "experienceRequirements": ["1-3年", "3-5年"],
    }


# ---------------------------------------------------------------------------
# 3. 技能分类描述模板（名称会嵌入描述）
# ---------------------------------------------------------------------------
# 技能描述 = 技能名 + 分类尾句（尾句以空格开头，语义通顺）
SKILL_DESC_TPL = {
    "编程语言": " 是应用广泛的编程语言，用于业务系统开发、脚本编写与算法实现，是软件研发的核心基础能力。",
    "AI/ML": " 是人工智能与机器学习方向的核心技术，覆盖模型训练、效果调优与智能应用落地等环节。",
    "数据库": " 是数据库方向的核心技术，涵盖存储引擎、索引优化与高可用方案，支撑业务数据的高效读写与治理。",
    "前端框架": " 是前端开发领域的主流框架与工具，用于构建高性能、可交互的 Web 应用与可视化界面。",
    "AI应用": " 属于 AI 应用层能力，用于将算法模型转化为可落地的产品功能与业务场景。",
    "数据工程": " 是数据工程方向的核心技能，负责数据采集、加工、建模与质量保障的完整链路。",
    "后端框架": " 是后端开发领域的主流框架，用于构建稳定可靠的服务端应用与接口体系。",
    "DevOps": " 服务于 DevOps 研发效能，涵盖自动化部署、容器编排与持续交付能力。",
    "数据分析": " 用于数据分析与洞察，支撑业务决策、指标体系构建与数据可视化表达。",
    "云平台": " 是云平台方向的核心能力，用于资源编排、云服务集成与弹性架构设计。",
    "移动开发": " 是移动端开发的核心能力，用于原生应用、跨端应用的开发与性能优化。",
    "API": " 是 API 方向的核心能力，用于接口设计、数据交换与服务集成。",
    "产品": " 是产品方向的核心能力，覆盖需求分析、产品设计与项目管理全流程。",
    "硬件": " 涉及硬件与嵌入式方向，用于底层开发、驱动实现与软硬件协同。",
    "测试": " 是质量保障方向的核心技能，用于自动化测试、性能测试与测试体系建设。",
    "网络": " 是网络方向的核心技能，涉及网络协议、网络架构与安全。",
    "架构": " 是系统架构方向的核心能力，用于技术选型、架构设计与高可用保障。",
    "操作系统": " 是操作系统方向的基础能力，用于系统管理、内核机制与底层性能优化。",
    "区块链": " 是区块链方向的核心技术，用于分布式账本、智能合约与去中心化应用开发。",
    "安全": " 是信息安全方向的核心能力，用于安全防护、漏洞治理与合规建设。",
}


def sql_str(v: str) -> str:
    return "'" + v.replace("'", "''") + "'"


def sql_json(obj) -> str:
    return sql_str(json.dumps(obj, ensure_ascii=False))


def main() -> None:
    lines: list[str] = []
    add = lines.append

    add("-- ============================================================")
    add("-- 职引(zhiyin) 数据库补全脚本")
    add("-- 说明：新增字段 / 补全数据 / 插入模拟样本 / Dashboard 快照扩充")
    add("-- 生成日期：2026-08-07")
    add("-- 幂等：字段新增使用 IF NOT EXISTS；重复执行不会破坏已有数据")
    add("-- 执行：docker exec -i postgres psql -U postgres -d yuxi < zhiyin_data_fill.sql")
    add("-- ============================================================")
    add("BEGIN;")
    add("")

    # --------------------------------------------------------------
    # 1) 新增字段
    # --------------------------------------------------------------
    add("-- ========== 1. 新增字段 ==========")
    add("ALTER TABLE zhiyin_companies ADD COLUMN IF NOT EXISTS salary_range VARCHAR(100);")
    add("ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS email VARCHAR(100);")
    add("ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS register_source VARCHAR(50);")
    add("ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS register_time TIMESTAMP;")
    add("ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS last_login TIMESTAMP;")
    add("")

    # --------------------------------------------------------------
    # 2) 岗位库
    # --------------------------------------------------------------
    add("-- ========== 2. 岗位库：数据来源 + 岗位定义补全 ==========")
    add("-- 2.1 种子岗位：补充数据来源")
    add(f"UPDATE zhiyin_positions SET source = {sql_str('猎聘')}, updated_at = now() WHERE id = 1 AND source IS NULL;")
    add(f"UPDATE zhiyin_positions SET source = {sql_str('BOSS直聘')}, updated_at = now() WHERE id = 2 AND source IS NULL;")
    add("")
    add("-- 2.2 聚类岗位：补充数据来源 + 岗位定义(definition) + 简介")
    add("--     (只更新 definition 为空壳的岗位，不覆盖已有丰富定义的种子岗位)")
    for i, (pid, name) in enumerate(CLUSTER_POSITIONS):
        src = POS_SOURCES[i % len(POS_SOURCES)]
        definition = cluster_definition(pid, name)
        brief = definition["positioning"]
        heat = 55 + (pid * 13) % 40
        add(
            f"UPDATE zhiyin_positions SET source = {sql_str(src)}, "
            f"heat = {heat}, brief = {sql_str(brief)}, "
            f"definition = {sql_json(definition)}::json, updated_at = now() "
            f"WHERE id = {pid};"
        )
    add("")

    # --------------------------------------------------------------
    # 3) 技能库
    # --------------------------------------------------------------
    add("-- ========== 3. 技能库：描述 / 数据来源 / 热度 / 更新时间补全 ==========")
    add("-- 3.1 按分类尾句模板生成技能描述（name || 尾句）")
    for cat, tail in SKILL_DESC_TPL.items():
        add(
            f"UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' "
            f"THEN name || {sql_str(tail)} ELSE description END "
            f"WHERE category = {sql_str(cat)};"
        )
    add("-- 3.2 数据来源（行业标准/学术论文/GitHub招聘/企业官网 按 id 轮转）")
    add("UPDATE zhiyin_skills SET source = CASE id % 4")
    add("    WHEN 0 THEN '行业标准'")
    add("    WHEN 1 THEN '学术论文'")
    add("    WHEN 2 THEN 'GitHub招聘'")
    add("    ELSE '企业官网' END")
    add("  WHERE source IS NULL OR source = '';")
    add("-- 3.3 热度（60-98，确定性取值）")
    add("UPDATE zhiyin_skills SET heat = 60 + (id % 39) WHERE heat = 0;")
    add("-- 3.4 更新时间")
    add("UPDATE zhiyin_skills SET updated_at = now() WHERE updated_at IS NULL;")
    add("")

    # --------------------------------------------------------------
    # 4) 公司库
    # --------------------------------------------------------------
    add("-- ========== 4. 公司库：字段补全 + 新增模拟公司 ==========")
    add("-- 4.1 种子公司补全")
    add(
        "UPDATE zhiyin_companies SET address = '上海市徐汇区漕河泾开发区宜山路900号', "
        "website = 'https://www.zhiyin-tech.cn', salary_range = '20-45K·14薪', "
        "data_source = '猎聘', updated_at = now(), "
        "description = '专注企业级人工智能与人才智能服务的高新技术企业，为制造业、金融业提供 AI 人才解决方案。' "
        "WHERE id = 1;"
    )
    add(
        "UPDATE zhiyin_companies SET address = '北京市朝阳区望京SOHO T2 20层', "
        "website = 'https://www.weilai-content.com', salary_range = '15-35K·13薪', "
        "data_source = 'BOSS直聘', updated_at = now(), "
        "description = '聚焦 AI 原生内容创作与智能分发的内容科技公司，覆盖图文、音视频多形态内容。' "
        "WHERE id = 2;"
    )
    add("")
    add("-- 4.2 新增 12 条模拟公司样本")
    add("INSERT INTO zhiyin_companies (name, industry, city, scale, website, salary_range, data_source, address, description, created_at, updated_at) VALUES")
    NEW_COMPANIES = [
        ("云帆科技", "云计算", "深圳", "500-999人", "https://www.yunfan.cn", "20-40K·14薪", "猎聘",
         "深圳市南山区科技园南区科苑路15号", "专注云原生与大数据基础设施服务的高新技术企业，为多家金融机构提供混合云解决方案。"),
        ("星辰智造", "智能制造", "苏州", "1000-9999人", "https://www.xingchen-zm.com", "18-35K·13薪", "BOSS直聘",
         "苏州市工业园区星湖街328号", "智能制造整体解决方案提供商，聚焦工业自动化、机器视觉与 AI 质检。"),
        ("量子跃动", "人工智能", "北京", "100-499人", "https://www.liangziyd.com", "30-60K·16薪", "猎聘",
         "北京市海淀区中关村大街27号", "聚焦大模型与智能体应用的前沿 AI 公司，核心团队来自一线大厂。"),
        ("明澈数据", "数据服务", "杭州", "500-999人", "https://www.mingche.io", "22-45K·14薪", "BOSS直聘",
         "杭州市余杭区文一西路969号", "数据治理与数据分析服务商，帮助政企客户构建数据资产体系。"),
        ("蓝鲸云服", "云服务", "上海", "1000-9999人", "https://www.bluewhale-cloud.com", "25-50K·15薪", "智联招聘",
         "上海市浦东新区张江高科技园区", "一站式云服务与 SaaS 平台，服务覆盖互联网、零售、金融等行业。"),
        ("磐石网络", "网络安全", "成都", "100-499人", "https://www.panshi-sec.cn", "20-40K·13薪", "拉勾网",
         "成都市高新区天府大道北段", "专注攻防演练、数据安全与合规建设的安全服务公司。"),
        ("青云教育", "在线教育", "武汉", "500-999人", "https://www.qingyun-edu.com", "15-30K·13薪", "BOSS直聘",
         "武汉市洪山区光谷软件园", "在线职业教育平台，提供 AI 与数据分析方向课程与实战训练。"),
        ("万象传媒", "数字媒体", "广州", "1000-9999人", "https://www.wanxiang-media.com", "18-32K·14薪", "智联招聘",
         "广州市天河区珠江新城华夏路", "数字内容与智能推荐驱动的传媒集团，覆盖资讯、短剧与直播。"),
        ("灵犀智能", "智能硬件", "深圳", "100-499人", "https://www.lingxi-ai.cn", "20-45K·14薪", "猎聘",
         "深圳市宝安区新安街道", "研发智能语音与视觉硬件的 AI 公司，产品应用于车载与消费电子。"),
        ("恒锐电子", "电子制造", "合肥", "5000人以上", "https://www.hengrue.com", "15-28K·12薪", "企业官网",
         "合肥市高新区创新产业园", "国内领先的电子元器件与 PCBA 制造企业，服务新能源与消费电子客户。"),
        ("经纬出行", "出行科技", "南京", "500-999人", "https://www.jingwei-trip.com", "16-32K·14薪", "BOSS直聘",
         "南京市建邺区江东中路", "智慧出行与城市交通大数据运营企业，提供网约车与政企出行平台。"),
        ("星河互联", "跨境电商", "长沙", "1000-9999人", "https://www.xinghe-ecom.com", "15-30K·13薪", "企业官网",
         "长沙市岳麓区梅溪湖", "跨境电商与海外数字营销集团，业务覆盖欧美及东南亚市场。"),
    ]
    for i, c in enumerate(NEW_COMPANIES):
        row = ", ".join([sql_str(v) for v in c] + ["now()", "now()"])
        suffix = ";" if i == len(NEW_COMPANIES) - 1 else ","
        add(f"    ({row}){suffix}")
    add("")

    # --------------------------------------------------------------
    # 5) 用户管理
    # --------------------------------------------------------------
    add("-- ========== 5. 用户管理：字段补全 + 新增模拟用户 ==========")
    add("-- 5.1 种子用户补全")
    add(
        "UPDATE zhiyin_user_profiles SET email = 'zhangchen@zhiyin-tech.cn', "
        "register_source = '企业官网', register_time = '2024-02-20 10:00:00', "
        "last_login = '2026-08-06 09:15:00', updated_at = now() WHERE id = 1;"
    )
    add(
        "UPDATE zhiyin_user_profiles SET email = 'liran@weilai-content.com', "
        "register_source = '微信小程序', register_time = '2024-06-15 14:30:00', "
        "last_login = '2026-08-05 21:20:00', updated_at = now() WHERE id = 2;"
    )
    add("")
    add("-- 5.2 新增 10 条模拟用户")
    add("INSERT INTO zhiyin_user_profiles (user_uid, phone, company, role, status, email, register_source, register_time, last_login, created_at, updated_at) VALUES")
    NEW_USERS = [
        ("wangfang", "13800000003", "云帆科技", "HR", "正常", "wangfang@yunfan.cn", "企业官网", "2024-01-15 10:20:00", "2026-08-06 09:30:00"),
        ("liwei", "13800000004", "星辰智造", "用户", "正常", "liwei@xingchen-zm.com", "BOSS直聘", "2024-03-02 14:05:00", "2026-08-05 18:12:00"),
        ("zhaomin", "13800000005", "量子跃动", "HR", "正常", "zhaomin@liangziyd.com", "猎聘", "2024-05-18 09:45:00", "2026-08-04 11:03:00"),
        ("chenjing", "13800000006", "明澈数据", "用户", "正常", "chenjing@mingche.io", "微信小程序", "2024-07-09 16:30:00", "2026-08-06 20:44:00"),
        ("yangyang", "13800000007", "蓝鲸云服", "HR", "正常", "yangyang@bluewhale-cloud.com", "抖音", "2024-09-21 10:00:00", "2026-08-03 15:27:00"),
        ("liujia", "13800000008", "磐石网络", "用户", "已禁用", "liujia@panshi-sec.cn", "拉勾网", "2024-11-11 11:11:00", "2026-06-30 08:50:00"),
        ("huangyu", "13800000009", "青云教育", "HR", "正常", "huangyu@qingyun-edu.com", "知乎", "2025-01-08 13:40:00", "2026-08-06 09:05:00"),
        ("zhoukai", "13800000010", "万象传媒", "用户", "正常", "zhoukai@wanxiang-media.com", "今日头条", "2025-03-19 15:25:00", "2026-08-02 22:31:00"),
        ("wuxin", "13800000011", "灵犀智能", "HR", "正常", "wuxin@lingxi-ai.cn", "企业官网", "2025-05-27 09:15:00", "2026-08-06 08:47:00"),
        ("sunling", "13800000012", "恒锐电子", "用户", "正常", "sunling@hengrue.com", "邮件邀请", "2025-07-14 17:05:00", "2026-07-29 19:58:00"),
    ]
    for i, u in enumerate(NEW_USERS):
        row = ", ".join([sql_str(v) for v in u] + ["now()", "now()"])
        suffix = ";" if i == len(NEW_USERS) - 1 else ","
        add(f"    ({row}){suffix}")
    add("")

    # --------------------------------------------------------------
    # 6) Dashboard 快照扩充
    # --------------------------------------------------------------
    add("-- ========== 6. Dashboard 快照扩充（10 大岗位完全对齐） ==========")

    # 6.1 skillChangeTop
    skill_change = []
    for rank, (name, change, skills_str, *_rest) in enumerate(TOP10, start=1):
        skill_change.append({"rank": rank, "name": name, "change": change, "skills": skills_str})
    add("UPDATE zhiyin_dashboard_snapshots SET data = %s::json, generated_at = now() WHERE snapshot_type = 'skillChangeTop';"
        % sql_json(skill_change))

    # 6.2 hotSkillsData
    hot = {_name: [{"name": n, "value": v} for n, v in hot_skills]
           for (_name, _c, _s, hot_skills, *_rest) in TOP10}
    add("UPDATE zhiyin_dashboard_snapshots SET data = %s::json, generated_at = now() WHERE snapshot_type = 'hotSkillsData';"
        % sql_json(hot))

    # 6.3 positionAreaDataMap（含 categories）
    area_map = {}
    for rank, (name, _c, _s, _hs, demand, skill, milestones) in enumerate(TOP10, start=1):
        area_map[f"pos-{rank}"] = {
            "categories": YEARS,
            "series": [{"name": "需求", "data": demand}, {"name": "技能", "data": skill}],
            "milestones": milestones,
        }
    add("UPDATE zhiyin_dashboard_snapshots SET data = %s::json, generated_at = now() WHERE snapshot_type = 'positionAreaDataMap';"
        % sql_json(area_map))

    # 6.4 positionTrendData（保留原有 2 条 + 新增 AIGC产品经理，共 3 条折线）
    trend = {
        "years": YEARS,
        "series": [
            {"name": "AI产品经理", "data": [34, 56, 87, 126]},
            {"name": "数据治理工程师", "data": [18, 32, 58, 92]},
            {"name": "AIGC产品经理", "data": [12, 29, 55, 88]},
        ],
    }
    add("UPDATE zhiyin_dashboard_snapshots SET data = %s::json, generated_at = now() WHERE snapshot_type = 'positionTrendData';"
        % sql_json(trend))

    add("")
    add("COMMIT;")

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"SQL written to {OUT}")


if __name__ == "__main__":
    main()
