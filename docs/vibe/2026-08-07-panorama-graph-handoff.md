# 全景图谱数据库接入与团队交接说明

## 交接目标

本文供其他组员及其 AI 在拉取代码后快速理解、启动和验证“岗位全景图谱”模块。

- 开发分支：`tzb_zhangzexiang`
- 计划合入分支：`main`
- 前端页面：`/zhiyin/panorama-explore`、`/zhiyin/panorama-view`
- 后端接口：`GET /api/zhiyin/panorama-graph`
- 数据来源：PostgreSQL 现有职引业务表

## 本次功能范围

- 探查分析默认展示 25 个代表性实体且不显示关系线。
- 支持岗位、岗位等级、技能、技术栈、行业五类实体搜索与定位。
- 双击实体按一跳关系展开，保留已有节点位置。
- 技能展开岗位后，可进入岗位中心视图并返回上一级完整状态。
- 支持 2D/3D、拖拽、缩放、适应画布、重置、前进和后退。
- 视图切换支持综合、岗位等级、技术栈、行业四种确定性布局。
- 四种视图共用同一套数据库实体、关系数据和前端图谱服务。
- 点击节点仅高亮一跳关系，点击画布空白恢复全部正常亮度。

## 数据库影响结论

全景图谱接口本身仍然只读，不会写回岗位等级、技术栈或关系数据。本次同步远端 `main` 后，项目模型新增了以下职引字段；首次启动时由 SQLAlchemy 建表流程创建，旧数据库升级时应使用仓库中的幂等补全脚本：

| 表 | 新增字段 | 说明 |
| --- | --- | --- |
| `zhiyin_positions` | `tags`、`icon`、`stars`、`develop_year`、`source_count`、`company_count` | 岗位展示与统计字段 |
| `zhiyin_companies` | `salary_range` | 公司薪资区间 |
| `zhiyin_user_profiles` | `email`、`register_source`、`register_time`、`last_login` | 职引用户资料字段 |

仓库提供的 `backend/scripts/zhiyin_data_fill.sql` 会以 `IF NOT EXISTS` 增加公司/用户字段，并补全岗位、技能、公司、职引用户和 Dashboard 快照数据；本次启动验证没有执行该脚本中的模拟样本写入，避免覆盖团队已有业务数据。需要补全时由管理员明确执行，并在执行前备份 PostgreSQL。

本次本机恢复动作：

- 远端 `docker-compose.yml` 使用命名卷 `postgres_data`，首次启动产生空库；未删除旧数据目录。
- 从原 `docker/volumes/postgresql` 以临时 PostgreSQL 16 实例导出并事务导入 13 张 `zhiyin_*` 表，以及 `users`、`departments`、`user_config`、`api_keys` 认证表。
- 导入后数据基线为 36 个岗位、147 个技能、265 条岗位技能关联、25,000 条原始职位和 79,752 条职位技能关联；图谱接口实际返回 249 个实体、577 条关系。
- 没有执行 `DELETE`、清库或底层数据库目录覆盖。导出备份保留在本机临时目录，其他组员不应提交该二进制文件。

岗位等级和技术栈仍为接口运行时派生数据，不会写回数据库。

接口只读取以下现有表：

| 表 | 使用字段 | 用途 |
| --- | --- | --- |
| `zhiyin_positions` | `id`、`business_id`、`name`、`industry`、`applicable_industries`、`heat`、`updated_at` | 生成岗位、行业和三级岗位等级实体 |
| `zhiyin_skills` | `id`、`name`、`category`、`heat`、`updated_at` | 生成技能实体，并按 `category` 派生技术栈 |
| `zhiyin_position_skills` | `position_id`、`skill_id`、`skill_role`、`sort_order` | 生成岗位等级到技能的熟练度关系，并计算同源岗位 |

## 运行时派生规则

- 每个岗位派生初级、中级、高级三个岗位等级，关系为“包含”。
- 技能分类派生为技术栈，关系为“技术栈包含技能”。
- `skill_role=plus` 映射为初级“了解”。
- 其他技能根据 `sort_order` 映射为中级“掌握”或高级“精通”。
- 两个岗位共享至少三个技能时，生成“同源关联岗位”关系。
- `industry` 和 `applicable_industries` 生成“行业适配岗位”关系。
- 当前表中没有技能依赖字段，因此不会伪造“技能进阶依赖”关系。

## 接口权限变化

为使职引页面在当前未登录演示环境中读取数据，本次分支将以下只读接口调整为无需登录：

- 仪表盘、岗位列表与岗位详情
- 岗位演化、岗位定义、技能演化
- 职位列表、匹配详情、学习资源
- 数据源列表、采集记录
- 新增的全景图谱接口

写接口仍保留原有认证方式。若部署环境要求所有业务数据必须登录后访问，合入前应重新确认这一权限策略。

## 验证基线

2026-08-06 使用当前 PostgreSQL 数据验证时：

- 249 个实体、577 条关系。
- 36 个岗位、108 个岗位等级、80 个技能、17 个技术栈、8 个行业。
- 无重复节点 ID、重复关系 ID、悬空关系或非法实体/关系类型。
- 综合视图：249 个实体、577 条关系。
- 岗位等级视图：56 个实体、58 条关系。
- 技术栈视图：97 个实体、80 条关系。
- 行业视图：44 个实体、124 条关系。

数据数量会随 PostgreSQL 内容变化，不应在测试中硬编码为长期固定值。

## 拉取后的启动与验证

```bash
git fetch origin
git switch main
git pull --ff-only origin main
docker compose up -d
```

若本机 Docker 只提供旧命令，则使用 `docker-compose up -d`。

远端依赖锁文件记录了清华镜像地址；若构建时出现 403，当前 `docker/api.Dockerfile` 会在镜像内将锁文件下载域名切换到阿里云，不改变版本和哈希。首次构建可能需要较长时间，后续使用 `docker-compose up -d` 即可。

验证地址：

- `http://localhost:5173/zhiyin/panorama-explore`
- `http://localhost:5173/zhiyin/panorama-view`
- `http://localhost:5050/api/zhiyin/panorama-graph`

建议检查：

```bash
docker compose ps
docker compose exec web pnpm exec eslint src/views/zhiyin/Panorama src/apis/zhiyin_api.js --max-warnings=0
docker compose exec web pnpm build
```

## 验收清单

- [x] 探查分析默认 25 个实体、0 条关系。
- [x] 五类实体均可搜索，精确名称优先。
- [x] 五类实体的一跳展开规则正确。
- [x] 技能到岗位的中心切换和返回状态正确。
- [x] 2D/3D 切换及 3D 重置无画布叠加。
- [x] 四种业务视图可正常切换。
- [x] 关系筛选、节点高亮和空白恢复正常。
- [x] 各视图缩放与浏览位置分别保留。
- [x] ESLint、Python 语法检查、生产构建和 HTTP 检查通过。
