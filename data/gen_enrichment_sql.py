# -*- coding: utf-8 -*-
"""为 7 个新岗位 + Top4 相似老岗位生成 DB 调整 SQL。

两件事：
A. UPDATE zhiyin_positions.evolution JSON：
   - 7 个新岗位的 evolution.skills 只保留 2026（5+ 项全部 new）；
     2023/2024/2025 强制置空数组（这些岗位本身就是 2026 才出现的「新兴岗位」）
   - timeline 字段也只保留 ["2026"]
   - 其余字段不动

B. INSERT IGNORE INTO zhiyin_position_skills：
   - 给 Top4 相似老岗位补 1-2 个「核心」技能，这些技能：
       · 出现在对应新岗位的 core/plus 集合中
       · 不在该老岗位已有的 core/plus 集合中（避免 UNIQUE 冲突）
       · sort_order 取小值（0/1/2），让 subSkillMap 在卡片上先展示它们
"""
from pathlib import Path
import json


# === A. 7 个新岗位的 evolution JSON 重建 ===
# 每个岗位的 2026 技能 = core + plus，状态全部 new
POSITIONS_EVOLUTION = {
    # id=-1 AI Agent 应用架构师
    -1: {
        "core": ["Agent编排", "LangGraph", "工具调用", "MCP", "RAG"],
        "plus": ["Python", "LangChain", "提示词工程"],
    },
    # id=-2 企业知识库 RAG 架构师
    -2: {
        "core": ["RAG", "向量数据库", "Embedding", "Hybrid检索", "重排模型"],
        "plus": ["Milvus", "Qdrant", "LLM API"],
    },
    # id=-3 LLM 推理服务工程师
    -3: {
        "core": ["vLLM", "TensorRT", "CUDA", "KV-cache", "模型量化"],
        "plus": ["Triton", "Speculative Decoding", "C++"],
    },
    # id=-4 AI 安全对齐工程师
    -4: {
        "core": ["RLHF", "DPO", "红队评估", "Prompt注入", "Constitutional AI"],
        "plus": ["内容审核", "数据脱敏", "对抗鲁棒性"],
    },
    # id=-5 数字人研发工程师
    -5: {
        "core": ["NeRF", "实时渲染", "ASR", "TTS", "数字人"],
        "plus": ["音素对齐", "多模态交互", "情感驱动"],
    },
    # id=-6 行业大模型落地工程师
    -6: {
        "core": ["行业微调", "知识图谱", "垂域RAG", "领域数据", "私有化部署"],
        "plus": ["合规审查", "Python", "提示词工程"],
    },
    # id=-7 AI 数据合成工程师
    -7: {
        "core": ["Self-Instruct", "Evol-Instruct", "数据合成", "质量评估", "Constitutional AI"],
        "plus": ["数据增强", "去重算法", "多模态合成"],
    },
}


