-- ============================================================
-- 职引(zhiyin) 简历解析模块新表迁移
-- 来源：22.md（简历解析编辑保存 + 人岗匹配规则引擎）
-- 日期：2026-08-09
-- 说明：仅新建数据表，不删除、不清空任何既有表与数据。
--       幂等：IF NOT EXISTS，可重复执行。
-- 执行：MSYS_NO_PATHCONV=1 docker exec -i postgres psql -U postgres -d yuxi -v ON_ERROR_STOP=1 < backend/scripts/zhiyin_resumes.sql
-- ============================================================
BEGIN;

CREATE TABLE IF NOT EXISTS zhiyin_resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,                 -- 关联 Postgres User.id
    task_id VARCHAR(32),             -- 简历解析任务 ID
    resume_id VARCHAR(100) UNIQUE,   -- 简历记录 ID（uuid4().hex[:12]）
    name VARCHAR(100),
    basic_info JSONB DEFAULT '{}'::jsonb,
    full_data  JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_zhiyin_resumes_user ON zhiyin_resumes(user_id);

COMMIT;
