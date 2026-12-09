# 职引 · 技能库数据表说明（zhiyin_skills）

> 同步对象：前后端组员 / 数据同步
> 更新时间：2026-08-09
> 涉及页面：`/zhiyin/data-source/skill`（技能库）
> 数据库：PostgreSQL 16（库名 `yuxi`）

---

## 1. 数据表完整结构

表名：`zhiyin_skills`（技能表，共 **314** 条记录）

| 字段名 | 类型 | 可空 | 说明 |
| --- | --- | --- | --- |
| id | integer | 否 | 主键，自增 |
| name | varchar(50) | 否 | 技能名称（唯一约束） |
| category | varchar(30) | 是 | 技能分类（兼容旧字段） |
| description | text | 是 | 技能描述（兼容旧字段） |
| heat | integer | 是 | 热度 |
| source | varchar(100) | 是 | 数据来源（兼容旧字段） |
| aliases | json / jsonb | 是 | 别名列表 |
| **skill_description** | **text** | 是 | **技能描述（标准字段，本次新增）** |
| **skill_category** | **varchar(30)** | 是 | **技能分类（标准字段，本次新增）** |
| **data_source** | **varchar(100)** | 是 | **数据来源（标准字段，本次新增）** |
| **update_time** | **timestamp** | 是 | **更新时间（标准字段，本次新增）** |
| created_at | timestamp | 是 | 创建时间 |
| updated_at | timestamp | 是 | 更新时间（兼容旧字段） |

索引：

- `zhiyin_skills_pkey` — 主键 `id`
- `zhiyin_skills_name_key` — 唯一约束 `name`

外键引用（本表被关联）：

- `zhiyin_job_skills.skill_id` → `zhiyin_skills(id)`（ON DELETE CASCADE）
- `zhiyin_position_skills.skill_id` → `zhiyin_skills(id)`（ON DELETE CASCADE）

---

## 2. 本次新增四个字段的修改说明

### 2.1 背景

技能库列表页需要展示「技能描述 / 技能分类 / 数据来源 / 更新时间」四列。原表只有 `description / category / source / updated_at`（兼容字段），且后导入的 167 条技能这些字段全部为空，导致页面四列空白。本次新增标准字段并回填数据。

### 2.2 变更内容

1. **新增四列**（幂等 `ALTER TABLE ... IF NOT EXISTS`）：

```sql
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS skill_description TEXT;
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS skill_category VARCHAR(30);
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS data_source VARCHAR(100);
ALTER TABLE zhiyin_skills ADD COLUMN IF NOT EXISTS update_time TIMESTAMP;
```

2. **从旧字段回填**（已有 147 条技能的描述/分类/来源/更新时间原样迁入新字段）：

```sql
UPDATE zhiyin_skills
   SET skill_description = COALESCE(skill_description, description),
       skill_category    = COALESCE(skill_category, category),
       data_source       = COALESCE(data_source, source),
       update_time       = COALESCE(update_time, updated_at, created_at, NOW())
 WHERE skill_description IS NULL
    OR skill_category    IS NULL
    OR data_source       IS NULL
    OR update_time       IS NULL;
```

3. **为缺失的 167 条技能补充合理默认值**：
   - `skill_category`：按技能名关键词归类（机器人 / 医疗AI / 教育 / 产品与商业 / 数据工程 / 工程化 / 风控与算法 / AI应用 兜底）；
   - `skill_description`：`'{name} 属于 {分类} 领域的专业技能，用于支撑智能应用研发、工程落地与人才匹配分析。'`；
   - `data_source`：默认 `系统内置`；
   - `update_time`：回填 `updated_at`，为空则取 `created_at`，仍为空取 `NOW()`。

4. **原则**：仅新增字段并回填，**未删除任何既有列、未清空任何既有数据**。

> 迁移脚本：`backend/scripts/zhiyin_skills_fields.sql`（幂等，可重复执行）
> 运行时演进：`manager.py ensure_zhiyin_schema` 已同步新增列定义与幂等 ALTER（新装环境建表自带四列）

