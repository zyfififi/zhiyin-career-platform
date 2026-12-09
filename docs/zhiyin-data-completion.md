# 职引(zhiyin) 数据库补全 + 首页适配交付文档

> 生成日期：2026-08-07
> 适用项目：`D:\tzbtzbtzb-app`（Docker Compose：api-dev / web-dev / postgres）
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
-- ============================================================
-- 职引(zhiyin) 数据库补全脚本
-- 说明：新增字段 / 补全数据 / 插入模拟样本 / Dashboard 快照扩充
-- 生成日期：2026-08-07
-- 幂等：字段新增使用 IF NOT EXISTS；重复执行不会破坏已有数据
-- 执行：docker exec -i postgres psql -U postgres -d yuxi < zhiyin_data_fill.sql
-- ============================================================
BEGIN;

-- ========== 1. 新增字段 ==========
ALTER TABLE zhiyin_companies ADD COLUMN IF NOT EXISTS salary_range VARCHAR(100);
ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS email VARCHAR(100);
ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS register_source VARCHAR(50);
ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS register_time TIMESTAMP;
ALTER TABLE zhiyin_user_profiles ADD COLUMN IF NOT EXISTS last_login TIMESTAMP;

-- ========== 2. 岗位库：数据来源 + 岗位定义补全 ==========
-- 2.1 种子岗位：补充数据来源
UPDATE zhiyin_positions SET source = '猎聘', updated_at = now() WHERE id = 1 AND source IS NULL;
UPDATE zhiyin_positions SET source = 'BOSS直聘', updated_at = now() WHERE id = 2 AND source IS NULL;

