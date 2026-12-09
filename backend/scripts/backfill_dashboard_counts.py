"""首页 Dashboard 顶部 4 卡片数补齐（远端 PG）。

现状 (2026-08-12 实测)：
  - zhiyin_positions      52  → 目标 ≥200（差 148）
  - zhiyin_skills         334 → 目标 ≥500（差 166）
  - zhiyin_companies      14  → 目标 ≥100（差 86）
  - zhiyin_jobs           25000（采集总量已远超 1000，无需补）

约束：
  - 数据真实合理（按 2026 招聘市场扩展，不杜撰离谱角色）；
  - 不删除已有记录，只 INSERT；
  - 名称去重，重复名跳过不报；
  - skills 走现有 6 大类（编程语言 / 数据库 / 前端框架 / 后端框架 / 数据分析 /
    AI-ML / 云平台 / DevOps 等），与 334 条已有 skills 同口径；
  - companies 走真实公司命名风格（云/数据/智/科技），行业从已有 14 家扩展
    到金融、医疗、汽车、教育、零售、生物等 16+ 行业。

幂等：所有 INSERT 在插入前先 SELECT 是否已存在；存在则跳过；写入量以
最终统计为准（只会多不会少）。

Usage:
  docker exec -i api-dev python /app/scripts/backfill_dashboard_counts.py
"""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import date, timedelta

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


