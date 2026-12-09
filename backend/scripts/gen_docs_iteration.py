# -*- coding: utf-8 -*-
"""首页 Dashboard UI 迭代 - 交付文档追加生成器。

读取已执行的 backend/scripts/zhiyin_dashboard_iteration.sql，
将本次迭代的新章节「六、首页 Dashboard UI 迭代」追加到
docs/zhiyin-data-completion.md 末尾（不覆盖原有内容）。
"""
from __future__ import annotations

import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 项目根 D:/tzbtzbtzb-app
DOC_PATH = os.path.join(BASE, "docs", "zhiyin-data-completion.md")
SQL_PATH = os.path.join(BASE, "backend", "scripts", "zhiyin_dashboard_iteration.sql")

with open(SQL_PATH, encoding="utf-8") as fh:
    sql = fh.read()

with open(DOC_PATH, encoding="utf-8") as fh:
    doc = fh.read()

CHAPTER = r"""
---

## 六、首页 Dashboard UI 与模拟数据迭代（2026-08-07）

> 本次迭代仅调整首页 Dashboard 的 UI 呈现与快照模拟数据：未改动业务代码逻辑、未执行 docker build、未删除任何既有业务数据。全部改动通过「前端组件修改 + 快照 JSON 更新」完成。

### 6.1 本次改动总览

| 模块 | 改动内容 |
|------|----------|
| 顶部统计卡片（4 个方块图标） | 修复图标不渲染问题：`main.js` 未全局注册 Element Plus 图标，模板中的 `<el-icon>` 图标实际不显示。改为在组件内显式导入图标，岗位库/技能库/公司库/数据采集总量 4 个彩色方块内分别渲染 `FolderOpened/Coin/OfficeBuilding/TrendCharts`，并同步补全页面其余 `MagicStick/List/Timer/VideoCamera/Reading/Document/EditPen` 图标 |
| 岗位发现概览 | 快照 `topNewPositions` 由 3 条扩充为 **10 条**（与技能变化幅度 TOP 10 岗位完全对齐） |
| 新岗位行业分布（词云） | 行业样本由 5 个扩充为 **15 个**（人工智能/金融/电商/智能制造/新能源/云计算/医疗/数据分析/教育/自动驾驶/半导体/文娱传媒/零售/生物医药/数字营销）；前端词云 items 位置数组同步扩至 15、配色扩至 15 色 |
| 既有岗位能力动态（面积图） | 图例由 2 条折线（需求/技能）改为 **3 条折线：新增技能数量 / 维持技能数量 / 下降技能数量**；X 轴时间区间由 4 个年度改为 **8 个半年度（2023上半年~2026下半年）**；Y 轴上限 180 → 100 |
| 岗位需求趋势（折线图） | 由 3 条折线扩充为 **6 条折线（3 升 3 降）**；X 轴统一为 **8 个半年度区间**；X 轴标签 `interval: 0` 全部显示 |
| 热门技能需求（条形图） | 每岗位技能由 5 项扩充为 **8 项**（10 岗位 × 8 技能 = 80 条模拟数据） |
| 数据源管理概览（饼图） | 数据源分类由「岗位/技能/公司/用户」改为 **招聘网站 35% / 企业官网 24% / 行业报告 18% / 社区数据 13% / 政策数据 10%**（合计 100%）；饼图半径 `['0%','65%'] → ['42%','70%']`、新增 `startAngle: 90` |

### 6.2 前端改动明细（`web/src/views/zhiyin/Dashboard/index.vue`）

1. **图标导入修复**：新增 `import { FolderOpened, Coin, OfficeBuilding, TrendCharts, MagicStick, List, Timer, VideoCamera, Reading, Document, EditPen } from '@element-plus/icons-vue'`。此前这些图标组件未在任何位置注册，Vue 运行时产生 "Failed to resolve component" 警告且方块内为空白；显式导入后 4 个统计卡片方块图标及页面全部图标正常渲染。
2. **词云扩充**：`initWordCloud` 内 `items` 位置数组由 10 个扩为 15 个（与 `industryCloudData` 顺序一一对应，按热度从高到低），配色数组扩展至 15 色。
3. **面积图调整**：Y 轴 `max: 180 → 100`（配合 3 系列 8 半年度数据，曲线占满可视区）；X 轴 `axisLabel.interval: 0`。
4. **趋势图调整**：X 轴 `axisLabel.interval: 0`，确保 8 个半年度标签完整展示。
5. **饼图配置调整**：半径 `['0%','65%'] → ['42%','70%']`、`startAngle: 90`。

### 6.3 后端与接口说明

- 本次**未修改** `zhiyin_service.py` 与任何模型文件：`get_dashboard()` 按 `snapshot_type` 直接返回快照数据，字段名不变。
- 模拟数据的更新载体为 `zhiyin_dashboard_snapshots` 表（`snapshot_key='seed'`）中的 `data` JSON，共更新 6 个快照：`topNewPositions` / `industryCloudData` / `positionAreaDataMap` / `positionTrendData` / `hotSkillsData` / `dataSourceCategoryList`。

### 6.4 模拟数据说明

- **岗位发现概览 TOP10**：10 条新发现岗位，热度 98~61，发现时间 2026-06-28 ~ 2026-08-01，行业覆盖 人工智能/互联网/企业服务/大数据。
- **行业分布词云**：15 个行业，热度 34~98（人工智能 98 最高、数字营销 34 最低）。
- **既有岗位能力动态**：10 岗位（`pos-1`~`pos-10`，与技能变化幅度 TOP 排名一一对应）× 3 系列 × 8 半年度。新增技能数量呈明显上升趋势且热度越高的岗位起点越高（如 `pos-10` 后端开发工程师 32→86）；维持技能数量缓步上升（22~34 起步）；下降技能数量低位缓升（6~15 起步）。
- **岗位需求趋势**：6 条折线（8 半年度）。
  - 整体上升 3 条：AI产品经理、大模型算法工程师、AI Agent工程师（需求指数升至 120~140）；
  - 整体下降 3 条：前端开发工程师、后端开发工程师、推荐算法工程师（需求指数降至 17~31）。
- **热门技能需求**：10 岗位 × 8 技能 = 80 条，需求占比 54%~94%（技能名称与技能变化幅度 TOP 表的主要变化技能一致）。
- **数据源分类**：招聘网站 35% / 企业官网 24% / 行业报告 18% / 社区数据 13% / 政策数据 10%，合计 100%。

### 6.5 验证结果（2026-08-07）

| 校验项 | 结果 |
|--------|------|
| topNewPositions 快照 | 10 条 |
| industryCloudData 快照 | 15 行业 |
| dataSourceCategoryList 快照 | 5 类，占比合计 100% |
| positionTrendData 快照 | 6 折线（3 升 3 降）× 8 半年度 |
| positionAreaDataMap 快照 | 10 岗位 × 3 系列 × 8 半年度 |
| hotSkillsData 快照 | 10 岗位 × 8 技能 |
| 图标导出校验 | 11 个图标名均存在于 `@element-plus/icons-vue@2.3.2`（容器内 index.cjs 校验通过） |
| `/api/zhiyin/dashboard` 返回 | 6 个快照字段全部就绪，中文内容 UTF-8 比对一致 |
| web-dev Vite HMR | 无编译错误 |
| api-dev 日志 | 无 error / traceback |

### 6.6 快照更新 SQL 脚本

> 以下为 `backend/scripts/zhiyin_dashboard_iteration.sql` 全文（与已执行版本一致，仅 UPDATE 快照 JSON，不删除/不新增业务数据，可重复执行）。

```sql
__SQL__
```
"""

# 用真实 SQL 替换占位符（SQL 中含大量 { }，不能用 f-string，改用 replace）
chapter = CHAPTER.replace("__SQL__", sql)

# 追加到文档末尾：先去掉原有尾随换行，再以空行分隔追加新章节
new_doc = doc.rstrip("\n") + "\n\n" + chapter + "\n"

with open(DOC_PATH, "w", encoding="utf-8") as fh:
    fh.write(new_doc)

print(f"Chapter appended to {DOC_PATH} (total {len(new_doc)} chars, was {len(doc)})")