-- 2.2 聚类岗位：补充数据来源 + 岗位定义(definition) + 简介
--     (只更新 definition 为空壳的岗位，不覆盖已有丰富定义的种子岗位)
UPDATE zhiyin_positions SET source = '智联招聘', heat = 94, brief = '面向Spring + MyBatis + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-003"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Spring + MyBatis + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Spring + MyBatis + Redis等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Spring的核心系统设计与开发", "运用Spring + MyBatis + Redis组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 21, 33, 49]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 3;
UPDATE zhiyin_positions SET source = '猎聘', heat = 67, brief = '面向Oracle + MyBatis + Spring技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-004"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Oracle + MyBatis + Spring技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Oracle + MyBatis + Spring等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Oracle的核心系统设计与开发", "运用Oracle + MyBatis + Spring组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 22, 34, 50]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 4;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 80, brief = '面向HTTP/HTTPS + Next.js + C技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-005"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向HTTP/HTTPS + Next.js + C技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握HTTP/HTTPS + Next.js + C等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于HTTP/HTTPS的核心系统设计与开发", "运用HTTP/HTTPS + Next.js + C组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 23, 35, 51]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 5;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 93, brief = '面向自动化测试 + C++ + 物联网技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-006"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向自动化测试 + C++ + 物联网技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握自动化测试 + C++ + 物联网等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于自动化测试的核心系统设计与开发", "运用自动化测试 + C++ + 物联网组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 18, 36, 52]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 6;
UPDATE zhiyin_positions SET source = '企业官网', heat = 66, brief = '面向安全技术 + Next.js + HTTP/HTTPS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-007"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向安全技术 + Next.js + HTTP/HTTPS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握安全技术 + Next.js + HTTP/HTTPS等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于安全技术的核心系统设计与开发", "运用安全技术 + Next.js + HTTP/HTTPS组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [19, 22, 26, 31]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 19, 30, 53]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 7;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 79, brief = '面向C + C++ + Java技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-008"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向C + C++ + Java技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握C + C++ + Java等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于C的核心系统设计与开发", "运用C + C++ + Java组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [22, 25, 29, 34]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 20, 31, 46]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 8;
UPDATE zhiyin_positions SET source = '猎聘', heat = 92, brief = '面向C++ + PyTorch + TensorFlow技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-009"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向C++ + PyTorch + TensorFlow技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握C++ + PyTorch + TensorFlow等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于C的核心系统设计与开发", "运用C++ + PyTorch + TensorFlow组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 21, 32, 47]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 9;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 65, brief = '面向SQL + Go + Java技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-010"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向SQL + Go + Java技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握SQL + Go + Java等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于SQL的核心系统设计与开发", "运用SQL + Go + Java组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 22, 33, 48]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 10;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 78, brief = '面向物联网 + Go + Next.js技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-011"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向物联网 + Go + Next.js技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握物联网 + Go + Next.js等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于物联网的核心系统设计与开发", "运用物联网 + Go + Next.js组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 23, 34, 49]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 11;
UPDATE zhiyin_positions SET source = '企业官网', heat = 91, brief = '面向需求分析 + 产品设计 + 自动化测试技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-012"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向需求分析 + 产品设计 + 自动化测试技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握需求分析 + 产品设计 + 自动化测试等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于需求分析的核心系统设计与开发", "运用需求分析 + 产品设计 + 自动化测试组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 18, 35, 50]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 12;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 64, brief = '面向C++ + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-013"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向C++ + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握C++ + 自动化测试 + OpenCV等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于C的核心系统设计与开发", "运用C++ + 自动化测试 + OpenCV组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [19, 22, 26, 31]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 19, 36, 51]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 13;
UPDATE zhiyin_positions SET source = '猎聘', heat = 77, brief = '面向HTTP/HTTPS + React + JavaScript技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-014"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向HTTP/HTTPS + React + JavaScript技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握HTTP/HTTPS + React + JavaScript等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于HTTP/HTTPS的核心系统设计与开发", "运用HTTP/HTTPS + React + JavaScript组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [22, 25, 29, 34]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 20, 30, 52]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 14;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 90, brief = '面向JavaScript + Vue + HTML/CSS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-015"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向JavaScript + Vue + HTML/CSS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握JavaScript + Vue + HTML/CSS等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于JavaScript的核心系统设计与开发", "运用JavaScript + Vue + HTML/CSS组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 21, 31, 53]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 15;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 63, brief = '面向项目管理 + 安全技术 + Go技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-016"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向项目管理 + 安全技术 + Go技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握项目管理 + 安全技术 + Go等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于项目管理的核心系统设计与开发", "运用项目管理 + 安全技术 + Go组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 22, 32, 46]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 16;
UPDATE zhiyin_positions SET source = '企业官网', heat = 76, brief = '面向TensorFlow + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-017"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向TensorFlow + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握TensorFlow + 自动化测试 + OpenCV等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于TensorFlow的核心系统设计与开发", "运用TensorFlow + 自动化测试 + OpenCV组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 23, 33, 47]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 17;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 89, brief = '面向计算机视觉 + 自然语言处理 + 机器学习技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-018"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向计算机视觉 + 自然语言处理 + 机器学习技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握计算机视觉 + 自然语言处理 + 机器学习等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于计算机视觉的核心系统设计与开发", "运用计算机视觉 + 自然语言处理 + 机器学习组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 18, 34, 48]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 18;
UPDATE zhiyin_positions SET source = '猎聘', heat = 62, brief = '面向Elasticsearch + 安全技术 + HTML/CSS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-019"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Elasticsearch + 安全技术 + HTML/CSS技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Elasticsearch + 安全技术 + HTML/CSS等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Elasticsearch的核心系统设计与开发", "运用Elasticsearch + 安全技术 + HTML/CSS组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [19, 22, 26, 31]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 19, 35, 49]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 19;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 75, brief = '面向统计学 + 自动化测试 + Python技能组合的数据工程方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-020"], "positionType": "数据工程", "domain": "数据工程", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向统计学 + 自动化测试 + Python技能组合的数据工程方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握统计学 + 自动化测试 + Python等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于统计学的核心系统设计与开发", "运用统计学 + 自动化测试 + Python组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [22, 25, 29, 34]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 20, 36, 50]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 20;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 88, brief = '面向C# + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-021"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向C# + 自动化测试 + OpenCV技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握C# + 自动化测试 + OpenCV等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于C#的核心系统设计与开发", "运用C# + 自动化测试 + OpenCV组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 21, 30, 51]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 21;
UPDATE zhiyin_positions SET source = '企业官网', heat = 61, brief = '面向PyTorch + TensorFlow + 统计学技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-022"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向PyTorch + TensorFlow + 统计学技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握PyTorch + TensorFlow + 统计学等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于PyTorch的核心系统设计与开发", "运用PyTorch + TensorFlow + 统计学组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 22, 31, 52]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 22;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 74, brief = '面向Go + Next.js + C技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-023"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Go + Next.js + C技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Go + Next.js + C等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Go的核心系统设计与开发", "运用Go + Next.js + C组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 23, 32, 53]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 23;
UPDATE zhiyin_positions SET source = '猎聘', heat = 87, brief = '面向AWS + 安全技术 + Google Cloud技能组合的云与安全方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-024"], "positionType": "云安全", "domain": "云与安全", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向AWS + 安全技术 + Google Cloud技能组合的云与安全方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握AWS + 安全技术 + Google Cloud等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于AWS的核心系统设计与开发", "运用AWS + 安全技术 + Google Cloud组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 18, 33, 46]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 24;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 60, brief = '面向嵌入式开发 + C + 自动化测试技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-025"], "positionType": "研发工程", "domain": "质量与硬件", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向嵌入式开发 + C + 自动化测试技能组合的质量与硬件方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握嵌入式开发 + C + 自动化测试等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于嵌入式开发的核心系统设计与开发", "运用嵌入式开发 + C + 自动化测试组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [19, 22, 26, 31]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 19, 34, 47]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 25;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 73, brief = '面向机器学习 + Python + 自动驾驶技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-026"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向机器学习 + Python + 自动驾驶技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握机器学习 + Python + 自动驾驶等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于机器学习的核心系统设计与开发", "运用机器学习 + Python + 自动驾驶组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [22, 25, 29, 34]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 20, 35, 48]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 26;
UPDATE zhiyin_positions SET source = '企业官网', heat = 86, brief = '面向HTTP/HTTPS + Go + Next.js技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-027"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向HTTP/HTTPS + Go + Next.js技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握HTTP/HTTPS + Go + Next.js等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于HTTP/HTTPS的核心系统设计与开发", "运用HTTP/HTTPS + Go + Next.js组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 21, 36, 49]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 27;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 59, brief = '面向MySQL + PostgreSQL + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-028"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向MySQL + PostgreSQL + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握MySQL + PostgreSQL + Redis等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于MySQL的核心系统设计与开发", "运用MySQL + PostgreSQL + Redis组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 22, 30, 50]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 28;
UPDATE zhiyin_positions SET source = '猎聘', heat = 72, brief = '面向深度学习 + 机器学习 + 自然语言处理技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-029"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向深度学习 + 机器学习 + 自然语言处理技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握深度学习 + 机器学习 + 自然语言处理等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于深度学习的核心系统设计与开发", "运用深度学习 + 机器学习 + 自然语言处理组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 23, 31, 51]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 29;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 85, brief = '面向Android + iOS + HTTP/HTTPS技能组合的移动开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-030"], "positionType": "移动研发", "domain": "移动开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Android + iOS + HTTP/HTTPS技能组合的移动开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Android + iOS + HTTP/HTTPS等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Android的核心系统设计与开发", "运用Android + iOS + HTTP/HTTPS组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 18, 32, 52]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 30;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 58, brief = '面向Kafka + Redis + Kubernetes技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-031"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Kafka + Redis + Kubernetes技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Kafka + Redis + Kubernetes等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Kafka的核心系统设计与开发", "运用Kafka + Redis + Kubernetes组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [19, 22, 26, 31]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 19, 33, 53]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 31;
UPDATE zhiyin_positions SET source = '企业官网', heat = 71, brief = '面向自动驾驶 + 自动化测试 + Python技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-032"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向自动驾驶 + 自动化测试 + Python技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握自动驾驶 + 自动化测试 + Python等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于自动驾驶的核心系统设计与开发", "运用自动驾驶 + 自动化测试 + Python组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [22, 25, 29, 34]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [12, 20, 34, 46]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 32;
UPDATE zhiyin_positions SET source = '智联招聘', heat = 84, brief = '面向Spark + Databricks + Next.js技能组合的数据工程方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-033"], "positionType": "数据工程", "domain": "数据工程", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Spark + Databricks + Next.js技能组合的数据工程方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Spark + Databricks + Next.js等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Spark的核心系统设计与开发", "运用Spark + Databricks + Next.js组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [25, 28, 32, 37]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [13, 21, 35, 47]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 33;
UPDATE zhiyin_positions SET source = '猎聘', heat = 57, brief = '面向HTML/CSS + JavaScript + TypeScript技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-034"], "positionType": "前端研发", "domain": "前端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向HTML/CSS + JavaScript + TypeScript技能组合的前端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握HTML/CSS + JavaScript + TypeScript等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于HTML/CSS的核心系统设计与开发", "运用HTML/CSS + JavaScript + TypeScript组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [28, 31, 35, 40]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [14, 22, 36, 48]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 34;
UPDATE zhiyin_positions SET source = 'BOSS直聘', heat = 70, brief = '面向Spring + Java + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-035"], "positionType": "后端研发", "domain": "后端开发", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向Spring + Java + Redis技能组合的后端开发方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握Spring + Java + Redis等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于Spring的核心系统设计与开发", "运用Spring + Java + Redis组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [31, 34, 38, 43]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [10, 23, 30, 49]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 35;
UPDATE zhiyin_positions SET source = '拉勾网', heat = 83, brief = '面向HTTP/HTTPS + 机器学习 + 安全技术技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。', definition = '{"codes": ["GBM-CL-036"], "positionType": "AI/算法", "domain": "人工智能", "updateFreq": "季度", "lastUpdate": "2026-08-07", "positioning": "面向HTTP/HTTPS + 机器学习 + 安全技术技能组合的人工智能方向新兴岗位，聚焦相关技术栈的工程化落地与持续演进。", "introduction": "该岗位要求系统掌握HTTP/HTTPS + 机器学习 + 安全技术等核心技能，具备从需求分析、方案设计到交付上线的完整工程能力。", "responsibilitiesList": ["负责基于HTTP/HTTPS的核心系统设计与开发", "运用HTTP/HTTPS + 机器学习 + 安全技术组合技能完成业务方案的工程落地", "参与技术方案调研、代码评审与团队协作"], "salaryTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [16, 19, 23, 28]}, "demandTrend": {"periods": ["2023", "2024", "2025", "2026"], "values": [11, 18, 31, 50]}, "educationRequirements": ["本科及以上"], "experienceRequirements": ["1-3年", "3-5年"]}'::json, updated_at = now() WHERE id = 36;

