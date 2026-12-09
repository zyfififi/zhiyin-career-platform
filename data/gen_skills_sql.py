# -*- coding: utf-8 -*-
"""为 7 个新岗位 INSERT 核心/加分技能到 zhiyin_skills + zhiyin_position_skills。

策略：
- zhiyin_skills 表 name 唯一，INSERT IGNORE 跳过已存在
- zhiyin_position_skills (position_id, skill_id) 唯一，INSERT IGNORE 跳过
- 用 position_id 整数（我之前插入用了 -1~-7 负 id），FK 引用 zhiyin_positions.id
"""
from pathlib import Path

# 13 个需要新增的技能（INSERT IGNORE 已存在的会跳过）
NEW_SKILLS = [
    ("LangGraph", "AI技术能力", "LangGraph 多 Agent 编排框架"),
    ("MCP", "LLM应用能力", "Model Context Protocol，Agent 与外部工具的标准协议"),
    ("工具调用", "LLM应用能力", "Function Calling / Tool Use"),
    ("数字人", "AIGC", "实时虚拟数字人形象与驱动"),
    ("行业微调", "LLM应用能力", "垂直行业领域微调"),
    ("垂域RAG", "LLM应用能力", "垂直领域检索增强生成"),
    ("领域数据", "数据能力", "行业领域数据准备与治理"),
    ("合规审查", "数据能力", "行业合规与隐私保护"),
    ("数据合成", "数据能力", "AI 训练数据合成与增广"),
    ("多模态合成", "数据能力", "多模态数据合成"),
    ("音素对齐", "AIGC", "语音-唇形音素对齐"),
    ("多模态交互", "AIGC", "多模态人机交互"),
    ("情感驱动", "AIGC", "情感识别与表情驱动"),
]

# 7 个岗位的技能矩阵 (position_id, skill_name, skill_role, sort_order)
# position_id 是我之前 INSERT 时用的负 id -1~-7
POSITION_SKILLS = [
    # -1 AI Agent 应用架构师
    (-1, "Agent编排", "core", 1),
    (-1, "LangGraph", "core", 2),
    (-1, "工具调用", "core", 3),
    (-1, "MCP", "core", 4),
    (-1, "RAG", "core", 5),
    (-1, "Python", "plus", 6),
    (-1, "LangChain", "plus", 7),
    (-1, "提示词工程", "plus", 8),
    # -2 企业知识库 RAG 架构师
    (-2, "RAG", "core", 1),
    (-2, "向量数据库", "core", 2),
    (-2, "Embedding", "core", 3),
    (-2, "Hybrid检索", "core", 4),
    (-2, "重排模型", "core", 5),
    (-2, "Milvus", "plus", 6),
    (-2, "Qdrant", "plus", 7),
    (-2, "LLM API", "plus", 8),
    # -3 LLM 推理服务工程师
    (-3, "vLLM", "core", 1),
    (-3, "TensorRT", "core", 2),
    (-3, "CUDA", "core", 3),
    (-3, "KV-cache", "core", 4),
    (-3, "模型量化", "core", 5),
    (-3, "Triton", "plus", 6),
    (-3, "Speculative Decoding", "plus", 7),
    (-3, "C++", "plus", 8),
    # -4 AI 安全对齐工程师
    (-4, "RLHF", "core", 1),
    (-4, "DPO", "core", 2),
    (-4, "红队评估", "core", 3),
    (-4, "Prompt注入", "core", 4),
    (-4, "Constitutional AI", "core", 5),
    (-4, "内容审核", "plus", 6),
    (-4, "数据脱敏", "plus", 7),
    (-4, "对抗鲁棒性", "plus", 8),
    # -5 数字人研发工程师
    (-5, "NeRF", "core", 1),
    (-5, "实时渲染", "core", 2),
    (-5, "ASR", "core", 3),
    (-5, "TTS", "core", 4),
    (-5, "数字人", "core", 5),
    (-5, "音素对齐", "plus", 6),
    (-5, "多模态交互", "plus", 7),
    (-5, "情感驱动", "plus", 8),
    # -6 行业大模型落地工程师
    (-6, "行业微调", "core", 1),
    (-6, "知识图谱", "core", 2),
    (-6, "垂域RAG", "core", 3),
    (-6, "领域数据", "core", 4),
    (-6, "私有化部署", "core", 5),
    (-6, "合规审查", "plus", 6),
    (-6, "Python", "plus", 7),
    (-6, "提示词工程", "plus", 8),
    # -7 AI 数据合成工程师
    (-7, "Self-Instruct", "core", 1),
    (-7, "Evol-Instruct", "core", 2),
    (-7, "数据合成", "core", 3),
    (-7, "质量评估", "core", 4),
    (-7, "Constitutional AI", "core", 5),
    (-7, "数据增强", "plus", 6),
    (-7, "去重算法", "plus", 7),
    (-7, "多模态合成", "plus", 8),
]


def sql_escape(v):
    s = str(v).replace("\\", "\\\\").replace("'", "\\'")
    return f"'{s}'"


def main():
    lines = [
        "-- 7 个新岗位的核心技能 + 加分技能补齐",
        "-- 仅 INSERT：13 个新技能到 zhiyin_skills（已存在的 INSERT IGNORE 跳过）",
        "-- + 56 条 zhiyin_position_skills 关联",
        "",
    ]
    # 1) 新技能
    lines.append("-- === zhiyin_skills: 13 个新技能 ===")
    lines.append("SET @inserted_skills = 0;")
    for name, cat, desc in NEW_SKILLS:
        sql = (
            f"INSERT IGNORE INTO `zhiyin_skills` "
            f"(`name`, `category`, `description`, `skill_category`, `skill_description`, "
            f"`data_source`, `source`, `created_at`) VALUES "
            f"({sql_escape(name)}, {sql_escape(cat)}, {sql_escape(desc)}, "
            f"{sql_escape(cat)}, {sql_escape(desc)}, "
            f"{sql_escape('skill-clustering')}, {sql_escape('skill-clustering')}, NOW());"
        )
        lines.append(sql)
    lines.append("")

    # 2) 关联
    lines.append("-- === zhiyin_position_skills: 56 条关联 ===")
    for pos_id, skill_name, role, sort_order in POSITION_SKILLS:
        # 用子查询取 skill_id（INSERT IGNORE 跳过已存在的 (position_id, skill_id)）
        sql = (
            f"INSERT IGNORE INTO `zhiyin_position_skills` "
            f"(`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES "
            f"({pos_id}, "
            f"(SELECT id FROM zhiyin_skills WHERE name = {sql_escape(skill_name)} LIMIT 1), "
            f"{sql_escape(role)}, {sort_order}, 0.85, NOW());"
        )
        lines.append(sql)
    lines.append("")

    out = Path("insert_skills.sql")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成 insert_skills.sql：{len(NEW_SKILLS)} 个新技能 + {len(POSITION_SKILLS)} 条关联")


if __name__ == "__main__":
    main()