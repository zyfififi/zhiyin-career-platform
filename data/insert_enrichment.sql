-- ============================================================
-- 7 个新岗位 evolution 重建 + Top4 相似老岗位技能丰富化
-- 目标：
--   1) 新岗位 evolution 只有 2026（5+ 项 all-new）；2023-25 强制空
--   2) 与新岗位 Top4 相似的「老岗位」每张卡片显示 2-3 个共享技能
-- ============================================================

-- === A. 7 个新岗位的 evolution JSON 重建 ===
-- 这些是 2026 才出现的「新兴岗位」，2023-2025 强制空，2026 集中 5+ 项 all-new

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "Agent编排", "status": "new"}, {"name": "LangGraph", "status": "new"}, {"name": "工具调用", "status": "new"}, {"name": "MCP", "status": "new"}, {"name": "RAG", "status": "new"}, {"name": "Python", "status": "new"}, {"name": "LangChain", "status": "new"}, {"name": "提示词工程", "status": "new"}]}}' WHERE `id` = -1;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "RAG", "status": "new"}, {"name": "向量数据库", "status": "new"}, {"name": "Embedding", "status": "new"}, {"name": "Hybrid检索", "status": "new"}, {"name": "重排模型", "status": "new"}, {"name": "Milvus", "status": "new"}, {"name": "Qdrant", "status": "new"}, {"name": "LLM API", "status": "new"}]}}' WHERE `id` = -2;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "vLLM", "status": "new"}, {"name": "TensorRT", "status": "new"}, {"name": "CUDA", "status": "new"}, {"name": "KV-cache", "status": "new"}, {"name": "模型量化", "status": "new"}, {"name": "Triton", "status": "new"}, {"name": "Speculative Decoding", "status": "new"}, {"name": "C++", "status": "new"}]}}' WHERE `id` = -3;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "RLHF", "status": "new"}, {"name": "DPO", "status": "new"}, {"name": "红队评估", "status": "new"}, {"name": "Prompt注入", "status": "new"}, {"name": "Constitutional AI", "status": "new"}, {"name": "内容审核", "status": "new"}, {"name": "数据脱敏", "status": "new"}, {"name": "对抗鲁棒性", "status": "new"}]}}' WHERE `id` = -4;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "NeRF", "status": "new"}, {"name": "实时渲染", "status": "new"}, {"name": "ASR", "status": "new"}, {"name": "TTS", "status": "new"}, {"name": "数字人", "status": "new"}, {"name": "音素对齐", "status": "new"}, {"name": "多模态交互", "status": "new"}, {"name": "情感驱动", "status": "new"}]}}' WHERE `id` = -5;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "行业微调", "status": "new"}, {"name": "知识图谱", "status": "new"}, {"name": "垂域RAG", "status": "new"}, {"name": "领域数据", "status": "new"}, {"name": "私有化部署", "status": "new"}, {"name": "合规审查", "status": "new"}, {"name": "Python", "status": "new"}, {"name": "提示词工程", "status": "new"}]}}' WHERE `id` = -6;

UPDATE `zhiyin_positions` SET `evolution` = '{"timeline": ["2023", "2024", "2025", "2026"], "skills": {"2023": [], "2024": [], "2025": [], "2026": [{"name": "Self-Instruct", "status": "new"}, {"name": "Evol-Instruct", "status": "new"}, {"name": "数据合成", "status": "new"}, {"name": "质量评估", "status": "new"}, {"name": "Constitutional AI", "status": "new"}, {"name": "数据增强", "status": "new"}, {"name": "去重算法", "status": "new"}, {"name": "多模态合成", "status": "new"}]}}' WHERE `id` = -7;