-- ========== 3. 技能库：描述 / 数据来源 / 热度 / 更新时间补全 ==========
-- 3.1 按分类尾句模板生成技能描述（name || 尾句）
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是应用广泛的编程语言，用于业务系统开发、脚本编写与算法实现，是软件研发的核心基础能力。' ELSE description END WHERE category = '编程语言';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是人工智能与机器学习方向的核心技术，覆盖模型训练、效果调优与智能应用落地等环节。' ELSE description END WHERE category = 'AI/ML';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是数据库方向的核心技术，涵盖存储引擎、索引优化与高可用方案，支撑业务数据的高效读写与治理。' ELSE description END WHERE category = '数据库';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是前端开发领域的主流框架与工具，用于构建高性能、可交互的 Web 应用与可视化界面。' ELSE description END WHERE category = '前端框架';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 属于 AI 应用层能力，用于将算法模型转化为可落地的产品功能与业务场景。' ELSE description END WHERE category = 'AI应用';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是数据工程方向的核心技能，负责数据采集、加工、建模与质量保障的完整链路。' ELSE description END WHERE category = '数据工程';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是后端开发领域的主流框架，用于构建稳定可靠的服务端应用与接口体系。' ELSE description END WHERE category = '后端框架';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 服务于 DevOps 研发效能，涵盖自动化部署、容器编排与持续交付能力。' ELSE description END WHERE category = 'DevOps';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 用于数据分析与洞察，支撑业务决策、指标体系构建与数据可视化表达。' ELSE description END WHERE category = '数据分析';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是云平台方向的核心能力，用于资源编排、云服务集成与弹性架构设计。' ELSE description END WHERE category = '云平台';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是移动端开发的核心能力，用于原生应用、跨端应用的开发与性能优化。' ELSE description END WHERE category = '移动开发';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是 API 方向的核心能力，用于接口设计、数据交换与服务集成。' ELSE description END WHERE category = 'API';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是产品方向的核心能力，覆盖需求分析、产品设计与项目管理全流程。' ELSE description END WHERE category = '产品';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 涉及硬件与嵌入式方向，用于底层开发、驱动实现与软硬件协同。' ELSE description END WHERE category = '硬件';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是质量保障方向的核心技能，用于自动化测试、性能测试与测试体系建设。' ELSE description END WHERE category = '测试';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是网络方向的核心技能，涉及网络协议、网络架构与安全。' ELSE description END WHERE category = '网络';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是系统架构方向的核心能力，用于技术选型、架构设计与高可用保障。' ELSE description END WHERE category = '架构';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是操作系统方向的基础能力，用于系统管理、内核机制与底层性能优化。' ELSE description END WHERE category = '操作系统';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是区块链方向的核心技术，用于分布式账本、智能合约与去中心化应用开发。' ELSE description END WHERE category = '区块链';
UPDATE zhiyin_skills SET description = CASE WHEN description IS NULL OR description = '' THEN name || ' 是信息安全方向的核心能力，用于安全防护、漏洞治理与合规建设。' ELSE description END WHERE category = '安全';
-- 3.2 数据来源（行业标准/学术论文/GitHub招聘/企业官网 按 id 轮转）
UPDATE zhiyin_skills SET source = CASE id % 4
    WHEN 0 THEN '行业标准'
    WHEN 1 THEN '学术论文'
    WHEN 2 THEN 'GitHub招聘'
    ELSE '企业官网' END
  WHERE source IS NULL OR source = '';
-- 3.3 热度（60-98，确定性取值）
UPDATE zhiyin_skills SET heat = 60 + (id % 39) WHERE heat = 0;
-- 3.4 更新时间
UPDATE zhiyin_skills SET updated_at = now() WHERE updated_at IS NULL;

-- ========== 4. 公司库：字段补全 + 新增模拟公司 ==========
-- 4.1 种子公司补全
UPDATE zhiyin_companies SET address = '上海市徐汇区漕河泾开发区宜山路900号', website = 'https://www.zhiyin-tech.cn', salary_range = '20-45K·14薪', data_source = '猎聘', updated_at = now(), description = '专注企业级人工智能与人才智能服务的高新技术企业，为制造业、金融业提供 AI 人才解决方案。' WHERE id = 1;
UPDATE zhiyin_companies SET address = '北京市朝阳区望京SOHO T2 20层', website = 'https://www.weilai-content.com', salary_range = '15-35K·13薪', data_source = 'BOSS直聘', updated_at = now(), description = '聚焦 AI 原生内容创作与智能分发的内容科技公司，覆盖图文、音视频多形态内容。' WHERE id = 2;

