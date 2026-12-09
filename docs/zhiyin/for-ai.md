# 职引（zhiyin）模块 — 数据补齐操作手册

> **读者**：本仓库的 AI 助手。
> **触发场景**：用户的同事刚刚 merge 了 `tzb_maohuaruo` 分支（commit `40bb1bc9` 及之后）。本地代码已更新，但**数据库仍然是空的 / 老旧**。用户的 AI 需要把数据库补齐到"开发者本人本地"的状态。
>
> **目标状态**：39 个岗位 / 25,000 条 jobs / 79,752 条 job_skills / 279 条 position_skills / 6 个新字段全部填好。

---

## ⚠️ 适用前提

执行下面的步骤**之前**，确认：

1. 用户的工作目录是本仓库根目录（即包含 `docker-compose.yml` 的目录）
2. `docker compose up -d` 已经跑过，`api-dev` 和 `postgres` 容器在运行（`docker ps` 可见）
3. **没有**人改过 `backend/package/yuxi/storage/postgres/models_zhiyin.py` 里 `Position` 类的前 6 个新字段定义（merge 后这段代码应该已经在文件里了）
4. 用户的 Git Bash / WSL / PowerShell 中，`MSYS_NO_PATHCONV=1` 需要在 `docker cp` 和 `docker exec` 命令前加（Windows 环境）

---

## 📦 这次 merge 改了什么（让 AI 知道背景）

### 代码改动（merge 后会出现在工作区）

| 文件 | 变化 | 备注 |
|---|---|---|
| `backend/package/yuxi/storage/postgres/models_zhiyin.py` | `Position` 类新增 6 个字段 + `to_dict()` 暴露 | 见下方"新增字段表" |
| `backend/scripts/normalize_jobs.py` | 修复聚类阶段 `UPDATE` SQL 在 asyncpg 下不兼容的语法 | 不影响功能，但版本必须 ≥ merge 后 |
| `backend/scripts/aggregate_position_skills.py` | **新增**：把 job_skills 聚合到 position_skills | 见下方"脚本清单" |
| `backend/scripts/backfill_position_enrichment.py` | **新增**：补 6 个新字段（idempotent）| 见下方"脚本清单" |
| `backend/scripts/rename_cluster_positions.py` | **新增**：用真实 2026 岗位名替换聚类占位符 | 见下方"脚本清单" |
| `web/src/views/zhiyin/NewPositionDiscover/PositionDiscover.vue` | 重写卡片布局 | 前端代码改动，不影响数据库 |
| `web/src/views/zhiyin/PositionDefinition/index.vue` | 加初始大搜索框 | 前端代码改动，不影响数据库 |
| `.gitignore` | 屏蔽 `jobs_15_fields*.json` 和 `zhiyin-data-setup.md` | 防止 85MB 大文件入库 |

### 新增字段表（必须让数据库表也对得上）

| 字段 | 类型 | 默认 | 含义 |
|---|---|---|---|
| `tags` | JSON | `[]` | 标签数组（前端另算，覆盖）|
| `icon` | VARCHAR(32) | `Cpu` | Element Plus 图标组件名 |
| `stars` | FLOAT | `0` | 评分 0-5 |
| `develop_year` | INTEGER | `2026` | 发现年份 |
| `source_count` | INTEGER | `0` | 来源平台数（不同 job.source 的去重数）|
| `company_count` | INTEGER | `0` | 相关企业数（不同 job.company_name 的去重数）|

**这些字段**由 `backfill_position_enrichment.py` 自动加列（用 `ALTER TABLE ADD COLUMN IF NOT EXISTS` 幂等建列），并填值。所以**不需要手动建列**。

### 数据改动（merge 后数据库里没有，必须重跑）

| 表 | 期望行数 |
|---|---|
| `zhiyin_positions` | 39 |
| `zhiyin_jobs` | 25,000 |
| `zhiyin_job_skills` | 79,752 |
| `zhiyin_position_skills` | 279 |
| `zhiyin_skills` | 328 |

**关键**：仓库里**没有** `jobs_15_fields(1).json`（85MB 数据文件，被 `.gitignore` 屏蔽）。下面步骤里 AI 需要向用户**索要**这个文件，或从用户提供的路径拷贝。

---

## 🚀 执行步骤（按顺序）

### 步骤 0：环境检查

```bash
docker ps --format "{{.Names}}" | grep -E "api-dev|postgres"
```

如果 `api-dev` 或 `postgres` 容器没在运行：

```bash
docker compose up -d
```

