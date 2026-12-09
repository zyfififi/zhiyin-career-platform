// 职引（yuxi/Zhiyin）平台答疑助手 —— 纯前端知识库 + 关键词匹配
// 仅用于桌宠对话弹窗的答疑展示，不涉及任何接口、数据库改动。
// 知识库内容基于当前项目实际业务模块整理。

const KNOWLEDGE = [
  {
    keywords: ['你好', '嗨', 'hello', 'hi', '哈喽', '在吗', '在吗'],
    answer: '你好呀！我是 Clawd 答疑助手 🦀，可以解答职引平台相关的业务问题，也能做简单技术答疑。可以直接输入问题，或点下方的快捷问题试试～',
  },
  {
    keywords: ['你是谁', '你是什么', '介绍一下', '介绍一下你', '干嘛的'],
    answer: '我是 Clawd 桌宠答疑助手，住在页面右下角～ 我可以帮你解答职引平台的功能、数据、架构问题，以及常见的技术问题。',
  },
  {
    keywords: ['项目', '做什么', '介绍', '职引', '平台', '什么系统'],
    answer: '职引（Zhiyin / yuxi）是一个 AI 驱动的招聘与技能洞察平台：包含岗位库、技能库、公司库三大数据源，支持岗位全景、知识图谱、演化分析、AI 智能面试、学习推荐等功能。前端 Vue3 + 后端 FastAPI，业务数据在云端 MySQL，整体 Docker 多容器部署。',
  },
  {
    keywords: ['技术栈', '用了什么', '什么技术', '技术', '架构', '框架'],
    answer: '技术栈：前端 Vue3 + Pinia + Vue Router + Element Plus / ant-design-vue + Vite；后端 FastAPI + SQLAlchemy + Pydantic；数据层：云端 MySQL（业务数据）、PostgreSQL（鉴权与知识库）、Redis 缓存、Neo4j 图数据库、Milvus 向量库、MinIO 对象存储；整体通过 Docker Compose 多容器运行。',
  },
  {
    keywords: ['数据源', '数据源管理', '采集', '7个', '七大'],
    answer: '数据源管理包含「数据采集」与四大库：岗位库、技能库、公司库、用户管理。数据采集支持智联招聘、企业官网、学术论文、boss直聘、牛客网、实习僧、行业报告等 7 大来源，可新建采集任务、查看近期采集记录与数据架构总览。',
  },
  {
    keywords: ['岗位库', '岗位'],
    answer: '岗位库展示采集到的岗位数据：岗位名称、定义、所属行业、数据来源、更新时间，支持搜索、新增、编辑、删除。数据来自云端 MySQL（如 zhiyin_positions 表），其中还包含薪资趋势等 JSONB 字段供分析使用。',
  },
  {
    keywords: ['技能库', '技能'],
    answer: '技能库维护技能名称、描述、技能分类与数据来源，支持搜索与增删改，是岗位能力图谱和演化分析的基础数据。',
  },
  {
    keywords: ['公司库', '公司'],
    answer: '公司库收录企业信息：公司名称、行业领域、所在城市、薪资区间、公司规模、数据来源，支持搜索与增删改。',
  },
  {
    keywords: ['用户管理', '用户', '最后登录'],
    answer: '用户管理展示平台注册用户：用户名、账号角色、手机号、邮箱、所属公司、注册来源、注册时间、最后登录、账号状态，支持新增、编辑、删除。',
  },
  {
    keywords: ['首页', '看板', 'dashboard', '统计', 'kpi'],
    answer: '首页看板展示岗位/技能/公司统计、技能变化榜、数据源概览和学习资源数据。这些统计接口走职引云端 MySQL 会话，口径以已验收的发布批次为准（岗位 52 / 技能 334 / 企业 14 等），不会后续未分版本实验数据覆盖。',
  },
  {
    keywords: ['图谱', '知识图谱', '全景', '探查', '实体', '关系'],
    answer: '全景 / 知识图谱 / 探查分析模块支持 2D 图谱、3D 图谱、环图与分区布局：默认展示 30 个代表性实体且不显示关系；点击实体展示该实体的一跳关系，点击画布空白恢复全景。',
  },
  {
    keywords: ['演化', '趋势', '变化', '演进'],
    answer: '演化分析用于查看岗位 / 技能的演进趋势，支持按时间维度查看变化与榜单，帮助了解行业与技能需求的变化方向。',
  },
  {
    keywords: ['AI面试', '面试', '智能面试'],
    answer: 'AI 智能面试基于岗位能力模型生成面试问题并给出智能评测，是职引的特色功能之一，帮助候选人进行面试模拟与能力评估。',
  },
  {
    keywords: ['学习', '课程', '推荐', '资源'],
    answer: '学习推荐模块根据岗位 / 技能的能力差距，推荐相应的学习资源与课程，辅助技能提升与职业发展。',
  },
  {
    keywords: ['登录', '会话', '退出', '自动退出', 'token', 'jwt', '401', '登出'],
    answer: '登录使用 JWT（HS256，7 天有效期）鉴权。曾出现过「登录后隔一段时间自动退出」：根因是 api 用 uvicorn --workers 2 运行时，两个 worker 各自随机生成密钥，导致 token 跨 worker 校验失败返回 401。已在根目录 .env 固定 JWT_SECRET_KEY 与 YUXI_INSTANCE_ID 解决；前端遇 401 会提示并跳回登录页。',
  },
  {
    keywords: ['docker', '容器', '镜像', '部署', 'compose', '重启'],
    answer: '项目通过 docker-compose 管理多个容器：api、worker、web、postgres、redis、neo4j、milvus、etcd、minio 等。api 以 uvicorn --workers 2 运行。日常改动代码后复用现有容器与镜像即可（如 docker restart web-dev），一般无需重新 build 镜像。',
  },
  {
    keywords: ['数据库', 'mysql', 'postgres', '表', 'sql', '数据存在哪'],
    answer: '业务数据（岗位 / 技能 / 公司 / 用户）在云端 MySQL（阿里云 RDS，库 test），鉴权与知识库数据在 PostgreSQL。岗位表 zhiyin_positions 包含 salary_trend、salary_ranges、demand_trend、trend_forecast 等 JSONB 字段。',
  },
  {
    keywords: ['桌宠', 'clawd', '宠物', '螃蟹'],
    answer: '我是从开源项目 clawd-on-desk 集成的像素螃蟹桌宠 🦀，右下角常驻。单击我可以打开对话，双击会跳跃～ 我的动画（待机、思考、打字、建造、杂耍等）和位置都来自开源组件资源。',
  },
  {
    keywords: ['vue', 'vue3', '组件', '响应式', '前端'],
    answer: '前端基于 Vue3 组合式 API（<script setup>），用 ref / reactive 管理响应式状态，computed 派生数据；路由用 vue-router，状态管理用 Pinia。组件样式建议用 scoped 隔离，避免污染全局。',
  },
  {
    keywords: ['fastapi', '接口', 'api', '后端', '路由'],
    answer: '后端基于 FastAPI，路由定义在 server/routers 下，通过 Depends 注入数据库会话（如 get_db_mysql），统一返回 JSON。接口地址形如 /api/zhiyin/...。',
  },
  {
    keywords: ['报错', '错误', 'bug', '排查', '修'],
    answer: '可以描述具体报错（报错信息、出现页面、操作步骤），我会按类型帮你排查：接口 4xx/5xx、前端渲染、样式布局、登录会话或 Docker 环境问题。',
  },
  {
    keywords: ['谢谢', '感谢', 'ok', '好的', '明白'],
    answer: '不客气～ 随时找我聊，需要帮助再戳我～ 😊',
  },
]

const FALLBACK =
  '这个问题我暂时还不会呢～ 可以试试问我：项目介绍、数据源管理、登录自动退出、Docker 部署、技术栈、Vue / FastAPI 之类的，或者换个说法再问一次。'

export const QUICK_QUESTIONS = [
  '这个项目是做什么的？',
  '数据源管理有哪些内容？',
  '登录为什么会自动退出？',
  '项目用的什么技术栈？',
  '桌宠是从哪来的？',
]

function normalize(s) {
  return String(s || '').toLowerCase().trim()
}

// 纯前端规则匹配：按命中的关键词数取最高分，无命中返回兜底话术
export function askAssistant(question) {
  const q = normalize(question)
  if (!q) return FALLBACK
  let bestScore = 0
  let bestAnswer = null
  for (const item of KNOWLEDGE) {
    let score = 0
    for (const kw of item.keywords) {
      if (q.includes(normalize(kw))) score += 1
    }
    if (score > bestScore) {
      bestScore = score
      bestAnswer = item.answer
    }
  }
  return bestScore > 0 ? bestAnswer : FALLBACK
}