-- 4.2 新增 12 条模拟公司样本
INSERT INTO zhiyin_companies (name, industry, city, scale, website, salary_range, data_source, address, description, created_at, updated_at) VALUES
    ('云帆科技', '云计算', '深圳', '500-999人', 'https://www.yunfan.cn', '20-40K·14薪', '猎聘', '深圳市南山区科技园南区科苑路15号', '专注云原生与大数据基础设施服务的高新技术企业，为多家金融机构提供混合云解决方案。', now(), now()),
    ('星辰智造', '智能制造', '苏州', '1000-9999人', 'https://www.xingchen-zm.com', '18-35K·13薪', 'BOSS直聘', '苏州市工业园区星湖街328号', '智能制造整体解决方案提供商，聚焦工业自动化、机器视觉与 AI 质检。', now(), now()),
    ('量子跃动', '人工智能', '北京', '100-499人', 'https://www.liangziyd.com', '30-60K·16薪', '猎聘', '北京市海淀区中关村大街27号', '聚焦大模型与智能体应用的前沿 AI 公司，核心团队来自一线大厂。', now(), now()),
    ('明澈数据', '数据服务', '杭州', '500-999人', 'https://www.mingche.io', '22-45K·14薪', 'BOSS直聘', '杭州市余杭区文一西路969号', '数据治理与数据分析服务商，帮助政企客户构建数据资产体系。', now(), now()),
    ('蓝鲸云服', '云服务', '上海', '1000-9999人', 'https://www.bluewhale-cloud.com', '25-50K·15薪', '智联招聘', '上海市浦东新区张江高科技园区', '一站式云服务与 SaaS 平台，服务覆盖互联网、零售、金融等行业。', now(), now()),
    ('磐石网络', '网络安全', '成都', '100-499人', 'https://www.panshi-sec.cn', '20-40K·13薪', '拉勾网', '成都市高新区天府大道北段', '专注攻防演练、数据安全与合规建设的安全服务公司。', now(), now()),
    ('青云教育', '在线教育', '武汉', '500-999人', 'https://www.qingyun-edu.com', '15-30K·13薪', 'BOSS直聘', '武汉市洪山区光谷软件园', '在线职业教育平台，提供 AI 与数据分析方向课程与实战训练。', now(), now()),
    ('万象传媒', '数字媒体', '广州', '1000-9999人', 'https://www.wanxiang-media.com', '18-32K·14薪', '智联招聘', '广州市天河区珠江新城华夏路', '数字内容与智能推荐驱动的传媒集团，覆盖资讯、短剧与直播。', now(), now()),
    ('灵犀智能', '智能硬件', '深圳', '100-499人', 'https://www.lingxi-ai.cn', '20-45K·14薪', '猎聘', '深圳市宝安区新安街道', '研发智能语音与视觉硬件的 AI 公司，产品应用于车载与消费电子。', now(), now()),
    ('恒锐电子', '电子制造', '合肥', '5000人以上', 'https://www.hengrue.com', '15-28K·12薪', '企业官网', '合肥市高新区创新产业园', '国内领先的电子元器件与 PCBA 制造企业，服务新能源与消费电子客户。', now(), now()),
    ('经纬出行', '出行科技', '南京', '500-999人', 'https://www.jingwei-trip.com', '16-32K·14薪', 'BOSS直聘', '南京市建邺区江东中路', '智慧出行与城市交通大数据运营企业，提供网约车与政企出行平台。', now(), now()),
    ('星河互联', '跨境电商', '长沙', '1000-9999人', 'https://www.xinghe-ecom.com', '15-30K·13薪', '企业官网', '长沙市岳麓区梅溪湖', '跨境电商与海外数字营销集团，业务覆盖欧美及东南亚市场。', now(), now());

-- ========== 5. 用户管理：字段补全 + 新增模拟用户 ==========
-- 5.1 种子用户补全
UPDATE zhiyin_user_profiles SET email = 'zhangchen@zhiyin-tech.cn', register_source = '企业官网', register_time = '2024-02-20 10:00:00', last_login = '2026-08-06 09:15:00', updated_at = now() WHERE id = 1;
UPDATE zhiyin_user_profiles SET email = 'liran@weilai-content.com', register_source = '微信小程序', register_time = '2024-06-15 14:30:00', last_login = '2026-08-05 21:20:00', updated_at = now() WHERE id = 2;

-- 5.2 新增 10 条模拟用户
INSERT INTO zhiyin_user_profiles (user_uid, phone, company, role, status, email, register_source, register_time, last_login, created_at, updated_at) VALUES
    ('wangfang', '13800000003', '云帆科技', 'HR', '正常', 'wangfang@yunfan.cn', '企业官网', '2024-01-15 10:20:00', '2026-08-06 09:30:00', now(), now()),
    ('liwei', '13800000004', '星辰智造', '用户', '正常', 'liwei@xingchen-zm.com', 'BOSS直聘', '2024-03-02 14:05:00', '2026-08-05 18:12:00', now(), now()),
    ('zhaomin', '13800000005', '量子跃动', 'HR', '正常', 'zhaomin@liangziyd.com', '猎聘', '2024-05-18 09:45:00', '2026-08-04 11:03:00', now(), now()),
    ('chenjing', '13800000006', '明澈数据', '用户', '正常', 'chenjing@mingche.io', '微信小程序', '2024-07-09 16:30:00', '2026-08-06 20:44:00', now(), now()),
    ('yangyang', '13800000007', '蓝鲸云服', 'HR', '正常', 'yangyang@bluewhale-cloud.com', '抖音', '2024-09-21 10:00:00', '2026-08-03 15:27:00', now(), now()),
    ('liujia', '13800000008', '磐石网络', '用户', '已禁用', 'liujia@panshi-sec.cn', '拉勾网', '2024-11-11 11:11:00', '2026-06-30 08:50:00', now(), now()),
    ('huangyu', '13800000009', '青云教育', 'HR', '正常', 'huangyu@qingyun-edu.com', '知乎', '2025-01-08 13:40:00', '2026-08-06 09:05:00', now(), now()),
    ('zhoukai', '13800000010', '万象传媒', '用户', '正常', 'zhoukai@wanxiang-media.com', '今日头条', '2025-03-19 15:25:00', '2026-08-02 22:31:00', now(), now()),
    ('wuxin', '13800000011', '灵犀智能', 'HR', '正常', 'wuxin@lingxi-ai.cn', '企业官网', '2025-05-27 09:15:00', '2026-08-06 08:47:00', now(), now()),
    ('sunling', '13800000012', '恒锐电子', '用户', '正常', 'sunling@hengrue.com', '邮件邀请', '2025-07-14 17:05:00', '2026-07-29 19:58:00', now(), now());