# === B. Top4 相似老岗位的额外 core 技能 ===
# 格式：(old_position_id, [(skill_name, sort_order), ...])
# 每条技能必须：
#   1. 在对应新岗位的 core+plus 集合内
#   2. 不在老岗位现有 core/plus 中（脚本假定；UNIQUE 兜底）
ADDITIONS = [
    # -- AI Agent 应用架构师 (-1) Top4: AI应用工程师, AI Agent工程师, 大模型应用工程师, 行业大模型落地工程师 --
    # AI Agent工程师 (id=1)
    (1, [("LangGraph", 0), ("工具调用", 1), ("MCP", 2)]),
    # 大模型应用工程师 (id=3, 38 两个)
    (3, [("Agent编排", 0), ("工具调用", 1), ("LangGraph", 2)]),
    (38, [("Agent编排", 0), ("工具调用", 1), ("LangGraph", 2)]),
    # AI应用工程师 (id=77)
    (77, [("工具调用", 0), ("LangGraph", 1), ("MCP", 2)]),

    # -- 企业知识库 RAG 架构师 (-2) Top4: RAG工程师, 向量数据库工程师, AI应用工程师, 知识图谱工程师 --
    # RAG工程师 (id=4, 39) — 已有所有相关技能在 core/plus 里，跳过
    # 向量数据库工程师 (id=32, 61)
    (32, [("Hybrid检索", 0), ("重排模型", 1)]),
    (61, [("Hybrid检索", 0), ("重排模型", 1)]),
    # AI应用工程师 (id=77) — 已加，再补 2 个 RAG 方向
    (77, [("向量数据库", 3), ("Embedding", 4)]),
    # 知识图谱工程师 (id=25, 56)
    (25, [("向量数据库", 0), ("Hybrid检索", 1)]),
    (56, [("向量数据库", 0), ("Hybrid检索", 1)]),

    # -- LLM 推理服务工程师 (-3) Top4: 大模型推理优化工程师, 大模型训练工程师, 智能驾驶算法工程师, 机器人软件工程师 --
    # 大模型推理优化工程师 (id=8, 42) — 已有核心技能
    # 大模型训练工程师 (id=7)
    (7, [("vLLM", 0), ("TensorRT", 1)]),
    # 智能驾驶算法工程师 (id=28, 59)
    (28, [("vLLM", 0), ("TensorRT", 1), ("模型量化", 2)]),
    (59, [("vLLM", 0), ("TensorRT", 1), ("模型量化", 2)]),
    # 机器人软件工程师 (id=16)
    (16, [("CUDA", 0), ("TensorRT", 1)]),

    # -- AI 安全对齐工程师 (-4) Top4: AI安全工程师, 大模型对齐工程师, AI 数据合成工程师(新), AI训练师 --
    # AI安全工程师 (id=17, 49)
    (17, [("RLHF", 0), ("DPO", 1), ("Constitutional AI", 2)]),
    (49, [("RLHF", 0), ("DPO", 1), ("Constitutional AI", 2)]),
    # 大模型对齐工程师 (id=18, 50) — RLHF 已有，补其他
    (18, [("DPO", 0), ("Prompt注入", 1), ("红队评估", 2)]),
    (50, [("DPO", 0), ("Prompt注入", 1), ("红队评估", 2)]),
    # AI训练师 (id=35)
    (35, [("RLHF", 0), ("DPO", 1), ("红队评估", 2)]),

    # -- 数字人研发工程师 (-5) Top4: 数字人工程师, 语音算法工程师 --
    # 数字人工程师 (id=22, 53)
    (22, [("TTS", 0), ("ASR", 1), ("数字人", 2)]),
    (53, [("TTS", 0), ("ASR", 1), ("数字人", 2)]),
    # 语音算法工程师 (id=19, 51)
    (19, [("实时渲染", 0), ("数字人", 1), ("NeRF", 2)]),
    (51, [("实时渲染", 0), ("数字人", 1), ("NeRF", 2)]),

    # -- 行业大模型落地工程师 (-6) Top4: AI Agent 应用架构师(新), AI Agent工程师, AI应用工程师, AI解决方案架构师 --
    # AI Agent工程师 (id=1) — 已加过，再补 2 个行业方向
    (1, [("知识图谱", 3), ("垂域RAG", 4)]),
    # AI应用工程师 (id=77) — 已加过，再补 2 个行业方向
    (77, [("知识图谱", 5), ("垂域RAG", 6)]),
    # AI解决方案架构师 (id=33, 62)
    (33, [("垂域RAG", 0), ("知识图谱", 1), ("私有化部署", 2)]),
    (62, [("垂域RAG", 0), ("知识图谱", 1), ("私有化部署", 2)]),

    # -- AI 数据合成工程师 (-7) Top4: 数据合成工程师, AI 安全对齐工程师(新), 大模型对齐工程师, 具身数据采集工程师 --
    # 数据合成工程师 (id=23, 54) — Self-Instruct/Evol-Instruct/去重算法 在 plus；要展示得加 core
    # INSERT IGNORE 会跳过唯一冲突的，所以重复名不会出现
    (23, [("Self-Instruct", 0), ("Evol-Instruct", 1), ("去重算法", 2),
          ("数据合成", 3), ("质量评估", 4)]),
    (54, [("Self-Instruct", 0), ("Evol-Instruct", 1), ("去重算法", 2),
          ("数据合成", 3), ("质量评估", 4)]),
    # 大模型对齐工程师 (id=18, 50) — Constitutional AI 在 plus，再补其他
    (18, [("Self-Instruct", 3), ("Evol-Instruct", 4), ("数据合成", 5)]),
    (50, [("Self-Instruct", 3), ("Evol-Instruct", 4), ("数据合成", 5)]),
    # 具身数据采集工程师 (id=66)
    (66, [("数据增强", 0), ("去重算法", 1), ("数据合成", 2)]),
]


