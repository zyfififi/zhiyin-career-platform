# -*- coding: utf-8 -*-
"""职引(zhiyin) 数据库补全交付文档生成器。

读取 zhiyin_data_fill.sql，生成 docs/zhiyin-data-completion.md。
"""
from __future__ import annotations

SQL_PATH = r"D:/tzbtzbtzb-app/backend/scripts/zhiyin_data_fill.sql"
DOC_PATH = r"D:/tzbtzbtzb-app/docs/zhiyin-data-completion.md"

with open(SQL_PATH, encoding="utf-8") as fh:
    sql = fh.read()

md = f"""# 职引(zhiyin) 数据库补全 + 首页适配交付文档

> 生成日期：2026-08-07
> 适用项目：`D:\\tzbtzbtzb-app`（Docker Compose：api-dev / web-dev / postgres）
> 本文档包含**全部 SQL 脚本**（新增字段 / 更新数据 / 插入模拟样本），队友按此可复现完全一致的数据库结构与模拟数据。

---

## 一、本次改动总览

| 模块 | 改动内容 |
|------|----------|
| 岗位库 | 34 个聚类岗位补充「数据来源」「岗位定义(definition)」「简介」「热度」；2 个种子岗位补充数据来源 |
| 技能库 | 147 项技能全部补充「技能描述」「数据来源」「热度」 |
| 公司库 | 2 家种子公司补全地址/网站/薪资区间/来源/简介；**新增 12 家模拟公司** |
| 用户管理 | 2 个种子用户补全邮箱/注册来源/注册时间/最后登录；**新增 10 个模拟用户** |
| 首页 | 技能变化幅度TOP 扩充至 10 大岗位；热门技能需求扩充至 10 岗位×5 技能；既有岗位能力动态扩充至 10 岗位并补齐 x 轴 categories；实现「选择岗位 → 联动展示该岗位热门技能需求」 |
| 后端 | `Company` 模型新增 `salary_range` 列；`UserProfile` 模型新增 `email/register_source/register_time/last_login` 列；数据源列表序列化补齐 definition/source/description/updateTime/city/salaryRange/email/registerTime/lastLogin 字段 |
| 前端 | `Dashboard/index.vue`：填充 `skillDetailMap`（修复热门技能需求无数据）、热门技能需求下拉改为 10 大岗位、岗位切换联动右侧图表 |

**数据来源枚举**（与前端图标映射一致）：岗位 `智联招聘/猎聘/BOSS直聘/拉勾网/企业官网`；技能 `行业标准/学术论文/GitHub招聘/企业官网`；公司 `猎聘/BOSS直聘/智联招聘/拉勾网/企业官网`。

---

## 二、复现步骤

### 1. 前置条件

- Docker 环境已启动，`api-dev` / `postgres` 容器正常运行。
- 已按 `zhiyin-data-setup.md` 完成初始数据导入（岗位 36、技能 147、公司 2、用户 2、25K 岗位）。

### 2. 执行 SQL 补全脚本

```bash
# Windows Git Bash 下注意 MSYS_NO_PATHCONV=1
MSYS_NO_PATHCONV=1 docker exec -i postgres psql -U postgres -d yuxi -v ON_ERROR_STOP=1 < backend/scripts/zhiyin_data_fill.sql
```

脚本使用事务（`BEGIN; ... COMMIT;`），字段新增使用 `IF NOT EXISTS`，**可重复执行**，不会删除任何已有业务数据。

### 3. 后端热重载

api-dev 通过 bind-mount 挂载 `backend/package`，uvicorn `--reload` 会自动加载模型与服务改动，无需重建镜像。

### 4. 刷新浏览器

前端 web-dev 为 Vite 开发服务器（HMR），`web/src` 改动自动生效。**修改完成后用户手动刷新浏览器**查看页面效果。

---

## 三、验证结果（2026-08-07）

| 校验项 | 结果 |
|--------|------|
| 岗位 source 缺失数 | 0 |
| 岗位定义(definition) 覆盖 | 36/36 |
| 技能描述缺失数 | 0 |
| 技能来源缺失数 | 0 |
| 技能热度=0 数 | 0 |
| 公司总数 | 14（原 2 + 新增 12） |
| 公司薪资区间缺失数 | 0 |
| 用户总数 | 12（原 2 + 新增 10） |
| 用户邮箱缺失数 | 0 |
| 用户注册时间缺失数 | 0 |
| skillChangeTop 快照 | 10 项 |
| hotSkillsData 快照 | 10 岗位 × 5 技能 |
| positionAreaDataMap 快照 | 10 岗位（含 categories x 轴） |
| positionTrendData 快照 | 3 条折线 |
| `/api/zhiyin/data-sources/position` | 返回 definition/source/updateTime |
| `/api/zhiyin/data-sources/skill` | 返回 description/source/updateTime |
| `/api/zhiyin/data-sources/company` | 返回 city/salaryRange/source/updateTime |
| `/api/zhiyin/data-sources/user` | 返回 email/source/registerTime/lastLogin |
| web-dev Vite HMR | 无编译错误 |
| api-dev 热重载 | 正常 |

---

## 四、完整 SQL 脚本

> 以下为 `backend/scripts/zhiyin_data_fill.sql` 全文（与执行版本一致）。

```sql
{sql}
```

---

## 五、数据说明

- **岗位库**：36 条（2 种子 + 34 聚类）。聚类岗位 `definition` 为生成的岗位定义对象（codes/positionType/domain/positioning/introduction/responsibilitiesList/salaryTrend/demandTrend 等），岗位库页展示其中的岗位定义文本；`source` 按 5 个来源轮转填充。
- **技能库**：147 项，`description = 技能名 + 分类尾句`，`source` 按 `id % 4` 轮转，`heat = 60 + (id % 39)`。
- **公司库**：14 条，覆盖 云计算/智能制造/人工智能/数据服务/云服务/网络安全/在线教育/数字媒体/智能硬件/电子制造/出行科技/跨境电商 等 12 个行业、12 个城市。
- **用户管理**：12 条，角色 HR/用户、状态 正常/已禁用，注册来源含 企业官网/微信小程序/抖音/拉勾网/BOSS直聘/猎聘/知乎/今日头条/邮件邀请。
- **Dashboard 快照**：`skillChangeTop`（技能变化幅度TOP 10）、`hotSkillsData`（热门技能需求 10 岗位）、`positionAreaDataMap`（既有岗位能力动态 10 岗位，`pos-1`~`pos-10` 与 TOP 排名一一对应）、`positionTrendData`（岗位需求趋势 2023-2026）。三者岗位名称完全对齐，前端切换任意岗位即可联动展示对应热门技能需求。
"""

with open(DOC_PATH, "w", encoding="utf-8") as fh:
    fh.write(md)
print(f"MD written to {DOC_PATH} ({len(md)} chars)")