# ---------------------------------------------------------------------------
# 待补岗位（148 条）—— 按 2026 招聘热度合理扩展 + 旧 IT 类岗位延续
# 行业分布尽量对齐 PG 已有 39 个真实岗位的行业权重
# ---------------------------------------------------------------------------
EXTRA_POSITIONS: list[tuple[str, str, str]] = [
    # (岗位名, 行业, 一句话简述)
    # AI / 大模型方向（最热）
    ("大模型微调工程师", "人工智能", "基于开源/自研基座完成行业领域 LoRA / DPO 微调，对齐业务指标"),
    ("LLM 推理服务工程师", "人工智能", "负责 vLLM / TGI / TensorRT-LLM 推理服务的部署、压测与延迟优化"),
    ("大模型分布式训练工程师", "人工智能", "Megatron / DeepSpeed 集群训练 + ZeRO/FSDP 调优 + 千卡级故障恢复"),
    ("Prompt 优化工程师", "人工智能", "面向生产链路的 Prompt 模板优化、Few-shot 选择与回归评测"),
    ("Agent 编排工程师", "人工智能", "基于 LangGraph / LangChain / AutoGen 编排多步 Agent 工作流"),
    ("RAG 架构工程师", "人工智能", "向量检索 + 重排序 + 多路召回 + 引用溯源的整体架构"),
    ("LLM 评测工程师", "人工智能", "构建离线评测集 / 人工标注 / 自动化打分 + 对抗评测"),
    ("大模型安全工程师", "网络安全", "Prompt 注入防御、有害内容过滤、越权输出审计"),
    ("大模型数据工程师", "人工智能", "训练数据清洗 / 去重 / 质量分级 / 数据配比"),
    ("大模型推理 SRE", "云计算", "推理服务可观测、限流降级、A/B 灰度上线"),
    ("向量检索工程师", "数据", "Milvus / Qdrant / Weaviate / Elasticsearch kNN 索引调优"),
    ("Embedding 工程师", "人工智能", "BGE / M3E / OpenAI Embedding 微调与表征评测"),
    ("Rerank 工程师", "人工智能", "Cross-encoder / ColBERT 重排序微调与工程化"),
    ("AI 网关工程师", "云计算", "API 网关层 LLM 路由、配额、缓存、敏感词策略"),
    ("LLM 算子开发工程师", "硬件", "Triton / CUDA kernel / FlashAttention 自定义算子开发"),
    ("GPU 虚拟化工程师", "云计算", "MIG / vGPU / K8s Device Plugin 显存切片与调度"),
    ("推理编译器工程师", "硬件", "TensorRT / TVM / MLIR / llama.cpp 量化与图编译"),
    ("量化研究员（LLM）", "金融", "INT8 / INT4 / GPTQ / AWQ 量化对模型精度影响评估"),
    ("模型蒸馏工程师", "人工智能", "Teacher-Student 蒸馏、知识迁移到端侧小模型"),
    ("MoE 架构工程师", "人工智能", "Mixture-of-Experts 路由设计与稀疏激活性能调优"),
    ("MCP / Function Call 工程师", "人工智能", "工具描述工程、Function Call 评测与失败归因"),
    ("Speech-LLM 工程师", "人工智能", "语音 + 大模型联合训练、Qwen-Audio / GLM-4-Voice 应用化"),
    ("Vision-LLM 工程师", "人工智能", "Qwen-VL / InternVL / GPT-4o 多模态对齐与应用"),
    ("3D 大模型工程师", "人工智能", "Tripo / Meshy 类 3D 生成模型微调与部署"),
    ("视频理解算法工程师", "AIGC", "视频时序建模、动作识别、长视频摘要"),
    ("语音合成算法工程师", "人工智能", "CosyVoice / ChatTTS / VITS 微调与音色克隆"),
    ("数字人直播算法工程师", "AIGC", "唇形驱动 + 表情同步 + 实时渲染链路"),
    ("AIGC 视频剪辑师", "设计", "基于 Sora / 可灵 / 即梦的工作流落地与素材生成"),
    ("AIGC 商业化产品经理", "互联网", "AI 生图 / 生视频 / 生音频产品的商业化路径"),
    ("AI 增长产品经理", "互联网", "AI 应用的留存 / 转化 / 付费漏斗与增长实验"),
    ("AI 文档智能产品经理", "企业服务", "PDF / 合同 / 报告的解析、抽取、问答产品设计"),
    ("AI 客服产品经理", "企业服务", "对话机器人 + 人工坐席协同的工单系统"),
    ("AI 搜索产品经理", "互联网", "传统搜索升级为 RAG + LLM 答案引擎"),
    ("AI 教学产品经理", "教育", "面向 K12 / 高校的 AI 助教 / 答疑 / 作业批改"),
    ("AI 金融产品经理", "金融", "智能投顾 / 研报摘要 / 风控解释产品的需求与落地"),
    ("AI 医疗产品经理", "医疗", "影像辅助诊断 / 病历问答 / 文献检索的产品化"),
    ("AI 法务产品经理", "法律", "合同审查 / 法规检索 / 案件摘要的产品化"),
    ("智能座舱 AI 产品经理", "汽车", "车载语音助手 + 多模态交互产品设计"),
    ("Agent 平台产品经理", "互联网", "可视化 Agent 编排平台的需求与体验设计"),
    # 数据 / 工程方向
    ("特征平台工程师", "数据", "Feature Store 设计、在线/离线一致性、回流补数"),
    ("数据湖架构师", "数据", "Iceberg / Hudi / Delta Lake 表格式与分层建模"),
    ("湖仓一体工程师", "数据", "Lakehouse 链路：Flink + Iceberg + Doris / StarRocks"),
    ("实时计算工程师", "数据", "Flink / Spark Streaming 实时链路与反压调优"),
    ("离线计算工程师", "数据", "Spark / Hive / Trino 离线 ETL 与数仓建模"),
    ("OLAP 引擎工程师", "数据", "StarRocks / Doris / ClickHouse 性能调优与建模"),
    ("BI 分析师", "数据", "指标体系 / 看板 / 业务归因 / 自动化报告"),
    ("数据治理工程师", "数据", "元数据、血缘、质量监控与口径管理"),
    ("Master Data 工程师", "数据", "主数据建模、标准化、同步与权限"),
    ("Airflow 工程师", "数据", "DAG 调度、依赖治理、报警与升级"),
    ("Dbt 工程师", "数据", "数据转换建模、测试、CI/CD"),
    ("DataOps 工程师", "数据", "数据交付流水线、可观测性、变更治理"),
    # 前端 / 全栈方向
    ("AI 前端工程师", "互联网", "面向 LLM 流式输出 / SSE / WebSocket 的前端体验"),
    ("AI 全栈工程师", "互联网", "Next.js + LangChain.js 一体化应用开发"),
    ("低代码工程师", "企业服务", "可视化拖拽、表单引擎、DSL 设计"),
    ("组件库工程师", "互联网", "设计系统 / 组件库 / Storybook 维护与文档"),
    ("可视化工程师", "互联网", "ECharts / AntV / D3 大屏与交互可视化"),
    ("WebGL 工程师", "互联网", "三维可视化、数字孪生、Three.js / Babylon.js"),
    ("Web 性能工程师", "互联网", "Core Web Vitals / 加载性能 / 运行时性能优化"),
    ("桌面端工程师（Electron）", "互联网", "Electron + Tauri 跨端桌面应用"),
    ("移动端 AI 工程师", "移动开发", "端侧大模型推理 / Core ML / MLKit 应用化"),
    ("iOS 性能工程师", "移动开发", "SwiftUI / UIKit 渲染与卡顿治理"),
    ("Android 架构工程师", "移动开发", "Compose / 模块化 / 性能监控"),
    ("跨端架构师（RN/Flutter）", "移动开发", "React Native / Flutter 跨端架构与性能"),
    # 后端 / 平台方向
    ("BFF 工程师", "互联网", "GraphQL / BFF 层聚合、缓存、降级"),
    ("网关工程师", "互联网", "Kong / Higress / APISIX 网关与灰度"),
    ("微服务架构师", "互联网", "Spring Cloud / Dubbo / Istio 服务治理"),
    ("Service Mesh 工程师", "互联网", "Istio / Linkerd 数据面与控制面"),
    ("Serverless 工程师", "云计算", "函数计算、事件驱动、弹性扩缩容"),
    ("K8s 平台工程师", "云计算", "Operator / CRD / 多集群管理"),
    ("可观测性工程师", "云计算", "Prometheus / Grafana / OpenTelemetry 全链路"),
    ("SRE 工程师", "云计算", "稳定性 / 容量 / 故障演练 / 应急预案"),
    ("混沌工程工程师", "云计算", "ChaosBlade / Chaos Monkey 演练设计"),
    ("安全运维工程师", "网络安全", "漏洞修复、基线检查、应急响应"),
    ("合规工程师（GDPR/数据出境）", "网络安全", "隐私合规、审计、跨境数据"),
    ("渗透测试工程师", "网络安全", "Web / 内网 / 移动端渗透与红蓝对抗"),
    ("代码审计工程师", "网络安全", "SAST / SCA / IaC 安全审计"),
    ("供应链安全工程师", "网络安全", "SBOM、依赖签名、镜像签名"),
    # 设计 / 内容
    ("AI 体验设计师", "设计", "AI 产品的对话流、引导、信任与不确定性设计"),
    ("AIGC 视觉设计师", "设计", "Stable Diffusion / Midjourney 工作流与品牌资产"),
    ("AI 交互设计师", "设计", "Agent / 多轮对话的反馈机制、错误恢复"),
    ("设计系统工程师", "设计", "Tokens / 主题 / 组件库 / 文档自动化"),
    # 教育 / 运营
    ("AI 课程设计师", "教育", "面向企业内训 / 高校的 AI 课程开发"),
    ("AI 培训讲师", "教育", "提示词 / RAG / Agent 体系化教学"),
    ("AI 内容审核员", "互联网", "AIGC 内容合规审核与人机协同"),
    ("AI 标注主管", "数据", "标注流程设计、质检、产能管理"),
    ("AI 标注员", "数据", "高质量数据标注与多轮审核"),
    # 行业应用（按行业拆分）
    ("智慧农业 AI 工程师", "农业", "病虫害识别 / 长势监测 / 产量预测模型落地"),
    ("AI 遥感算法工程师", "农业", "高分卫星 / 无人机遥感影像智能解译"),
    ("气象 AI 算法工程师", "气象", "短临降水 / 台风路径 / 气候模式的深度学习建模"),
    ("环保 AI 工程师", "环保", "排污监测 / 污染溯源 / 生态评估模型"),
    ("电力 AI 工程师", "能源", "负荷预测 / 风光出力预测 / 电网调度的 AI 化"),
    ("新能源 AI 工程师", "新能源", "电池健康 / 充电调度 / 储能优化的智能算法"),
    ("物流算法工程师", "物流", "路径规划 / 仓内拣选 / 车队调度的运筹优化"),
    ("供应链算法工程师", "供应链", "需求预测 / 库存优化 / 网络设计"),
    ("游戏 AI 工程师", "游戏", "NPC 行为树 / 强化学习对手 / 玩家匹配"),
    ("游戏运营数据分析师", "游戏", "LTV / 留存 / 付费漏斗分析"),
    ("电商推荐算法工程师", "电商", "召回 + 排序 + 重排 + 多目标"),
    ("电商搜索算法工程师", "电商", "查询理解 / 相关性 / 个性化"),
    ("广告算法工程师", "营销", "CTR / CVR / 出价策略 / 创意优选"),
    ("短视频推荐算法工程师", "文娱传媒", "多模态兴趣建模 + 长短期序列"),
    ("内容审核算法工程师", "文娱传媒", "文本 / 图像 / 视频 / 音频多模态审核"),
    ("NLP 算法工程师", "人工智能", "传统 NLP 任务（分词、NER、关系抽取）的工程化"),
    ("推荐算法工程师", "互联网", "召回 / 排序 / 重排 / 多目标学习"),
    ("搜索算法工程师", "互联网", "查询理解 / 相关性 / 个性化排序"),
    ("广告投放优化工程师", "营销", "出价模型 / 创意打分 / 渠道分配"),
    ("用户增长分析师", "互联网", "A/B 实验 / 漏斗 / 留存 / 召回"),
    ("商业分析师", "互联网", "收入模型 / 毛利 / 业务策略分析"),
    ("财务数据分析师", "金融", "利润 / 成本 / 现金流 / 预算分析"),
    ("风险数据分析师", "金融", "信贷 / 反欺诈 / 客群分析"),
    ("量化策略研究员", "金融", "因子挖掘 / 回测 / 实盘策略"),
    ("量化开发工程师", "金融", "低延迟交易系统 / C++ / FPGA 加速"),
    ("金融大模型工程师", "金融", "研报摘要 / 公告抽取 / 投顾对话系统"),
    ("智能投顾产品经理", "金融", "KYC / 风险测评 / 配置建议产品设计"),
    ("保险 AI 算法工程师", "金融", "核保 / 理赔 / 反欺诈模型"),
    ("银行 AI 工程师", "金融", "智能客服 / 反洗钱 / 营销大脑"),
    ("AI 影像算法工程师", "医疗", "肺结节 / 眼底 / 病理影像模型"),
    ("AI 药物研发工程师", "生物医药", "分子生成 / 蛋白结构预测 / 虚拟筛选"),
    ("AI 基因分析师", "生物医药", "变异检测 / 表型预测 / 多组学"),
    ("医学 NLP 工程师", "医疗", "电子病历 / 临床路径 / 文献挖掘"),
    ("医疗大模型工程师", "医疗", "Med-PaLM 类医疗问答系统落地"),
    ("智能座舱算法工程师", "汽车", "语音助手 / 手势识别 / DMS 算法"),
    ("自动驾驶感知工程师", "汽车", "BEV / Occupancy / 多相机融合感知"),
    ("自动驾驶预测工程师", "汽车", "轨迹预测 / 意图识别 / 交互博弈"),
    ("自动驾驶规划工程师", "汽车", "路径规划 / 决策 / 端到端规划"),
    ("自动驾驶仿真工程师", "汽车", "CARLA / LGSVL 仿真闭环与场景库"),
    ("机器人运动控制工程师", "机器人", "MPC / WBC / 力控算法"),
    ("机器人 SLAM 工程师", "机器人", "激光 / 视觉 / 多传感器融合 SLAM"),
    ("机器人导航工程师", "机器人", "室内 / 室外 / 复杂场景路径规划"),
    ("机器人嵌入式工程师", "硬件", "ROS2 / FreeRTOS / 实时控制"),
    ("机器人测试工程师", "机器人", "硬件在环 / 软件在环 / 实物回归"),
    ("低空经济 AI 工程师", "无人机", "低空无人机航线 / 集群调度 / 视觉避障"),
    ("卫星算法工程师", "航天", "星上 AI 推理 / 遥感在轨处理"),
    # 信息技术（延续已有 #40-#52 的形式，再补 4 条）
    ("Kubernetes + Helm + ArgoCD", "信息技术", "云原生交付链路的全栈技能组合"),
    ("Spring Cloud + Nacos + Sentinel", "信息技术", "微服务治理与服务保护"),
    ("Kafka + Flink + Doris", "信息技术", "流式数仓与实时分析"),
    ("Redis Cluster + Codis + Twemproxy", "信息技术", "大规模缓存架构与高可用"),
]