-- ========== 6. Dashboard 快照扩充（10 大岗位完全对齐） ==========
UPDATE zhiyin_dashboard_snapshots SET data = '[{"rank": 1, "name": "AI产品经理", "change": "+46%", "skills": "需求分析、产品设计、AIGC应用"}, {"rank": 2, "name": "数据治理工程师", "change": "+38%", "skills": "数据质量管理、元数据管理、数据安全"}, {"rank": 3, "name": "AIGC产品经理", "change": "+35%", "skills": "提示词工程、多模态应用、Agent编排"}, {"rank": 4, "name": "大模型算法工程师", "change": "+32%", "skills": "大模型微调、Prompt工程、推理优化"}, {"rank": 5, "name": "AI Agent工程师", "change": "+29%", "skills": "Agent框架、工具调用、多智能体协作"}, {"rank": 6, "name": "计算机视觉工程师", "change": "+26%", "skills": "目标检测、图像分割、多模态"}, {"rank": 7, "name": "推荐算法工程师", "change": "+24%", "skills": "召回算法、排序模型、特征工程"}, {"rank": 8, "name": "数据仓库工程师", "change": "+21%", "skills": "数仓建模、ETL调度、数据湖"}, {"rank": 9, "name": "前端开发工程师", "change": "+18%", "skills": "微前端架构、可视化大屏、跨端开发"}, {"rank": 10, "name": "后端开发工程师", "change": "+16%", "skills": "高并发架构、微服务治理、云原生"}]'::json, generated_at = now() WHERE snapshot_type = 'skillChangeTop';
UPDATE zhiyin_dashboard_snapshots SET data = '{"AI产品经理": [{"name": "需求分析", "value": 92}, {"name": "产品设计", "value": 88}, {"name": "AIGC应用", "value": 85}, {"name": "数据分析", "value": 78}, {"name": "用户研究", "value": 72}], "数据治理工程师": [{"name": "数据质量管理", "value": 90}, {"name": "元数据管理", "value": 85}, {"name": "数据安全", "value": 82}, {"name": "ETL", "value": 76}, {"name": "数据血缘", "value": 70}], "AIGC产品经理": [{"name": "提示词工程", "value": 91}, {"name": "多模态应用", "value": 86}, {"name": "Agent编排", "value": 83}, {"name": "产品设计", "value": 77}, {"name": "模型评估", "value": 71}], "大模型算法工程师": [{"name": "大模型微调", "value": 94}, {"name": "Prompt工程", "value": 89}, {"name": "分布式训练", "value": 84}, {"name": "推理优化", "value": 80}, {"name": "模型评估", "value": 75}], "AI Agent工程师": [{"name": "Agent框架", "value": 90}, {"name": "工具调用", "value": 85}, {"name": "多智能体协作", "value": 81}, {"name": "大模型应用", "value": 78}, {"name": "函数调用", "value": 72}], "计算机视觉工程师": [{"name": "目标检测", "value": 88}, {"name": "图像分割", "value": 83}, {"name": "多模态", "value": 79}, {"name": "OpenCV", "value": 74}, {"name": "模型部署", "value": 68}], "推荐算法工程师": [{"name": "召回算法", "value": 87}, {"name": "排序模型", "value": 84}, {"name": "特征工程", "value": 80}, {"name": "在线推理", "value": 75}, {"name": "数据挖掘", "value": 71}], "数据仓库工程师": [{"name": "数仓建模", "value": 89}, {"name": "ETL调度", "value": 84}, {"name": "数据湖", "value": 78}, {"name": "Spark", "value": 73}, {"name": "数据质量", "value": 67}], "前端开发工程师": [{"name": "微前端架构", "value": 86}, {"name": "可视化大屏", "value": 82}, {"name": "TypeScript", "value": 78}, {"name": "组件化", "value": 74}, {"name": "性能优化", "value": 70}], "后端开发工程师": [{"name": "高并发架构", "value": 90}, {"name": "微服务治理", "value": 85}, {"name": "云原生", "value": 79}, {"name": "Redis", "value": 76}, {"name": "分布式存储", "value": 72}]}'::json, generated_at = now() WHERE snapshot_type = 'hotSkillsData';
UPDATE zhiyin_dashboard_snapshots SET data = '{"pos-1": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [32, 48, 67, 89]}, {"name": "技能", "data": [15, 26, 44, 61]}], "milestones": [{"time": "2024", "event": "AIGC 技术爆发带动产品经理需求激增"}, {"time": "2025", "event": "提示词工程成为产品经理核心能力"}, {"time": "2026", "event": "复合型 AI 产品人才供不应求"}]}, "pos-2": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [18, 32, 58, 92]}, {"name": "技能", "data": [10, 20, 38, 62]}], "milestones": [{"time": "2024", "event": "数据合规监管持续趋严"}, {"time": "2025", "event": "数据要素市场化建设加速"}, {"time": "2026", "event": "数据治理岗位跃升为企业标配"}]}, "pos-3": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [12, 29, 55, 88]}, {"name": "技能", "data": [8, 18, 36, 59]}], "milestones": [{"time": "2024", "event": "大模型应用场景集中爆发"}, {"time": "2025", "event": "Agent 产品形态开始兴起"}, {"time": "2026", "event": "多模态产品经理持续走热"}]}, "pos-4": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [15, 34, 63, 96]}, {"name": "技能", "data": [9, 22, 42, 68]}], "milestones": [{"time": "2024", "event": "开源大模型能力井喷"}, {"time": "2025", "event": "微调与对齐技术逐步成熟"}, {"time": "2026", "event": "推理优化成为降本关键"}]}, "pos-5": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [8, 22, 49, 82]}, {"name": "技能", "data": [6, 16, 34, 58]}], "milestones": [{"time": "2024", "event": "Agent 框架崭露头角"}, {"time": "2025", "event": "工具调用生态日渐成型"}, {"time": "2026", "event": "多智能体协作成为主流范式"}]}, "pos-6": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [20, 33, 52, 78]}, {"name": "技能", "data": [12, 22, 36, 55]}], "milestones": [{"time": "2024", "event": "多模态视觉技术兴起"}, {"time": "2025", "event": "端侧视觉部署加速落地"}, {"time": "2026", "event": "视觉能力与大模型深度融合"}]}, "pos-7": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [22, 35, 53, 74]}, {"name": "技能", "data": [14, 24, 38, 54]}], "milestones": [{"time": "2024", "event": "内容推荐进入精细运营期"}, {"time": "2025", "event": "大模型能力持续赋能推荐系统"}, {"time": "2026", "event": "实时推荐成为平台标配"}]}, "pos-8": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [16, 28, 47, 72]}, {"name": "技能", "data": [11, 20, 34, 52]}], "milestones": [{"time": "2024", "event": "湖仓一体架构兴起"}, {"time": "2025", "event": "实时数仓逐步普及"}, {"time": "2026", "event": "数据资产化管理持续深化"}]}, "pos-9": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [25, 36, 50, 66]}, {"name": "技能", "data": [16, 25, 36, 48]}], "milestones": [{"time": "2024", "event": "微前端架构逐步普及"}, {"time": "2025", "event": "可视化大屏需求快速增长"}, {"time": "2026", "event": "跨端开发走向一体化"}]}, "pos-10": {"categories": ["2023", "2024", "2025", "2026"], "series": [{"name": "需求", "data": [30, 40, 53, 68]}, {"name": "技能", "data": [18, 27, 38, 50]}], "milestones": [{"time": "2024", "event": "云原生技术持续深化"}, {"time": "2025", "event": "微服务治理体系走向成熟"}, {"time": "2026", "event": "高并发架构能力日益稀缺"}]}}'::json, generated_at = now() WHERE snapshot_type = 'positionAreaDataMap';
UPDATE zhiyin_dashboard_snapshots SET data = '{"years": ["2023", "2024", "2025", "2026"], "series": [{"name": "AI产品经理", "data": [34, 56, 87, 126]}, {"name": "数据治理工程师", "data": [18, 32, 58, 92]}, {"name": "AIGC产品经理", "data": [12, 29, 55, 88]}]}'::json, generated_at = now() WHERE snapshot_type = 'positionTrendData';