def sql_escape(v):
    """SQL 字符串字面量转义（仅处理单引号与反斜杠）"""
    s = str(v).replace("\\", "\\\\").replace("'", "\\'")
    return f"'{s}'"


def gen_evolution_sql():
    """A) 重建 7 个新岗位的 evolution JSON：只保留 2026，技能全 new"""
    lines = ["-- === A. 7 个新岗位的 evolution JSON 重建 ==="]
    lines.append("-- 这些是 2026 才出现的「新兴岗位」，2023-2025 强制空，2026 集中 5+ 项 all-new")
    lines.append("")
    for pid, spec in POSITIONS_EVOLUTION.items():
        core, plus = spec["core"], spec["plus"]
        all_skills_2026 = (
            [{"name": s, "status": "new"} for s in core]
            + [{"name": s, "status": "new"} for s in plus]
        )
        ev_obj = {
            "timeline": ["2023", "2024", "2025", "2026"],
            "skills": {
                "2023": [],
                "2024": [],
                "2025": [],
                "2026": all_skills_2026,
            },
        }
        ev_json = json.dumps(ev_obj, ensure_ascii=False)
        # MySQL JSON 列：直接传 JSON 字面量，外面再套一层单引号
        sql = (
            f"UPDATE `zhiyin_positions` "
            f"SET `evolution` = '{ev_json}' "
            f"WHERE `id` = {pid};"
        )
        lines.append(sql)
        lines.append("")
    return lines


def gen_skill_addition_sql():
    """B) 为 Top4 相似老岗位 INSERT 额外 core 技能（UNIQUE 兜底，重复会自动跳过）"""
    lines = ["-- === B. 为 Top4 相似老岗位补 core 技能 ==="]
    lines.append("-- 选技能的原则：在新岗位的 core/plus 集合内 + 不在老岗位已有 core/plus 中")
    lines.append("-- sort_order 取小值（0/1/2），让 subSkillMap 在相似卡片上先展示它们")
    lines.append("-- UNIQUE(position_id, skill_id) 已存在的行会被 INSERT IGNORE 跳过")
    lines.append("")
    total = 0
    for pos_id, items in ADDITIONS:
        for skill_name, sort_order in items:
            sql = (
                f"INSERT IGNORE INTO `zhiyin_position_skills` "
                f"(`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES "
                f"({pos_id}, "
                f"(SELECT id FROM zhiyin_skills WHERE name = {sql_escape(skill_name)} LIMIT 1), "
                f"'core', {sort_order}, 0.85, NOW());"
            )
            lines.append(sql)
            total += 1
        lines.append("")
    lines.append(f"-- 共 {total} 条 INSERT IGNORE（重复 UNIQUE 自动跳过）")
    return lines


def main():
    all_lines = []
    all_lines.append("-- ============================================================")
    all_lines.append("-- 7 个新岗位 evolution 重建 + Top4 相似老岗位技能丰富化")
    all_lines.append("-- 目标：")
    all_lines.append("--   1) 新岗位 evolution 只有 2026（5+ 项 all-new）；2023-25 强制空")
    all_lines.append("--   2) 与新岗位 Top4 相似的「老岗位」每张卡片显示 2-3 个共享技能")
    all_lines.append("-- ============================================================")
    all_lines.append("")
    all_lines.extend(gen_evolution_sql())
    all_lines.extend(gen_skill_addition_sql())

    out = Path("insert_enrichment.sql")
    out.write_text("\n".join(all_lines), encoding="utf-8")
    print(f"已生成 insert_enrichment.sql")
    print(f"  - {len(POSITIONS_EVOLUTION)} 个新岗位 evolution UPDATE")
    print(f"  - {sum(len(items) for _, items in ADDITIONS)} 条 zhiyin_position_skills INSERT IGNORE")


if __name__ == "__main__":
    main()