### 步骤 1：导入种子数据（2 个标准岗位）

> 这一步 merge 前的代码本来就有，merge 后行为不变。

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/import_seed.py
```

期望输出：`Seed import complete.` 以及 `zhiyin_positions: 2`。

### 步骤 2：导入 25K 真实岗位

> 这一步需要外部数据文件 `jobs_15_fields(1).json`（85MB），**仓库里没有**。

**先问用户**："你的 `jobs_15_fields(1).json` 在哪个路径？"

用户给出路径后（典型如 `~/Downloads/jobs_15_fields(1).json` 或项目根目录）：

```bash
# Windows Git Bash 下，注意路径转义
MSYS_NO_PATHCONV=1 docker cp "<用户给的路径>/jobs_15_fields(1).json" api-dev:/tmp/jobs_data.json

MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/import_jobs.py
```

期望输出：`zhiyin_jobs: 25000 rows`。

### 步骤 3：技能提取 + 聚类（生成 position_skills 前置）

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/normalize_jobs.py --all
```

期望输出：`Inserted N position_skill rows` + `Updated 25000 jobs with position_id`（聚类步骤把 jobs.position_id 全部填上）。

### 步骤 4：聚合 job_skills → position_skills（核心/加分技能）

> 这一步是**新脚本**——把每个岗位关联的 jobs 的所有技能聚合，算出 coreSkills 和 plusSkills，写入 zhiyin_position_skills 表。

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/aggregate_position_skills.py
```

期望输出：`Inserted 390 position_skill rows`（脚本默认给 39 个岗位 × 10 条核心/加分技能）。

> 注：第3 步的 `--all` 已经会写一些 position_skills，第4 步会**覆盖**。两边数据等价，可放心跑。

### 步骤 5：补全 6 个新字段

> **新脚本**——自动 ALTER TABLE 加列 + 计算每岗位的 tags/icon/stars/develop_year/source_count/company_count。

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/backfill_position_enrichment.py
```

期望输出：`Ensured 6 columns exist on zhiyin_positions` + `Updated 39 positions`。

**幂等**：重复运行不会重复加列、不会破坏数据。

### 步骤 6：用 2026 年真实岗位名替换聚类占位符

> **新脚本**——把"AI 岗位聚类 #1..#37"这种占位名替换成 `大模型应用工程师`、`RAG工程师`、`提示词工程师` 等 2026 年真实招聘岗位。

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/rename_cluster_positions.py
```

期望输出：`Renamed 37 positions to real 2026 titles` + `Inserted 268 position_skill rows`。

> ⚠️ **注意**：如果**用户的本机此前已经手动改了 id=3**（避免和 id=1 的 `AI Agent工程师` 重复），AI 应该检测到并修补：
>
> ```bash
> MSYS_NO_PATHCONV=1 docker exec api-dev python -c "
> import asyncio
> from sqlalchemy import text
> from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
> async def main():
>     engine = create_async_engine('postgresql+asyncpg://postgres:__CHANGE_ME__@postgres:5432/yuxi')
>     factory = async_sessionmaker(bind=engine, class_=AsyncSession)
>     async with factory() as s:
>         r = await s.execute(text('SELECT id, name FROM zhiyin_positions WHERE id=3'))
>         row = r.first()
>         if row and row[1] == 'AI Agent工程师':
>             await s.execute(text('''
>                 UPDATE zhiyin_positions
>                 SET name='智能体应用架构师',
>                     industry='人工智能',
>                     heat=93,
>                     brief='面向企业级 Agent 应用场景设计可观测、可治理的系统架构。',
>                     tags='[\"Agent编排\", \"LLM API\", \"系统架构\"]'::json,
>                     icon='MagicStick',
>                     develop_year=2026,
>                     discover_time='2026-07-13'
>                 WHERE id=3
>             '''))
>             await s.commit()
>     await engine.dispose()
> asyncio.run(main())
> "
> ```
>
> 这个修补是幂等的：只有当 id=3 名字被错改成 `AI Agent工程师` 时才会执行。

### 步骤 7：校验

```bash
MSYS_NO_PATHCONV=1 docker exec api-dev python -c "
import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
async def main():
    engine = create_async_engine('postgresql+asyncpg://postgres:__CHANGE_ME__@postgres:5432/yuxi')
    factory = async_sessionmaker(bind=engine, class_=AsyncSession)
    async with factory() as s:
        for t, exp in [('zhiyin_positions', 39), ('zhiyin_jobs', 25000),
                       ('zhiyin_job_skills', 79752), ('zhiyin_position_skills', 279),
                       ('zhiyin_skills', 328)]:
            r = await s.execute(text(f'SELECT COUNT(*) FROM {t}'))
            c = r.scalar()
            ok = '✅' if c == exp else f'❌ 期望 {exp}'
            print(f'  {t}: {c}  {ok}')
    await engine.dispose()