COMMIT;
```

---

## 五、数据说明

- **岗位库**：36 条（2 种子 + 34 聚类）。聚类岗位 `definition` 为生成的岗位定义对象（codes/positionType/domain/positioning/introduction/responsibilitiesList/salaryTrend/demandTrend 等），岗位库页展示其中的岗位定义文本；`source` 按 5 个来源轮转填充。
- **技能库**：147 项，`description = 技能名 + 分类尾句`，`source` 按 `id % 4` 轮转，`heat = 60 + (id % 39)`。
- **公司库**：14 条，覆盖 云计算/智能制造/人工智能/数据服务/云服务/网络安全/在线教育/数字媒体/智能硬件/电子制造/出行科技/跨境电商 等 12 个行业、12 个城市。
- **用户管理**：12 条，角色 HR/用户、状态 正常/已禁用，注册来源含 企业官网/微信小程序/抖音/拉勾网/BOSS直聘/猎聘/知乎/今日头条/邮件邀请。
- **Dashboard 快照**：`skillChangeTop`（技能变化幅度TOP 10）、`hotSkillsData`（热门技能需求 10 岗位）、`positionAreaDataMap`（既有岗位能力动态 10 岗位，`pos-1`~`pos-10` 与 TOP 排名一一对应）、`positionTrendData`（岗位需求趋势 2023-2026）。三者岗位名称完全对齐，前端切换任意岗位即可联动展示对应热门技能需求。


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
-- ============================================================
-- 首页 Dashboard UI 迭代 · 快照模拟数据更新
-- 生成日期：2026-08-07
-- 更新范围：topNewPositions / industryCloudData / positionAreaDataMap
--           / positionTrendData / hotSkillsData / dataSourceCategoryList
-- 说明：仅 UPDATE 快照 JSON，不删除/不新增业务数据，可重复执行。
-- ============================================================
BEGIN;

-- ----- topNewPositions (10 条) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '[{"rank": 1, "id": "ai-agent-engineer", "name": "AI Agent工程师", "industry": "人工智能", "discoverTime": "2026-08-01", "heat": 98}, {"rank": 2, "id": "aigc-product-manager", "name": "AIGC产品经理", "industry": "互联网", "discoverTime": "2026-07-29", "heat": 92}, {"rank": 3, "id": "data-governance-engineer", "name": "数据治理工程师", "industry": "企业服务", "discoverTime": "2026-07-25", "heat": 86}, {"rank": 4, "id": "llm-algo-engineer", "name": "大模型算法工程师", "industry": "人工智能", "discoverTime": "2026-07-21", "heat": 84}, {"rank": 5, "id": "ai-product-manager", "name": "AI产品经理", "industry": "互联网", "discoverTime": "2026-07-18", "heat": 81}, {"rank": 6, "id": "cv-engineer", "name": "计算机视觉工程师", "industry": "人工智能", "discoverTime": "2026-07-14", "heat": 77}, {"rank": 7, "id": "recommend-engineer", "name": "推荐算法工程师", "industry": "互联网", "discoverTime": "2026-07-10", "heat": 72}, {"rank": 8, "id": "data-warehouse-engineer", "name": "数据仓库工程师", "industry": "大数据", "discoverTime": "2026-07-06", "heat": 68}, {"rank": 9, "id": "frontend-engineer", "name": "前端开发工程师", "industry": "互联网", "discoverTime": "2026-07-02", "heat": 64}, {"rank": 10, "id": "backend-engineer", "name": "后端开发工程师", "industry": "互联网", "discoverTime": "2026-06-28", "heat": 61}]'::json, generated_at = now()
WHERE snapshot_type = 'topNewPositions' AND snapshot_key = 'seed';


-- ----- industryCloudData (15 条) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '[{"name": "人工智能", "value": 98}, {"name": "金融", "value": 82}, {"name": "电商", "value": 76}, {"name": "智能制造", "value": 74}, {"name": "新能源", "value": 70}, {"name": "云计算", "value": 66}, {"name": "医疗", "value": 64}, {"name": "数据分析", "value": 60}, {"name": "教育", "value": 56}, {"name": "自动驾驶", "value": 55}, {"name": "半导体", "value": 50}, {"name": "文娱传媒", "value": 46}, {"name": "零售", "value": 42}, {"name": "生物医药", "value": 38}, {"name": "数字营销", "value": 34}]'::json, generated_at = now()
WHERE snapshot_type = 'industryCloudData' AND snapshot_key = 'seed';


-- ----- positionAreaDataMap (10 个岗位) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '{"pos-1": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [10, 15, 21, 28, 36, 45, 55, 66]}, {"name": "维持技能数量", "data": [23, 26, 29, 32, 36, 40, 44, 48]}, {"name": "下降技能数量", "data": [6, 7, 8, 9, 11, 13, 15, 17]}], "milestones": [{"time": "2023下半年", "event": "大模型技术成熟，AI 产品经理岗位需求萌芽"}, {"time": "2024下半年", "event": "AIGC 技术爆发带动产品经理需求激增"}, {"time": "2026上半年", "event": "复合型 AI 产品人才供不应求"}]}, "pos-2": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [12, 17, 23, 30, 38, 47, 57, 68]}, {"name": "维持技能数量", "data": [24, 27, 30, 33, 37, 41, 45, 49]}, {"name": "下降技能数量", "data": [7, 8, 9, 10, 12, 14, 16, 18]}], "milestones": [{"time": "2023下半年", "event": "数据合规监管体系初步建立"}, {"time": "2024下半年", "event": "数据要素市场化建设加速"}, {"time": "2026上半年", "event": "数据治理岗位跃升为企业标配"}]}, "pos-3": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [14, 19, 25, 32, 40, 49, 59, 70]}, {"name": "维持技能数量", "data": [25, 28, 31, 34, 38, 42, 46, 50]}, {"name": "下降技能数量", "data": [8, 9, 10, 11, 13, 15, 17, 19]}], "milestones": [{"time": "2023下半年", "event": "大模型应用场景集中爆发"}, {"time": "2024下半年", "event": "Agent 产品形态开始兴起"}, {"time": "2026上半年", "event": "多模态产品经理成为稀缺人才"}]}, "pos-4": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [16, 21, 27, 34, 42, 51, 61, 72]}, {"name": "维持技能数量", "data": [26, 29, 32, 35, 39, 43, 47, 51]}, {"name": "下降技能数量", "data": [9, 10, 11, 12, 14, 16, 18, 20]}], "milestones": [{"time": "2023下半年", "event": "GPT 类大模型席卷各行业"}, {"time": "2024下半年", "event": "开源模型降低训练门槛，微调需求旺盛"}, {"time": "2026上半年", "event": "推理优化成为降本增效关键能力"}]}, "pos-5": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [18, 23, 29, 36, 44, 53, 63, 74]}, {"name": "维持技能数量", "data": [27, 30, 33, 36, 40, 44, 48, 52]}, {"name": "下降技能数量", "data": [10, 11, 12, 13, 15, 17, 19, 21]}], "milestones": [{"time": "2023下半年", "event": "Agent 概念在业内首次升温"}, {"time": "2024下半年", "event": "工具调用范式落地，Agent 开发需求激增"}, {"time": "2026上半年", "event": "多智能体协作成为企业标配"}]}, "pos-6": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [20, 25, 31, 38, 46, 55, 65, 76]}, {"name": "维持技能数量", "data": [28, 31, 34, 37, 41, 45, 49, 53]}, {"name": "下降技能数量", "data": [11, 12, 13, 14, 16, 18, 20, 22]}], "milestones": [{"time": "2023下半年", "event": "视觉大模型重构传统 CV 技术栈"}, {"time": "2024下半年", "event": "多模态融合应用快速落地"}, {"time": "2026上半年", "event": "端侧视觉推理需求上升"}]}, "pos-7": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [22, 27, 33, 40, 48, 57, 67, 78]}, {"name": "维持技能数量", "data": [29, 32, 35, 38, 42, 46, 50, 54]}, {"name": "下降技能数量", "data": [12, 13, 14, 15, 17, 19, 21, 23]}], "milestones": [{"time": "2023下半年", "event": "推荐系统进入深度学习深水区"}, {"time": "2024下半年", "event": "大模型赋能个性化推荐"}, {"time": "2026上半年", "event": "内容理解与推荐一体化成为趋势"}]}, "pos-8": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [24, 29, 35, 42, 50, 59, 69, 80]}, {"name": "维持技能数量", "data": [30, 33, 36, 39, 43, 47, 51, 55]}, {"name": "下降技能数量", "data": [13, 14, 15, 16, 18, 20, 22, 24]}], "milestones": [{"time": "2023下半年", "event": "实时数仓架构逐步普及"}, {"time": "2024下半年", "event": "数据湖仓一体理念落地"}, {"time": "2026上半年", "event": "湖仓一体化平台成为主流"}]}, "pos-9": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [26, 31, 37, 44, 52, 61, 71, 82]}, {"name": "维持技能数量", "data": [31, 34, 37, 40, 44, 48, 52, 56]}, {"name": "下降技能数量", "data": [14, 15, 16, 17, 19, 21, 23, 25]}], "milestones": [{"time": "2023下半年", "event": "微前端与跨端技术持续演进"}, {"time": "2024下半年", "event": "AI 辅助编程工具渗透前端开发"}, {"time": "2026上半年", "event": "低代码平台分流部分前端需求"}]}, "pos-10": {"categories": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "新增技能数量", "data": [28, 33, 39, 46, 54, 63, 73, 84]}, {"name": "维持技能数量", "data": [32, 35, 38, 41, 45, 49, 53, 57]}, {"name": "下降技能数量", "data": [15, 16, 17, 18, 20, 22, 24, 26]}], "milestones": [{"time": "2023下半年", "event": "云原生架构成为后端主流"}, {"time": "2024下半年", "event": "AI 代码助手提升开发效率"}, {"time": "2026上半年", "event": "智能体服务端需求催生新方向"}]}}'::json, generated_at = now()
WHERE snapshot_type = 'positionAreaDataMap' AND snapshot_key = 'seed';


-- ----- positionTrendData (6 条折线 · 8 个区间) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '{"years": ["2023上半年", "2023下半年", "2024上半年", "2024下半年", "2025上半年", "2025下半年", "2026上半年", "2026下半年"], "series": [{"name": "AI产品经理", "data": [22, 28, 36, 45, 58, 74, 95, 120]}, {"name": "大模型算法工程师", "data": [18, 26, 38, 52, 70, 88, 105, 128]}, {"name": "AI Agent工程师", "data": [10, 18, 30, 46, 64, 85, 110, 140]}, {"name": "前端开发工程师", "data": [48, 45, 42, 38, 35, 31, 28, 25]}, {"name": "后端开发工程师", "data": [52, 50, 47, 44, 40, 37, 34, 31]}, {"name": "推荐算法工程师", "data": [40, 39, 36, 32, 28, 24, 20, 17]}]}'::json, generated_at = now()
WHERE snapshot_type = 'positionTrendData' AND snapshot_key = 'seed';


-- ----- hotSkillsData (10 个岗位) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '{"AI产品经理": [{"name": "需求分析", "value": 92}, {"name": "产品设计", "value": 88}, {"name": "AIGC应用", "value": 85}, {"name": "数据分析", "value": 78}, {"name": "用户研究", "value": 72}, {"name": "项目管理", "value": 66}, {"name": "商业分析", "value": 62}, {"name": "原型设计", "value": 58}], "数据治理工程师": [{"name": "数据质量管理", "value": 90}, {"name": "元数据管理", "value": 85}, {"name": "数据安全", "value": 82}, {"name": "ETL", "value": 76}, {"name": "数据血缘", "value": 70}, {"name": "数据标准", "value": 66}, {"name": "数据分类分级", "value": 62}, {"name": "数据合规", "value": 58}], "AIGC产品经理": [{"name": "提示词工程", "value": 91}, {"name": "多模态应用", "value": 86}, {"name": "Agent编排", "value": 83}, {"name": "产品设计", "value": 77}, {"name": "模型评估", "value": 71}, {"name": "需求分析", "value": 67}, {"name": "数据标注", "value": 63}, {"name": "内容策划", "value": 59}], "大模型算法工程师": [{"name": "大模型微调", "value": 94}, {"name": "Prompt工程", "value": 89}, {"name": "分布式训练", "value": 84}, {"name": "推理优化", "value": 80}, {"name": "模型评估", "value": 75}, {"name": "数据处理", "value": 70}, {"name": "RAG应用", "value": 66}, {"name": "模型安全", "value": 62}], "AI Agent工程师": [{"name": "Agent框架", "value": 90}, {"name": "工具调用", "value": 85}, {"name": "多智能体协作", "value": 81}, {"name": "大模型应用", "value": 78}, {"name": "函数调用", "value": 72}, {"name": "提示工程", "value": 68}, {"name": "工作流编排", "value": 64}, {"name": "记忆管理", "value": 60}], "计算机视觉工程师": [{"name": "目标检测", "value": 89}, {"name": "图像分割", "value": 84}, {"name": "多模态理解", "value": 79}, {"name": "模型压缩", "value": 74}, {"name": "数据标注", "value": 68}, {"name": "3D视觉", "value": 65}, {"name": "视频理解", "value": 61}, {"name": "端侧部署", "value": 57}], "推荐算法工程师": [{"name": "召回算法", "value": 88}, {"name": "排序模型", "value": 84}, {"name": "特征工程", "value": 79}, {"name": "多目标优化", "value": 74}, {"name": "冷启动策略", "value": 68}, {"name": "用户画像", "value": 65}, {"name": "实时计算", "value": 61}, {"name": "大模型推荐", "value": 58}], "数据仓库工程师": [{"name": "数仓建模", "value": 86}, {"name": "ETL调度", "value": 82}, {"name": "数据湖", "value": 77}, {"name": "实时计算", "value": 72}, {"name": "数据血缘", "value": 66}, {"name": "SQL优化", "value": 62}, {"name": "数据可视化", "value": 58}, {"name": "湖仓一体", "value": 54}], "前端开发工程师": [{"name": "微前端架构", "value": 85}, {"name": "可视化大屏", "value": 80}, {"name": "跨端开发", "value": 76}, {"name": "TypeScript", "value": 72}, {"name": "Vite构建", "value": 66}, {"name": "性能优化", "value": 63}, {"name": "组件库开发", "value": 59}, {"name": "WebGL", "value": 55}], "后端开发工程师": [{"name": "高并发架构", "value": 84}, {"name": "微服务治理", "value": 80}, {"name": "云原生", "value": 75}, {"name": "Go语言", "value": 71}, {"name": "分布式事务", "value": 67}, {"name": "消息队列", "value": 63}, {"name": "容器编排", "value": 59}, {"name": "可观测性", "value": 55}]}'::json, generated_at = now()
WHERE snapshot_type = 'hotSkillsData' AND snapshot_key = 'seed';


-- ----- dataSourceCategoryList (5 条) -----
UPDATE zhiyin_dashboard_snapshots
SET data = '[{"name": "招聘网站", "value": 35, "color": "#F56C2D"}, {"name": "企业官网", "value": 24, "color": "#409EFF"}, {"name": "行业报告", "value": 18, "color": "#67C23A"}, {"name": "社区数据", "value": 13, "color": "#E6A23C"}, {"name": "政策数据", "value": 10, "color": "#9B59B6"}]'::json, generated_at = now()
WHERE snapshot_type = 'dataSourceCategoryList' AND snapshot_key = 'seed';


COMMIT;

```