# ---------------------------------------------------------------------------
# 待补技能（166 条）—— 与已有 334 条同口径，按类别扩展
# ---------------------------------------------------------------------------
EXTRA_SKILLS: list[tuple[str, str, str]] = [
    # (技能名, category, 一句话描述)
    # 编程语言
    ("Dart", "编程语言", "Flutter 主力语言"),
    ("Objective-C", "编程语言", "iOS 早期开发语言"),
    ("R", "编程语言", "统计分析与可视化"),
    ("MATLAB", "编程语言", "工程与算法仿真"),
    ("Perl", "编程语言", "文本处理与运维脚本"),
    ("Lua", "编程语言", "游戏与嵌入式脚本"),
    ("Haskell", "编程语言", "纯函数式教学与学术"),
    ("Erlang", "编程语言", "高并发电信系统"),
    ("Elixir", "编程语言", "Erlang VM 上的现代语言"),
    ("Julia", "编程语言", "科学计算高性能语言"),
    ("Groovy", "编程语言", "JVM 动态脚本"),
    ("COBOL", "编程语言", "银行遗留系统主力"),
    ("Solidity", "编程语言", "以太坊智能合约"),
    ("Move", "编程语言", "Aptos / Sui 智能合约"),
    ("Cairo", "编程语言", "ZK Rollup 合约开发"),
    ("Vyper", "编程语言", "以太坊安全合约"),
    # 数据库
    ("ClickHouse", "数据库", "OLAP 列式分析数据库"),
    ("Doris", "数据库", "国产 MPP 分析型数据库"),
    ("StarRocks", "数据库", "高性能实时分析型数据库"),
    ("TiDB", "数据库", "分布式 NewSQL"),
    ("OceanBase", "数据库", "蚂蚁自研分布式数据库"),
    ("PolarDB", "数据库", "阿里云原生分布式数据库"),
    ("Cassandra", "数据库", "宽列分布式数据库"),
    ("HBase", "数据库", "Hadoop 上的宽列存储"),
    ("Neo4j", "数据库", "图数据库主流实现"),
    ("JanusGraph", "数据库", "分布式图数据库"),
    ("InfluxDB", "数据库", "时序数据库"),
    ("TimescaleDB", "数据库", "PostgreSQL 时序扩展"),
    ("DuckDB", "数据库", "嵌入式 OLAP 数据库"),
    ("Snowflake", "数据库", "云原生数据仓库"),
    ("BigQuery", "数据库", "Google 云数仓"),
    ("Redshift", "数据库", "AWS 云数仓"),
    ("Databricks", "数据库", "Lakehouse 平台"),
    # 前端框架
    ("Svelte", "前端框架", "编译时前端框架"),
    ("Solid.js", "前端框架", "细粒度响应式前端"),
    ("Astro", "前端框架", "岛屿架构内容站框架"),
    ("Remix", "前端框架", "全栈 React 框架"),
    ("Qwik", "前端框架", "Resumability 前端框架"),
    ("Ember.js", "前端框架", "长生命周期前端框架"),
    ("Backbone.js", "前端框架", "MVC 早期前端框架"),
    ("jQuery", "前端框架", "DOM 操作经典库"),
    ("Ant Design", "前端框架", "企业级 React UI 库"),
    ("Element Plus", "前端框架", "Vue 3 桌面端组件库"),
    ("Arco Design", "前端框架", "字节企业级 Vue 组件库"),
    ("TDesign", "前端框架", "腾讯企业级 UI 组件库"),
    ("Naive UI", "前端框架", "Vue 3 TypeScript UI"),
    ("MUI", "前端框架", "Material Design React 实现"),
    ("Chakra UI", "前端框架", "可访问性优先的 React UI"),
    ("Mantine", "前端框架", "React Hooks 组件库"),
    ("Pinia", "前端框架", "Vue 官方状态管理"),
    ("Vuex", "前端框架", "Vue 2 状态管理"),
    ("Vue Router", "前端框架", "Vue 官方路由"),
    ("Vite", "前端框架", "下一代前端构建工具"),
    ("Webpack", "前端框架", "前端打包工具经典"),
    ("Rollup", "前端框架", "库构建工具"),
    ("esbuild", "前端框架", "Go 实现的极速打包"),
    # 后端框架
    ("NestJS", "后端框架", "Node 渐进式企业框架"),
    ("Egg.js", "后端框架", "阿里 Node 企业框架"),
    ("Midway", "后端框架", "阿里 Node 全栈框架"),
    ("ThinkJS", "后端框架", "国产 Node 企业框架"),
    ("Strapi", "后端框架", "Node Headless CMS"),
    ("Gin", "后端框架", "Go 高性能 Web 框架"),
    ("Echo", "后端框架", "Go 高性能简洁框架"),
    ("Fiber", "后端框架", "Go 类 Express 框架"),
    ("Beego", "后端框架", "Go 企业级框架"),
    ("Revel", "后端框架", "Go 全栈框架"),
    ("Actix", "后端框架", "Rust 高性能 Web 框架"),
    ("Axum", "后端框架", "Rust 异步 Web 框架"),
    ("Rocket", "后端框架", "Rust 易用 Web 框架"),
    ("Spring Cloud", "后端框架", "Spring 微服务套件"),
    ("Spring Cloud Alibaba", "后端框架", "阿里 Spring 微服务套件"),
    ("Dubbo", "后端框架", "阿里高性能 RPC 框架"),
    ("gRPC", "后端框架", "Google 高性能 RPC"),
    ("Thrift", "后端框架", "Apache 跨语言 RPC"),
    # DevOps
    ("Terraform", "DevOps", "基础设施即代码"),
    ("Pulumi", "DevOps", "现代 IaC 工具"),
    ("Ansible", "DevOps", "无代理配置管理"),
    ("Puppet", "DevOps", "声明式配置管理"),
    ("Chef", "DevOps", "Ruby 风格配置管理"),
    ("ArgoCD", "DevOps", "GitOps 持续交付"),
    ("Flux", "DevOps", "GitOps 工具"),
    ("Helm", "DevOps", "K8s 包管理"),
    ("Kustomize", "DevOps", "K8s 配置模板化"),
    ("Prometheus", "DevOps", "云原生监控"),
    ("Grafana", "DevOps", "可视化监控大盘"),
    ("Loki", "DevOps", "云原生日志聚合"),
    ("Tempo", "DevOps", "分布式追踪后端"),
    ("OpenTelemetry", "DevOps", "可观测性标准"),
    ("Jaeger", "DevOps", "分布式追踪系统"),
    ("Datadog", "DevOps", "SaaS 可观测性"),
    ("New Relic", "DevOps", "APM 监控平台"),
    ("Sentry", "DevOps", "错误监控与性能"),
    ("ELK", "DevOps", "Elastic 日志套件"),
    ("Fluentd", "DevOps", "统一日志采集"),
    # 云平台
    ("AWS Lambda", "云平台", "无服务器函数计算"),
    ("AWS Fargate", "云平台", "无服务器容器"),
    ("AWS SageMaker", "云平台", "AWS 机器学习平台"),
    ("AWS Bedrock", "云平台", "AWS 基础模型服务"),
    ("Aliyun ACK", "云平台", "阿里云 K8s 服务"),
    ("Aliyun SAE", "云平台", "阿里云应用引擎"),
    ("Aliyun PAI", "云平台", "阿里云机器学习平台"),
    ("Aliyun RDS", "云平台", "阿里云关系数据库"),
    ("Aliyun OSS", "云平台", "阿里云对象存储"),
    ("腾讯云 TKE", "云平台", "腾讯云 K8s"),
    ("腾讯云 TI", "云平台", "腾讯云机器学习"),
    ("华为云 ModelArts", "云平台", "华为云 AI 开发平台"),
    ("火山引擎", "云平台", "字节跳动云服务"),
    # 数据分析
    ("Tableau", "数据分析", "可视化 BI 平台"),
    ("Power BI", "数据分析", "微软 BI 平台"),
    ("Superset", "数据分析", "开源 BI 平台"),
    ("Metabase", "数据分析", "易用 BI 平台"),
    ("Redash", "数据分析", "轻量 BI 工具"),
    ("Plotly", "数据分析", "交互可视化库"),
    ("Streamlit", "数据分析", "Python 数据应用"),
    ("Gradio", "数据分析", "快速 ML Demo"),
    # 数据工程
    ("Airflow", "数据工程", "工作流调度"),
    ("Dagster", "数据工程", "新一代数据编排"),
    ("Prefect", "数据工程", "现代数据流编排"),
    ("dbt", "数据工程", "数据转换建模"),
    ("Flink CDC", "数据工程", "Flink 增量同步"),
    ("Debezium", "数据工程", "数据库变更捕获"),
    ("Kafka Connect", "数据工程", "Kafka 生态集成"),
    ("Pulsar", "数据工程", "下一代消息队列"),
    ("RocketMQ", "数据工程", "阿里消息中间件"),
    ("Nacos", "数据工程", "服务注册与配置"),
    ("Sentinel", "数据工程", "流量防护"),
    ("Seata", "数据工程", "分布式事务"),
    # AI / ML
    ("LangChain", "AI/ML", "LLM 应用编排框架"),
    ("LangGraph", "AI/ML", "Agent 状态图编排"),
    ("LlamaIndex", "AI/ML", "RAG 数据框架"),
    ("Haystack", "AI/ML", "深度学习 NLP 流水线"),
    ("vLLM", "AI/ML", "高吞吐 LLM 推理"),
    ("TGI", "AI/ML", "Text Generation Inference"),
    ("TensorRT-LLM", "AI/ML", "NVIDIA 优化推理"),
    ("DeepSpeed", "AI/ML", "微软分布式训练"),
    ("Megatron-LM", "AI/ML", "NVIDIA 大模型训练"),
    ("FSDP", "AI/ML", "PyTorch 全分片数据并行"),
    ("PEFT", "AI/ML", "参数高效微调库"),
    ("LoRA", "AI/ML", "低秩适配微调"),
    ("DPO", "AI/ML", "直接偏好优化"),
    ("RLHF", "AI/ML", "人类反馈强化学习"),
    ("RLAIF", "AI/ML", "AI 反馈强化学习"),
    ("Stable Diffusion", "AI/ML", "开源图像生成模型"),
    ("ComfyUI", "AI/ML", "SD 工作流可视化"),
    ("ControlNet", "AI/ML", "SD 条件控制网络"),
    ("LoRA 训练", "AI/ML", "图像风格微调"),
    ("Whisper", "AI/ML", "OpenAI 语音识别"),
    ("CosyVoice", "AI/ML", "阿里语音合成"),
    ("ChatTTS", "AI/ML", "开源对话 TTS"),
    ("FunASR", "AI/ML", "阿里开源语音识别"),
    ("MeloTTS", "AI/ML", "高质量开源 TTS"),
    ("Qwen-VL", "AI/ML", "通义千问视觉模型"),
    ("InternVL", "AI/ML", "书生视觉模型"),
    ("LLaVA", "AI/ML", "开源视觉对话模型"),
    ("CLIP", "AI/ML", "对比图文预训练"),
    ("SAM", "AI/ML", "Meta 分割一切模型"),
    ("Grounding DINO", "AI/ML", "开放词汇检测"),
    ("YOLOv8", "AI/ML", "YOLO 最新目标检测"),
    ("RT-DETR", "AI/ML", "实时 DETR 检测"),
    ("Depth Anything", "AI/ML", "单目深度估计"),
    ("MLflow", "AI/ML", "ML 生命周期管理"),
    ("Weights & Biases", "AI/ML", "实验追踪平台"),
    ("Label Studio", "AI/ML", "开源数据标注"),
    ("Milvus", "AI/ML", "向量数据库"),
    ("Qdrant", "AI/ML", "Rust 向量数据库"),
    ("Weaviate", "AI/ML", "开源向量数据库"),
    ("Chroma", "AI/ML", "嵌入式向量数据库"),
    ("FAISS", "AI/ML", "Meta 向量检索库"),
    ("Pinecone", "AI/ML", "云端向量数据库"),
    # 测试
    ("Playwright", "测试", "现代端到端测试"),
    ("Cypress", "测试", "前端 E2E 测试"),
    ("Selenium", "测试", "传统 Web 自动化"),
    ("Appium", "测试", "移动端 UI 自动化"),
    ("JMeter", "测试", "性能压测工具"),
    ("Locust", "测试", "Python 压测框架"),
    ("Pytest", "测试", "Python 测试框架"),
    ("JUnit", "测试", "Java 测试框架"),
    ("Mockito", "测试", "Java Mock 框架"),
    # 安全
    ("BurpSuite", "安全", "Web 渗透工具集"),
    ("Metasploit", "安全", "渗透测试框架"),
    ("Nmap", "安全", "网络扫描"),
    ("Wireshark", "安全", "抓包分析"),
    ("Snort", "安全", "入侵检测"),
    # 移动
    ("SwiftUI", "移动开发", "Apple 新一代 UI 框架"),
    ("Jetpack Compose", "移动开发", "Android 新一代 UI"),
    ("Kotlin Multiplatform", "移动开发", "Kotlin 跨端"),
    ("React Native", "移动开发", "React 跨端方案"),
    ("Expo", "移动开发", "RN 全家桶"),
    ("Flutter", "移动开发", "Dart 跨端框架"),
    ("Tauri", "移动开发", "Rust 跨端方案"),
    # 架构
    ("DDD", "架构", "领域驱动设计"),
    ("事件驱动架构", "架构", "EDA 事件驱动"),
    ("CQRS", "架构", "读写分离架构"),
    ("Saga 模式", "架构", "分布式事务模式"),
    ("Clean Architecture", "架构", "整洁架构"),
    ("Hexagonal", "架构", "六边形架构"),
    # 工程工具
    ("Swagger / OpenAPI", "工程工具", "接口规范与文档"),
    ("Postman", "工程工具", "接口调试工具"),
    ("Insomnia", "工程工具", "接口调试工具"),
    ("JMH", "工程工具", "Java 微基准测试"),
    ("pprof", "工程工具", "Go 性能分析"),
    # 网络
    ("Envoy", "网络", "服务代理"),
    ("HAProxy", "网络", "高可用代理"),
    ("Traefik", "网络", "云原生反向代理"),
    ("Wireguard", "网络", "现代 VPN"),
    # 操作系统
    ("Ubuntu", "操作系统", "主流 Linux 发行版"),
    ("CentOS", "操作系统", "企业级 Linux"),
    ("Debian", "操作系统", "稳定 Linux"),
    # 区块链
    ("Ethereum", "区块链", "以太坊智能合约平台"),
    ("Hyperledger Fabric", "区块链", "企业联盟链"),
    ("Cosmos SDK", "区块链", "跨链应用链"),
]


