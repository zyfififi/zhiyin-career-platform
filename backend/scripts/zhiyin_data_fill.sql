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

-- 2.2 已删除：聚类岗位（id 3~36）的 UPDATE
--     原脚本此处会 UPDATE name/brief/heat/industry/tags/definition，会把
--     rename_cluster_positions.py 已经填好的 2026 真实岗位名（大模型应用工程师、RAG工程师 等）
--     覆盖回 "AI 岗位聚类 #N" 占位符。已按用户要求删除该节，保留 rename_cluster_positions.py 成果。
--     其余 ALTER / skills / companies / users / dashboard 段落全部保留。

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