---

## 七、简历解析模块新表迁移（2026-08-09）

> 依据交接文档 22.md（简历解析编辑保存 + 人岗匹配规则引擎）执行，仅新建数据表，未删除/清空任何既有表与数据。

### 7.1 新增表

| 表 | 说明 | 状态 |
|----|------|------|
| `zhiyin_resumes` | 简历解析记录存储（id / user_id / task_id / resume_id(UNIQUE) / name / basic_info JSONB / full_data JSONB / created_at / updated_at） | 新建成功，0 行（等待真实写入） |

配套索引：`idx_zhiyin_resumes_user(user_id)`；`resume_id` UNIQUE 约束。

### 7.2 迁移脚本

`backend/scripts/zhiyin_resumes.sql`（幂等，`IF NOT EXISTS`，可重复执行）：

```bash
MSYS_NO_PATHCONV=1 docker exec -i postgres psql -U postgres -d yuxi -v ON_ERROR_STOP=1 < backend/scripts/zhiyin_resumes.sql
```

### 7.3 数据校验（2026-08-09）

| 表 | 执行前 | 执行后 | 结论 |
|----|--------|--------|------|
| zhiyin_positions | 36 | 36 | 未变 |
| zhiyin_skills | 314 | 314 | 未变 |
| zhiyin_companies | 14 | 14 | 未变 |
| zhiyin_user_profiles | 12 | 12 | 未变 |
| zhiyin_position_skills | 257 | 257 | 未变 |
| zhiyin_jobs | 25000 | 25000 | 未变 |
| zhiyin_match_results | 0 | 0 | 未变 |
| zhiyin_dashboard_snapshots | 10 | 10 | 未变 |
| zhiyin_resumes | 不存在 | 0（新表） | 新建成功 |