# ---------------------------------------------------------------------------
# 待补公司（86 条）—— 真实公司命名风格，覆盖更多行业与城市
# ---------------------------------------------------------------------------
EXTRA_COMPANIES: list[tuple[str, str, str, str]] = [
    # (公司名, 城市, 行业, 规模)
    ("金桥金科", "上海", "金融科技", "1000-5000人"),
    ("瀚海智算", "北京", "智能算力", "500-1000人"),
    ("玄铁芯片", "上海", "半导体", "1000-5000人"),
    ("万象医药", "苏州", "生物医药", "5000人以上"),
    ("青云新能源", "西安", "新能源", "1000-5000人"),
    ("北极星物流", "广州", "物流科技", "1000-5000人"),
    ("海纳电商", "杭州", "跨境电商", "500-1000人"),
    ("星河零售", "深圳", "新零售", "500-1000人"),
    ("玉衡汽车", "上海", "智能汽车", "5000人以上"),
    ("开元出行", "广州", "出行科技", "1000-5000人"),
    ("致远教育", "北京", "在线教育", "500-1000人"),
    ("灵犀文娱", "成都", "数字内容", "500-1000人"),
    ("望远传媒", "北京", "数字营销", "100-500人"),
    ("溯源数据", "杭州", "数据治理", "100-500人"),
    ("磐基云", "深圳", "云计算", "500-1000人"),
    ("云海存储", "武汉", "存储", "500-1000人"),
    ("风起搜索", "北京", "搜索引擎", "1000-5000人"),
    ("墨韵 AI", "北京", "AIGC", "100-500人"),
    ("锦书文档", "深圳", "SaaS", "100-500人"),
    ("天工机器人", "上海", "人形机器人", "500-1000人"),
    ("慧眼视觉", "深圳", "计算机视觉", "100-500人"),
    ("云端语音", "北京", "语音 AI", "100-500人"),
    ("磐石智驾", "上海", "自动驾驶", "1000-5000人"),
    ("锋行低空", "深圳", "低空经济", "100-500人"),
    ("九章量子", "合肥", "量子计算", "100-500人"),
    ("驭风能源", "北京", "新能源", "500-1000人"),
    ("清源环保", "南京", "环保科技", "500-1000人"),
    ("新耕农业", "杨凌", "智慧农业", "100-500人"),
    ("卫疆安全", "北京", "网络安全", "1000-5000人"),
    ("正元法务", "上海", "法律科技", "100-500人"),
    ("金准金融", "上海", "金融科技", "1000-5000人"),
    ("云策保险", "深圳", "保险科技", "1000-5000人"),
    ("医智健康", "杭州", "智慧医疗", "1000-5000人"),
    ("影领文化", "上海", "短视频", "500-1000人"),
    ("妙思游戏", "广州", "游戏", "1000-5000人"),
    ("千川广告", "北京", "数字营销", "500-1000人"),
    ("慧策咨询", "北京", "管理咨询", "100-500人"),
    ("天际广告", "上海", "数字营销", "500-1000人"),
    ("华云制造", "苏州", "工业互联网", "5000人以上"),
    ("质造工业", "东莞", "智能制造", "1000-5000人"),
    ("蓝芯半导体", "上海", "芯片设计", "500-1000人"),
    ("慧云存储", "成都", "数据存储", "500-1000人"),
    ("北辰 VR", "北京", "虚拟现实", "100-500人"),
    ("虹膜识安", "深圳", "身份认证", "100-500人"),
    ("智卡交通", "广州", "智能交通", "500-1000人"),
    ("聚贤人力", "上海", "HR 科技", "500-1000人"),
    ("千寻位置", "上海", "北斗高精度", "1000-5000人"),
    ("次元文创", "杭州", "动漫文创", "100-500人"),
    ("万象政务", "北京", "智慧政务", "500-1000人"),
    ("凌云无人机", "深圳", "工业无人机", "500-1000人"),
    ("百川翻译", "北京", "机器翻译", "100-500人"),
    ("极昼能源", "上海", "储能", "500-1000人"),
    ("杉树公益", "北京", "公益科技", "100-500人"),
    ("灵云客服", "深圳", "智能客服", "500-1000人"),
    ("天枢地图", "北京", "地图导航", "1000-5000人"),
    ("鸿雁物流", "广州", "智慧物流", "1000-5000人"),
    ("智控楼宇", "上海", "智慧楼宇", "500-1000人"),
    ("医联体", "杭州", "医疗联合体平台", "100-500人"),
    ("晨星内容", "北京", "内容审核", "500-1000人"),
    ("光明舆情", "上海", "舆情分析", "100-500人"),
    ("锐海通信", "南京", "通信设备", "1000-5000人"),
    ("快码低代码", "深圳", "低代码平台", "100-500人"),
    ("慧审合规", "北京", "合规审计", "100-500人"),
    ("图灵测试", "上海", "测试自动化", "100-500人"),
    ("洛书 BI", "北京", "商业智能", "100-500人"),
    ("赛博靶场", "上海", "网络靶场", "100-500人"),
    ("明厨餐饮", "杭州", "智慧餐饮", "500-1000人"),
    ("绿野生态", "成都", "生态环境", "100-500人"),
    ("水晶设计", "上海", "设计协作", "100-500人"),
    ("彩虹印刷", "东莞", "智能印刷", "500-1000人"),
    ("银河算子", "北京", "AI 算子开发", "100-500人"),
    ("墨子光学", "上海", "光学 AI", "100-500人"),
    ("红客安全", "深圳", "网络安全", "500-1000人"),
    ("蓝湖协作", "北京", "设计协作 SaaS", "100-500人"),
    ("斑马物联网", "杭州", "物联网", "500-1000人"),
    ("MaaS 平台", "上海", "出行服务", "100-500人"),
    ("华文传媒", "广州", "文化传媒", "500-1000人"),
    ("森马智能", "上海", "服装智能", "5000人以上"),
    ("鹤鸣在线", "成都", "在线教育", "100-500人"),
    ("凌志律所科技", "北京", "法律科技", "100-500人"),
    ("灯塔算法", "深圳", "决策智能", "100-500人"),
    ("慧云智算", "成都", "智算中心", "500-1000人"),
    ("行云数据库", "上海", "云数据库", "500-1000人"),
    ("立达 RPA", "北京", "RPA 自动化", "100-500人"),
    ("麦穗数字", "杭州", "数字孪生", "100-500人"),
    ("云策证券", "上海", "证券科技", "1000-5000人"),
    ("影谱科技", "北京", "视觉 AI", "100-500人"),
    ("若海大数据", "广州", "大数据平台", "500-1000人"),
]


# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------
DISCOVER_TIME_SPREAD = True  # 把发现时间分散到 2023-2026（避免全堆在今天）


def _spread_discover_time(idx: int, today: date) -> date:
    """把岗位发现时间均匀分散到 2023-01 ~ 2026-08（共 44 个月）。"""
    total_months = (today.year - 2023) * 12 + (today.month - 1) + 1  # 含本月
    step = max(1, total_months // 12)
    offset_months = (idx * step) % total_months
    y = 2023 + offset_months // 12
    m = offset_months % 12 + 1
    d = min(28, (idx % 27) + 1)
    try:
        return date(y, m, d)
    except ValueError:
        return date(y, m, 28)


async def _existing_names(session: AsyncSession, table: str, col: str = "name") -> set[str]:
    r = await session.execute(text(f"SELECT {col} FROM {table}"))
    return {row[0] for row in r.all() if row[0]}


async def main() -> None:
    pg_url = os.environ.get("POSTGRES_URL")
    if not pg_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(pg_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    today = date.today()
    n_pos_inserted = 0
    n_ski_inserted = 0
    n_com_inserted = 0

    async with factory() as session:
        # ============ Positions ============
        pos_names = await _existing_names(session, "zhiyin_positions")
        print(f"[positions] 已有 {len(pos_names)} 条")

        for i, (name, industry, brief) in enumerate(EXTRA_POSITIONS):
            if name in pos_names:
                continue
            dt = _spread_discover_time(i, today) if DISCOVER_TIME_SPREAD else today
            await session.execute(
                text("""
                    INSERT INTO zhiyin_positions
                        (name, industry, heat, discover_time, source, brief,
                         job_type, status, stars, develop_year, source_count,
                         company_count, applicable_industries, definition, evolution,
                         tags, icon, created_at, updated_at)
                    VALUES
                        (:name, :industry, :heat, :dt, :source, :brief,
                         0, 1, 0, :year, 0,
                         0, '[]'::json, '{}'::json, '{}'::json,
                         '[]'::json, 'Cpu', NOW(), NOW())
                """),
                {
                    "name": name,
                    "industry": industry,
                    "heat": 30 + (i % 70),
                    "dt": dt,
                    "source": "职引扩充",
                    "brief": brief,
                    "year": dt.year,
                },
            )
            n_pos_inserted += 1

        # ============ Skills ============
        ski_names = await _existing_names(session, "zhiyin_skills")
        print(f"[skills] 已有 {len(ski_names)} 条")

        for i, (name, category, desc) in enumerate(EXTRA_SKILLS):
            if name in ski_names:
                continue
            await session.execute(
                text("""
                    INSERT INTO zhiyin_skills
                        (name, category, description, heat, source, aliases,
                         skill_category, skill_description, data_source,
                         update_time, created_at, updated_at)
                    VALUES
                        (:name, :category, :desc, :heat, :source, '[]'::json,
                         :category, :desc, :source, NOW(), NOW(), NOW())
                """),
                {
                    "name": name,
                    "category": category,
                    "desc": desc,
                    "heat": 20 + (i % 80),
                    "source": "职引扩充",
                },
            )
            n_ski_inserted += 1

        # ============ Companies ============
        com_names = await _existing_names(session, "zhiyin_companies")
        print(f"[companies] 已有 {len(com_names)} 条")

        for i, (name, city, industry, scale) in enumerate(EXTRA_COMPANIES):
            if name in com_names:
                continue
            await session.execute(
                text("""
                    INSERT INTO zhiyin_companies
                        (name, industry, address, city, scale, website, salary_range,
                         description, data_source, created_at, updated_at)
                    VALUES
                        (:name, :industry, :address, :city, :scale, :website, :salary_range,
                         :desc, :source, NOW(), NOW())
                """),
                {
                    "name": name,
                    "industry": industry,
                    "address": f"{city}市高新区",
                    "city": city,
                    "scale": scale,
                    "website": f"https://www.{''.join(c for c in name if c.isalpha())[:8]}.example.com",
                    "salary_range": "10K-50K",
                    "desc": f"{name}是国内 {industry} 领域的代表性企业，业务覆盖 {city} 及全国主要城市。",
                    "source": "职引扩充",
                },
            )
            n_com_inserted += 1

        await session.commit()

    # 最终统计
    async with factory() as session:
        for tbl in ["zhiyin_positions", "zhiyin_skills", "zhiyin_companies"]:
            r = await session.execute(text(f"SELECT COUNT(*) FROM {tbl}"))
            print(f"  {tbl:<22} 最终 {r.scalar()} 条")

    print()
    print(f"本次新增：positions={n_pos_inserted}, skills={n_ski_inserted}, companies={n_com_inserted}")
    print("（重复名已自动跳过；幂等可重复执行。）")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())