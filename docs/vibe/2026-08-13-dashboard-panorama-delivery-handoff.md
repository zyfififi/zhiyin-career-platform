# 2026-08-13 首页与全景图谱交付说明

## 交付范围

本次交付包含以下职引模块变更：

- 首页按已验收的 2026-08-08 发布批次展示统计、技能变化、数据源和学习资源数据。
- 首页接口改用职引云端 MySQL 会话。
- 探查分析默认展示 30 个代表性实体且不显示关系；点击实体后展示该实体的一跳关系，点击画布空白恢复默认全景。
- 2D 环图、知识图谱、分区布局和 3D 图谱统一使用上述探索逻辑。
- 修复快速点击、搜索、历史切换、布局切换和 2D/3D 切换时旧异步状态覆盖新状态的问题。
- 视图切换页在清空选择、切换视图和重置布局时会取消尚未执行的延迟单击，避免空白恢复后旧实体再次被点亮。
- 视图切换页新增技能专属详情面板。

## 数据库结构变化

没有新建表、删除表、删除字段或删除数据。

`zhiyin_positions` 补充以下 PostgreSQL JSONB 字段：

```sql
ALTER TABLE zhiyin_positions
  ADD COLUMN IF NOT EXISTS salary_trend JSONB DEFAULT '{}'::jsonb;
ALTER TABLE zhiyin_positions
  ADD COLUMN IF NOT EXISTS salary_ranges JSONB DEFAULT '[]'::jsonb;
ALTER TABLE zhiyin_positions
  ADD COLUMN IF NOT EXISTS demand_trend JSONB DEFAULT '{}'::jsonb;
ALTER TABLE zhiyin_positions
  ADD COLUMN IF NOT EXISTS trend_forecast JSONB DEFAULT '{}'::jsonb;
```

这些语句已加入 `PostgresManager.ensure_zhiyin_schema()`，已有数据卷和新环境启动时都会幂等执行。

## 数据与接口影响

- 本次没有插入、更新或删除共享业务数据。
- `/api/zhiyin/dashboard` 改用 `get_db_mysql` 获取职引云端 MySQL 会话。
- 首页 KPI 使用已验收发布批次口径：岗位 52、技能 334、企业 14、数据采集总量 0。
- 首页技能变化榜、数据源概览和学习资源数据使用同一发布批次的固定展示数据，不会被后续未分版本的实验数据覆盖。
- 全景图谱继续读取现有职引数据集，本次只调整展示、筛选和交互状态，不改写图谱业务数据。
- `backend/uv.lock` 同步锁定 `aiomysql==0.3.2`；`backend/package/pyproject.toml` 已声明 `aiomysql>=0.3.0`。

## 其他成员同步后的操作

首次同步本次依赖锁与结构变化后执行：

```powershell
docker-compose build api worker
docker-compose up -d
```

后续未修改依赖时可直接执行：

```powershell
docker-compose up -d
```

## 验证状态

- 探查分析初始状态：30 个实体、0 条关系。
- 2D 点击实体后显示一跳关系，点击空白恢复 30 个实体、0 条关系且全部实体正常亮起。
- 3D 点击实体后显示一跳关系，点击空白恢复 30 个实体、0 条关系且全部实体正常亮起。
- 环图、知识图谱和分区布局的空白恢复逻辑正常。
- 全景图谱相关 ESLint：通过，0 warning。
- `git diff --check`：通过。
- 前端生产构建：通过，Vite 转换 9,247 个模块。
- Python 修改文件编译检查：通过。
- `uv lock --check` 在提交前复核时因配置的清华 PyPI 镜像对 `arq` 查询返回 HTTP 403 而无法完成重新解析；现有锁文件和运行中 API 容器可正常使用，失败并非锁文件格式错误。
- 构建仍包含项目已有的 `:deep` CSS、包体积和 `defineExpose` 提示，本次未新增构建错误。

## 回滚说明

代码回滚后，如需同步回滚数据库结构，可在确认四个字段没有被其他功能使用后执行：

```sql
ALTER TABLE zhiyin_positions DROP COLUMN IF EXISTS salary_trend;
ALTER TABLE zhiyin_positions DROP COLUMN IF EXISTS salary_ranges;
ALTER TABLE zhiyin_positions DROP COLUMN IF EXISTS demand_trend;
ALTER TABLE zhiyin_positions DROP COLUMN IF EXISTS trend_forecast;
```

通常不建议删除这些兼容字段；仅回滚代码即可恢复旧页面和接口行为。删除字段前必须先备份共享数据库。