> 说明：11.md（全景图谱）所需字段（zhiyin_positions.tags/icon/stars/develop_year/source_count/company_count、zhiyin_companies.salary_range、zhiyin_user_profiles.email/register_source/register_time/last_login）均已存在；数据补全脚本 `zhiyin_data_fill.sql` 已于 2026-08-07 执行且当前数据与之一致，本次未重复执行，未覆盖任何业务数据。

---

## 八、前端依赖持久化 + 数据持久化确认（2026-08-09）

> 背景：合并 main 后引入 `three`（Three.js，全景 3D 图）依赖，原先仅容器内临时 `pnpm install`，容器重建即丢失。

### 8.1 依赖固化（宿主机 node_modules）

`docker-compose.yml` 的 web 服务新增挂载，使容器读取**宿主机** `./web/node_modules`：

```yaml
volumes:
  - ./web/src:/app/src
  - ./web/public:/app/public
  - ./web/index.html:/app/index.html
  - ./web/vite.config.js:/app/vite.config.js
  - ./web/package.json:/app/package.json        # 新增
  - ./web/pnpm-lock.yaml:/app/pnpm-lock.yaml    # 新增
  - ./web/node_modules:/app/node_modules        # 新增
```

**安装方式（重要）**：宿主机是 Windows、容器是 Linux，Vite 依赖的 esbuild 为平台相关二进制。若在 Windows 宿主直接 `pnpm install`，node_modules 里是 win32 二进制，挂载进 Linux 容器会崩溃。因此通过一次性容器在 **Linux 环境**执行 `pnpm install`，把依赖写入宿主 `./web/node_modules`：

```bash
docker-compose stop web
docker-compose run --rm web sh -c "cd /app && pnpm install --lockfile=false --registry=https://registry.npmmirror.com"
docker-compose up -d web
```

> 注：`--frozen-lockfile` 会因仓库锁文件 `overrides` 与 package.json 不匹配报错（既有问题，不影响 node_modules）；首次 `pnpm install` 在 Windows 单文件 bind-mount 上重写锁文件会报 `EBUSY`，故用 `--lockfile=false` 跳过锁文件写入。

验证：`/app/node_modules/three` 解析到挂载目录 `.pnpm/three@0.185.1`；`@esbuild/linux-x64` 二进制存在；重启/down 后依赖仍在宿主机目录，不再依赖容器临时层。

### 8.2 数据库数据持久化确认

| 服务 | 存储方式 | 持久化 |
|------|----------|--------|
| postgres | 命名卷 `tzbtzbtzb-app_postgres_data` → /var/lib/postgresql/data | 重启/关机/down 均保留 |
| minio / milvus / etcd / neo4j / redis | 宿主目录 `D:\tzbtzbtzb-app\docker\volumes\...` bind-mount | 保留 |

校验：`zhiyin_resumes` 表存在（0 行，等待真实写入）；36 岗位 / 314 技能 / 14 公司 / 12 用户 / 25000 职位等业务数据完整无丢失。