---

## 3. 配套后端接口返回字段说明

接口：`GET /api/zhiyin/data-sources/skill?page=1&page_size=100`

返回（`items[]` 每项字段，标准字段为主，旧字段兼容保留）：

| 返回字段 | 来源 | 说明 |
| --- | --- | --- |
| id | 数据库 `id` | 形如 `s-001` |
| name | `name` | 技能名称 |
| **skill_category** | `skill_category`（回退 `category`） | 技能分类 |
| **skill_description** | `skill_description`（回退 `description`） | 技能描述 |
| **data_source** | `data_source`（回退 `source`） | 数据来源 |
| **update_time** | `update_time`（回退 `updated_at`） | 更新时间（ISO 格式字符串） |
| heat | `heat` | 热度 |
| category / description / source / updateTime | 旧字段 | 兼容保留，老消费方仍可读取 |

写接口（均需登录鉴权）：

- `POST /api/zhiyin/data-sources/skill` — 新增技能，body 用 `name / skill_description / skill_category / data_source`（兼容 `description / category / source`）；
- `PATCH /api/zhiyin/data-sources/skill/{id}` — 编辑技能，同上；后端会同步写新字段与旧字段（`category/description/source`），保证全景雷达等旧逻辑仍可用；
- `DELETE /api/zhiyin/data-sources/skill/{id}` — 删除技能。

---

## 4. 前端表格变更说明

文件：`web/src/views/zhiyin/DataSource/skill.vue`

| 列 | 绑定字段 | 说明 |
| --- | --- | --- |
| 技能名称 | `name` | 未变 |
| 技能描述 | `skill_description` | 由 `description` 改为标准字段，`show-overflow-tooltip` 保留 |
| 技能分类 | `skill_category` | 由 `category` 改为标准字段 |
| 数据来源 | `data_source` | 由 `row.source` 改为标准字段；来源图标映射新增「系统内置」 |
| 更新时间 | `update_time` | 由 `updateTime` 改为标准字段，`fmtTime()` 格式化为 `YYYY-MM-DD HH:mm:ss`，空值显示 `—` |
| 操作 | — | 编辑 / 删除按钮，未变 |

新增/编辑弹窗表单字段同步改为 `name / skill_description / skill_category / data_source`。

布局与分页：列数增加，`min-width` 已按需设置，分页组件与「操作」列 `fixed="right"` 均未改动，不影响原有功能。

---

## 5. 验证方式

```bash
# 1. 表结构与数据完整性
docker exec postgres psql -U postgres -d yuxi -c "\d zhiyin_skills"
docker exec postgres psql -U postgres -d yuxi -c "SELECT count(*) FILTER (WHERE skill_description IS NULL OR skill_description='') AS miss_desc, count(*) FILTER (WHERE skill_category IS NULL OR skill_category='') AS miss_cat, count(*) FILTER (WHERE data_source IS NULL OR data_source='') AS miss_src, count(*) FILTER (WHERE update_time IS NULL) AS miss_ut FROM zhiyin_skills;"
# 期望 miss_desc/miss_cat/miss_src/miss_ut 均为 0

# 2. 接口返回字段
curl -s "http://localhost:5050/api/zhiyin/data-sources/skill?page=1&page_size=5"

# 3. 页面验证
# 打开 http://localhost:5173/zhiyin/data-source/skill ，确认四列正常展示、100 条数据可加载、编辑/新增可用
```

---

## 6. 注意事项

- 技能新增/编辑时，前端提交标准字段；后端自动同步写旧字段（`category/description/source`），**切勿**把旧字段从库里删除。
- 若在其他环境（新库）初始化，`manager.py ensure_zhiyin_schema` 已包含四列定义，无需额外手工建列；存量库执行一次 `backend/scripts/zhiyin_skills_fields.sql` 即可。