-- === B. 为 Top4 相似老岗位补 core 技能 ===
-- 选技能的原则：在新岗位的 core/plus 集合内 + 不在老岗位已有 core/plus 中
-- sort_order 取小值（0/1/2），让 subSkillMap 在相似卡片上先展示它们
-- UNIQUE(position_id, skill_id) 已存在的行会被 INSERT IGNORE 跳过

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (1, (SELECT id FROM zhiyin_skills WHERE name = 'LangGraph' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (1, (SELECT id FROM zhiyin_skills WHERE name = '工具调用' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (1, (SELECT id FROM zhiyin_skills WHERE name = 'MCP' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (3, (SELECT id FROM zhiyin_skills WHERE name = 'Agent编排' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (3, (SELECT id FROM zhiyin_skills WHERE name = '工具调用' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (3, (SELECT id FROM zhiyin_skills WHERE name = 'LangGraph' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (38, (SELECT id FROM zhiyin_skills WHERE name = 'Agent编排' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (38, (SELECT id FROM zhiyin_skills WHERE name = '工具调用' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (38, (SELECT id FROM zhiyin_skills WHERE name = 'LangGraph' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = '工具调用' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = 'LangGraph' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = 'MCP' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (32, (SELECT id FROM zhiyin_skills WHERE name = 'Hybrid检索' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (32, (SELECT id FROM zhiyin_skills WHERE name = '重排模型' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (61, (SELECT id FROM zhiyin_skills WHERE name = 'Hybrid检索' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (61, (SELECT id FROM zhiyin_skills WHERE name = '重排模型' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = '向量数据库' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = 'Embedding' LIMIT 1), 'core', 4, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (25, (SELECT id FROM zhiyin_skills WHERE name = '向量数据库' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (25, (SELECT id FROM zhiyin_skills WHERE name = 'Hybrid检索' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (56, (SELECT id FROM zhiyin_skills WHERE name = '向量数据库' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (56, (SELECT id FROM zhiyin_skills WHERE name = 'Hybrid检索' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (7, (SELECT id FROM zhiyin_skills WHERE name = 'vLLM' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (7, (SELECT id FROM zhiyin_skills WHERE name = 'TensorRT' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (28, (SELECT id FROM zhiyin_skills WHERE name = 'vLLM' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (28, (SELECT id FROM zhiyin_skills WHERE name = 'TensorRT' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (28, (SELECT id FROM zhiyin_skills WHERE name = '模型量化' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (59, (SELECT id FROM zhiyin_skills WHERE name = 'vLLM' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (59, (SELECT id FROM zhiyin_skills WHERE name = 'TensorRT' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (59, (SELECT id FROM zhiyin_skills WHERE name = '模型量化' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (16, (SELECT id FROM zhiyin_skills WHERE name = 'CUDA' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (16, (SELECT id FROM zhiyin_skills WHERE name = 'TensorRT' LIMIT 1), 'core', 1, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (17, (SELECT id FROM zhiyin_skills WHERE name = 'RLHF' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (17, (SELECT id FROM zhiyin_skills WHERE name = 'DPO' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (17, (SELECT id FROM zhiyin_skills WHERE name = 'Constitutional AI' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (49, (SELECT id FROM zhiyin_skills WHERE name = 'RLHF' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (49, (SELECT id FROM zhiyin_skills WHERE name = 'DPO' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (49, (SELECT id FROM zhiyin_skills WHERE name = 'Constitutional AI' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = 'DPO' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = 'Prompt注入' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = '红队评估' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = 'DPO' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = 'Prompt注入' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = '红队评估' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (35, (SELECT id FROM zhiyin_skills WHERE name = 'RLHF' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (35, (SELECT id FROM zhiyin_skills WHERE name = 'DPO' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (35, (SELECT id FROM zhiyin_skills WHERE name = '红队评估' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (22, (SELECT id FROM zhiyin_skills WHERE name = 'TTS' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (22, (SELECT id FROM zhiyin_skills WHERE name = 'ASR' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (22, (SELECT id FROM zhiyin_skills WHERE name = '数字人' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (53, (SELECT id FROM zhiyin_skills WHERE name = 'TTS' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (53, (SELECT id FROM zhiyin_skills WHERE name = 'ASR' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (53, (SELECT id FROM zhiyin_skills WHERE name = '数字人' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (19, (SELECT id FROM zhiyin_skills WHERE name = '实时渲染' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (19, (SELECT id FROM zhiyin_skills WHERE name = '数字人' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (19, (SELECT id FROM zhiyin_skills WHERE name = 'NeRF' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (51, (SELECT id FROM zhiyin_skills WHERE name = '实时渲染' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (51, (SELECT id FROM zhiyin_skills WHERE name = '数字人' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (51, (SELECT id FROM zhiyin_skills WHERE name = 'NeRF' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (1, (SELECT id FROM zhiyin_skills WHERE name = '知识图谱' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (1, (SELECT id FROM zhiyin_skills WHERE name = '垂域RAG' LIMIT 1), 'core', 4, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = '知识图谱' LIMIT 1), 'core', 5, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (77, (SELECT id FROM zhiyin_skills WHERE name = '垂域RAG' LIMIT 1), 'core', 6, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (33, (SELECT id FROM zhiyin_skills WHERE name = '垂域RAG' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (33, (SELECT id FROM zhiyin_skills WHERE name = '知识图谱' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (33, (SELECT id FROM zhiyin_skills WHERE name = '私有化部署' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (62, (SELECT id FROM zhiyin_skills WHERE name = '垂域RAG' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (62, (SELECT id FROM zhiyin_skills WHERE name = '知识图谱' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (62, (SELECT id FROM zhiyin_skills WHERE name = '私有化部署' LIMIT 1), 'core', 2, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (23, (SELECT id FROM zhiyin_skills WHERE name = 'Self-Instruct' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (23, (SELECT id FROM zhiyin_skills WHERE name = 'Evol-Instruct' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (23, (SELECT id FROM zhiyin_skills WHERE name = '去重算法' LIMIT 1), 'core', 2, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (23, (SELECT id FROM zhiyin_skills WHERE name = '数据合成' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (23, (SELECT id FROM zhiyin_skills WHERE name = '质量评估' LIMIT 1), 'core', 4, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (54, (SELECT id FROM zhiyin_skills WHERE name = 'Self-Instruct' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (54, (SELECT id FROM zhiyin_skills WHERE name = 'Evol-Instruct' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (54, (SELECT id FROM zhiyin_skills WHERE name = '去重算法' LIMIT 1), 'core', 2, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (54, (SELECT id FROM zhiyin_skills WHERE name = '数据合成' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (54, (SELECT id FROM zhiyin_skills WHERE name = '质量评估' LIMIT 1), 'core', 4, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = 'Self-Instruct' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = 'Evol-Instruct' LIMIT 1), 'core', 4, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (18, (SELECT id FROM zhiyin_skills WHERE name = '数据合成' LIMIT 1), 'core', 5, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = 'Self-Instruct' LIMIT 1), 'core', 3, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = 'Evol-Instruct' LIMIT 1), 'core', 4, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (50, (SELECT id FROM zhiyin_skills WHERE name = '数据合成' LIMIT 1), 'core', 5, 0.85, NOW());

INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (66, (SELECT id FROM zhiyin_skills WHERE name = '数据增强' LIMIT 1), 'core', 0, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (66, (SELECT id FROM zhiyin_skills WHERE name = '去重算法' LIMIT 1), 'core', 1, 0.85, NOW());
INSERT IGNORE INTO `zhiyin_position_skills` (`position_id`, `skill_id`, `skill_role`, `sort_order`, `weight`, `created_at`) VALUES (66, (SELECT id FROM zhiyin_skills WHERE name = '数据合成' LIMIT 1), 'core', 2, 0.85, NOW());

-- 共 88 条 INSERT IGNORE（重复 UNIQUE 自动跳过）