asyncio.run(main())
"
```

5 个表行数全部 ✅ 即完成。

---

## 🧰 脚本清单

| 脚本 | 何时调用 | 干了什么 |
|---|---|---|
| `import_seed.py` | 步骤 1 | 导入 2 个种子岗位 + 9 个技能 + 公司/用户等基础数据 |
| `import_jobs.py` | 步骤 2 | 从 `jobs_data.json` 导入 25,000 条招聘数据 |
| `normalize_jobs.py --all` | 步骤 3 | 技能词典 seed + 79,752 条 job_skills + 39 个岗位 + 25K jobs.position_id 关联 |
| `aggregate_position_skills.py` | 步骤 4 | 把每个岗位的 jobs 的技能聚合成 coreSkills/plusSkills（幂等覆盖）|
| `backfill_position_enrichment.py` | 步骤 5 | ALTER TABLE 加 6 个新列（IF NOT EXISTS）+ 填值 |
| `rename_cluster_positions.py` | 步骤 6 | 把 37 个聚类占位名改成真实 2026 岗位名 |

---

## ⚡ 常见问题

### Q: 跑完脚本后发现 `zhiyin_position_skills` 行数和期望 279 不一致？

A: 步骤 6 的 `rename_cluster_positions.py` 会 DELETE 旧 position_skills 再 INSERT，**只覆盖 37 个聚类岗位**，不覆盖 2 个种子岗位。所以合计应该 = 2 种子 (11) + 37 聚类 (268) ≈ 279。如果差异大，重跑 `aggregate_position_skills.py`（它只覆盖聚类 37 个岗位）。

### Q: 字段找不到（`column "tags" does not exist`）？

A: 说明步骤 5 没跑。先跑 `backfill_position_enrichment.py`，它会 ALTER TABLE 自动加列。

### Q: `docker exec` 报路径转换错误？

A: Windows Git Bash 下，需要在命令前加 `MSYS_NO_PATHCONV=1`（见每条 docker 命令前的写法）。

### Q: 用户本机密码不是 `__CHANGE_ME__`？

A: 改 `.env` 里 `POSTGRES_PASSWORD`，然后 `docker compose restart postgres` + `docker compose restart api-dev`。或者把所有命令里的 `__CHANGE_ME__` 替换成实际值。

### Q: 用户的 API 端口不是 5050？

A: 检查 `docker-compose.yml` 的端口映射。所有 `curl http://localhost:5050/...` 替换成实际映射端口。

---

## ✅ 完成标志

- 5 个表行数校验全部 ✅
- 浏览器访问 `http://localhost:5173/zhiyin/position-discovery` 应该看到 39 个岗位卡片，**全部用真实 2026 岗位名**（如 `AI Agent工程师`、`大模型应用工程师`、`RAG工程师`、`提示词工程师`、`人形机器人训练师` 等），不是 `AI 岗位聚类 #N`
- 卡片上 `tags` / `icon` / `stars` / `developYear` / `sourceCount` / `companyCount` 都有非零值
- 点击任意一张卡片跳到 `/zhiyin/position-definition`，能看到该岗位的完整定义页

---

## 📌 写这个文档时实际跑过的顺序（参考）

如果用户要求"一次性把数据库补齐"，按以下顺序串行跑（每步等上一步完成）：

```bash
# 前置
docker compose up -d

# 1. 种子
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/import_seed.py

# 2. 25K jobs（需要用户提供 jobs_15_fields(1).json 路径）
MSYS_NO_PATHCONV=1 docker cp "<用户给的路径>/jobs_15_fields(1).json" api-dev:/tmp/jobs_data.json
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/import_jobs.py

# 3. 技能 + 聚类
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/normalize_jobs.py --all

# 4. 聚合成 position_skills
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/aggregate_position_skills.py

# 5. 补 6 个新字段
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/backfill_position_enrichment.py

# 6. 重命名聚类岗位
MSYS_NO_PATHCONV=1 docker exec api-dev python /app/scripts/rename_cluster_positions.py

# 7. 校验（见上方步骤 7 的命令）
```

合计时间约 **3-5 分钟**（含 25K jobs 导入和聚类计算）。