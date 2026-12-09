-- =====================================================================
-- zhiyin_skills 技能库表：新增四列字段迁移（幂等，可重复执行）
-- ---------------------------------------------------------------------
-- 新增字段：
--   skill_description  TEXT     技能描述
--   skill_category     VARCHAR  技能分类
--   data_source        VARCHAR  数据来源
--   update_time        TIMESTAMP 更新时间
-- 原则：仅新增字段并回填数据，不删除既有列、不清空既有数据。
-- 执行方式：
--   docker exec -i postgres psql -U postgres -d yuxi -f - < backend/scripts/zhiyin_skills_fields.sql
-- =====================================================================

BEGIN;

-- 1) 新增四字段（IF NOT EXISTS 幂等）
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS skill_description TEXT;
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS skill_category VARCHAR(30);
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS data_source VARCHAR(100);
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS update_time TIMESTAMP;

-- 2) 从既有字段回填（description / category / source / updated_at）
UPDATE zhiyin_skills
   SET skill_description = COALESCE(skill_description, description),
       skill_category    = COALESCE(skill_category, category),
       data_source       = COALESCE(data_source, source),
       update_time       = COALESCE(update_time, updated_at, created_at, NOW())
 WHERE skill_description IS NULL
    OR skill_category    IS NULL
    OR data_source       IS NULL
    OR update_time       IS NULL;

-- 3) 为仍未填写的技能补充合理默认值（按技能名关键词归类）
UPDATE zhiyin_skills
   SET skill_category = CASE
       WHEN name ~ '机器人|ROS|SLAM|示教|遥操作|运动控制|仿真|MoveIt|Isaac|MuJoCo|Gazebo|嵌入式|动作捕捉' THEN '机器人'
       WHEN name ~ '医疗|DICOM|HIPAA' THEN '医疗AI'
       WHEN name ~ '教育|学习分析|教育理论' THEN '教育'
       WHEN name ~ 'PRD|策划|增长|业务建模|业务分析|客户沟通|行业知识|案例分析|PPT|变革管理|A/B测试|BI工具|内容策划' THEN '产品与商业'
       WHEN name ~ '标注|数据增强|质量过滤|去重|质检|数据准备|偏好数据' THEN '数据工程'
       WHEN name ~ '架构|云服务|部署|性能调优|可观测性|可视化|边缘部署|WebAssembly|成本优化|成本控制|监控告警|资源调度|私有化部署|大模型选型' THEN '工程化'
       WHEN name ~ '风控|特征工程|时序|图神经' THEN '风控与算法'
       ELSE 'AI应用'
   END
 WHERE skill_category IS NULL OR skill_category = '';

UPDATE zhiyin_skills
   SET skill_description = name || ' 属于 ' || COALESCE(skill_category, 'AI应用') || ' 领域的专业技能，用于支撑智能应用研发、工程落地与人才匹配分析。'
 WHERE skill_description IS NULL OR skill_description = '';

UPDATE zhiyin_skills
   SET data_source = '系统内置'
 WHERE data_source IS NULL OR data_source = '';

UPDATE zhiyin_skills
   SET update_time = NOW()
 WHERE update_time IS NULL;

COMMIT;
