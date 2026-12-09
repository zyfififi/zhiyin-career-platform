/**
 * 职引平台 - 全局模拟数据
 * 所有页面使用该文件提供的假数据，无需后端接口
 */

// ===== 首页数据 =====
export const dashboardStats = {
  positionCount: 12580,
  skillCount: 8620,
  companyCount: 5430,
  newPositionToday: 22640
}

export const topNewPositions = [
  { rank: 1, name: 'AI Agent工程师', industry: '人工智能', discoverTime: '2026-07-18', heat: 98 },
  { rank: 2, name: '智能体运营师', industry: '互联网', discoverTime: '2026-07-18', heat: 95 },
  { rank: 3, name: 'AIGC内容工程师', industry: '文化传媒', discoverTime: '2026-07-17', heat: 92 },
  { rank: 4, name: '数据产品经理', industry: '科技', discoverTime: '2026-07-17', heat: 88 },
  { rank: 5, name: '工业智能训练师', industry: '智能制造', discoverTime: '2026-07-16', heat: 85 },
  { rank: 6, name: '区块链解决方案架构师', industry: '金融', discoverTime: '2026-07-16', heat: 82 },
  { rank: 7, name: '智能硬件产品经理', industry: '硬件', discoverTime: '2026-07-15', heat: 79 },
  { rank: 8, name: '数据中心能效专家', industry: '基础设施', discoverTime: '2026-07-15', heat: 76 },
  { rank: 9, name: '隐私计算工程师', industry: '安全', discoverTime: '2026-07-14', heat: 73 },
  { rank: 10, name: '数字孪生架构师', industry: '科技', discoverTime: '2026-07-14', heat: 70 }
]

export const industryCloudData = [
  { name: '金融', value: 100, fontSize: 46 },
  { name: '电商', value: 78, fontSize: 30 },
  { name: '医疗', value: 68, fontSize: 27 },
  { name: '教育', value: 58, fontSize: 24 },
  { name: '制造', value: 52, fontSize: 22 },
  { name: '零售', value: 46, fontSize: 20 },
  { name: '新能源', value: 42, fontSize: 19 },
  { name: '人工智能', value: 38, fontSize: 17 },
  { name: '数据分析', value: 34, fontSize: 16 },
  { name: '产品经理', value: 30, fontSize: 15 }
]

export const positionDynamicData = {
  categories: ['2022Q1', '2022Q2', '2022Q3', '2022Q4', '2023Q1', '2023Q2', '2023Q3', '2023Q4', '2024Q1', '2024Q2', '2024Q3', '2024Q4', '2025Q1', '2025Q2'],
  series: [
    { name: '新增技能数量', data: [12, 18, 25, 30, 35, 42, 48, 52, 58, 65, 72, 78, 85, 92] },
    { name: '需求技能数量', data: [20, 28, 35, 40, 48, 55, 60, 68, 75, 82, 88, 95, 105, 112] }
  ],
  milestones: [
    { time: '2022Q3', event: 'ChatGPT发布引发AI浪潮' },
    { time: '2023Q1', event: 'GPT-4推动大模型需求' },
    { time: '2024Q2', event: 'Agent框架兴起' }
  ]
}

// 岗位切换 → 既有岗位能力动态数据映射（10 岗位，与 skillChangeTop 一一对应）
export const positionAreaDataMap = {
  'pos-1': {
    name: 'AI Agent工程师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [32, 48, 58, 72, 85, 96, 110, 128] },
      { name: '维持技能数量', data: [120, 125, 118, 130, 138, 142, 148, 155] },
      { name: '下降技能数量', data: [45, 42, 36, 32, 28, 22, 18, 15] }
    ],
    milestones: [
      { time: '2023上半年', event: 'ChatGPT引爆大模型需求' },
      { time: '2024上半年', event: 'Agent框架与Prompt兴起' },
      { time: '2025上半年', event: '多智能体协同需求爆发' },
      { time: '2026上半年', event: 'AI Agent规模化部署' }
    ]
  },
  'pos-2': {
    name: '智能体运营师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [18, 28, 40, 55, 68, 80, 92, 105] },
      { name: '维持技能数量', data: [95, 100, 105, 112, 118, 122, 128, 135] },
      { name: '下降技能数量', data: [50, 45, 38, 32, 26, 22, 18, 14] }
    ],
    milestones: [
      { time: '2023下半年', event: 'AI运营概念兴起' },
      { time: '2024上半年', event: '智能体产品快速增长' },
      { time: '2025上半年', event: 'AI产品运营需求激增' },
      { time: '2026上半年', event: '智能体运营专业化' }
    ]
  },
  'pos-3': {
    name: 'AIGC内容专家',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [25, 42, 58, 74, 88, 100, 112, 125] },
      { name: '维持技能数量', data: [80, 88, 95, 102, 110, 116, 122, 130] },
      { name: '下降技能数量', data: [40, 36, 30, 26, 22, 18, 14, 10] }
    ],
    milestones: [
      { time: '2023下半年', event: 'Stable Diffusion引爆AI绘图' },
      { time: '2024上半年', event: '视频生成技术突破' },
      { time: '2025上半年', event: '多模态成主流' },
      { time: '2026上半年', event: 'AI全流程内容生产成熟' }
    ]
  },
  'pos-4': {
    name: '数据产品经理',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [18, 26, 38, 48, 56, 68, 78, 90] },
      { name: '维持技能数量', data: [130, 135, 128, 132, 140, 145, 150, 152] },
      { name: '下降技能数量', data: [38, 35, 30, 28, 25, 22, 18, 14] }
    ],
    milestones: [
      { time: '2023下半年', event: '数据中台驱动技能升级' },
      { time: '2024上半年', event: '大模型赋能数据产品' },
      { time: '2025上半年', event: 'AI产品设计成必备' },
      { time: '2026上半年', event: '数据驱动决策普及' }
    ]
  },
  'pos-5': {
    name: '工业智能训练师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [20, 32, 42, 55, 65, 76, 85, 95] },
      { name: '维持技能数量', data: [95, 100, 105, 108, 112, 118, 120, 125] },
      { name: '下降技能数量', data: [60, 55, 48, 42, 36, 30, 25, 20] }
    ],
    milestones: [
      { time: '2023上半年', event: '工业4.0推动技能迭代' },
      { time: '2024上半年', event: 'AI质检规模化落地' },
      { time: '2025下半年', event: '数字孪生技术成熟' },
      { time: '2026上半年', event: '边缘AI驱动产线升级' }
    ]
  },
  'pos-6': {
    name: '数字孪生架构师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [14, 24, 36, 48, 60, 72, 82, 92] },
      { name: '维持技能数量', data: [70, 76, 82, 88, 95, 100, 105, 110] },
      { name: '下降技能数量', data: [45, 40, 34, 28, 24, 20, 16, 12] }
    ],
    milestones: [
      { time: '2023下半年', event: '数字孪生概念兴起' },
      { time: '2024下半年', event: '3D建模与仿真融合' },
      { time: '2025上半年', event: 'IoT实时同步技术成熟' },
      { time: '2026上半年', event: '数字孪生大规模应用' }
    ]
  },
  'pos-7': {
    name: '隐私计算工程师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [16, 26, 38, 50, 62, 72, 82, 90] },
      { name: '维持技能数量', data: [60, 66, 72, 78, 85, 90, 95, 100] },
      { name: '下降技能数量', data: [35, 30, 26, 22, 18, 14, 10, 8] }
    ],
    milestones: [
      { time: '2023下半年', event: '联邦学习技术兴起' },
      { time: '2024下半年', event: '多方安全计算落地' },
      { time: '2025上半年', event: '同态加密技术突破' },
      { time: '2026上半年', event: '隐私计算全面商用' }
    ]
  },
  'pos-8': {
    name: '区块链架构师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [12, 18, 26, 34, 42, 50, 58, 65] },
      { name: '维持技能数量', data: [80, 82, 85, 88, 90, 92, 94, 96] },
      { name: '下降技能数量', data: [55, 50, 44, 38, 32, 28, 24, 20] }
    ],
    milestones: [
      { time: '2023上半年', event: '区块链技术趋于成熟' },
      { time: '2024上半年', event: 'DeFi与智能合约需求稳定' },
      { time: '2025上半年', event: '零知识证明应用落地' },
      { time: '2026上半年', event: '区块链与AI融合加速' }
    ]
  },
  'pos-9': {
    name: '云原生架构师',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [22, 30, 40, 50, 58, 66, 74, 82] },
      { name: '维持技能数量', data: [110, 112, 115, 118, 120, 122, 125, 128] },
      { name: '下降技能数量', data: [48, 44, 38, 32, 28, 24, 20, 16] }
    ],
    milestones: [
      { time: '2023上半年', event: '容器化与K8s成为标配' },
      { time: '2024上半年', event: '云原生微服务普及' },
      { time: '2025上半年', event: '服务网格技术成熟' },
      { time: '2026上半年', event: '云原生AI基础设施兴起' }
    ]
  },
  'pos-10': {
    name: 'AI产品专家',
    categories: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    series: [
      { name: '新增技能数量', data: [30, 42, 55, 68, 80, 92, 105, 118] },
      { name: '维持技能数量', data: [70, 78, 85, 92, 100, 108, 115, 122] },
      { name: '下降技能数量', data: [35, 32, 28, 24, 20, 16, 12, 10] }
    ],
    milestones: [
      { time: '2023下半年', event: 'AI产品经理需求旺盛' },
      { time: '2024上半年', event: 'AI产品设计方法成熟' },
      { time: '2025上半年', event: '多模态AI产品涌现' },
      { time: '2026上半年', event: 'AI产品全行业渗透' }
    ]
  }
}

export const skillChangeTop = [
  { rank: 1, name: 'AI Agent工程师', change: '+85%', skills: '大模型应用、Agent开发' },
  { rank: 2, name: '智能体运营师', change: '+72%', skills: 'AI运营、数据驱动' },
  { rank: 3, name: 'AIGC内容专家', change: '+65%', skills: 'AIGC、多模态创作' },
  { rank: 4, name: '数据产品经理', change: '+58%', skills: 'AI产品设计、数据洞察' },
  { rank: 5, name: '工业智能训练师', change: '+52%', skills: '工业AI、模型训练' },
  { rank: 6, name: '数字孪生架构师', change: '+48%', skills: '数字孪生、3D建模、IoT' },
  { rank: 7, name: '隐私计算工程师', change: '+42%', skills: '隐私计算、密码学、安全' },
  { rank: 8, name: '区块链架构师', change: '+38%', skills: '区块链、分布式、密码学' },
  { rank: 9, name: '云原生架构师', change: '+35%', skills: '容器化、K8s、微服务' },
  { rank: 10, name: 'AI产品专家', change: '+32%', skills: 'AI产品设计、数据分析' }
]

export const positionTrendData = {
  years: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
  series: [
    { name: 'AI产品经理', data: [80, 150, 230, 340, 460, 560, 650, 720] },
    { name: 'AI Agent工程师', data: [30, 80, 180, 320, 480, 620, 740, 850] },
    { name: '大模型应用专家', data: [20, 60, 150, 290, 440, 580, 700, 800] },
    { name: '传统数据分析师', data: [620, 580, 520, 460, 400, 350, 300, 260] },
    { name: '基础运维工程师', data: [480, 440, 390, 340, 290, 240, 200, 170] },
    { name: '标准化测试工程师', data: [380, 350, 310, 270, 230, 190, 160, 140] }
  ]
}

export const dataSourceStats = {
  totalData: '1,280,456',
  datasetCount: 48,
  collectCount: '320,000',
  newAdd: '12,500',
  apiCount: 86,
  storageUsed: '4.2TB'
}

export const dataSourceCategoryList = [
  { name: '招聘网站', value: 45, count: '25,840', color: '#F56C2D' },
  { name: '企业官网', value: 25, count: '14,320', color: '#E6A23C' },
  { name: '行业报告', value: 15, count: '8,440', color: '#67C23A' },
  { name: '社区数据', value: 10, count: '5,760', color: '#4ECDC4' },
  { name: '政策数据', value: 5, count: '2,880', color: '#9B59B6' }
]

export const hotSkillsData = [
  { name: 'Python', value: 95 },
  { name: 'AI Agent', value: 88 },
  { name: '大模型应用', value: 82 },
  { name: '数据可视化', value: 75 },
  { name: '自动化测试', value: 68 },
  { name: 'Docker/K8s', value: 62 },
  { name: '深度学习', value: 58 },
  { name: 'SQL优化', value: 52 }
]

// 6 条趋势折线 → 右侧技能详情数据（每岗位 8 技能）
export const skillDetailMap = {
  'AI产品经理': {
    color: '#F56C2D',
    skills: [
      { name: '用户需求分析', value: 92 }, { name: '产品路线图', value: 88 },
      { name: '数据驱动决策', value: 85 }, { name: 'A/B测试设计', value: 80 },
      { name: 'AI产品设计', value: 78 }, { name: '跨团队协作', value: 75 },
      { name: '市场调研', value: 70 }, { name: '数据分析', value: 68 }
    ]
  },
  'AI Agent工程师': {
    color: '#409EFF',
    skills: [
      { name: '大模型应用', value: 95 }, { name: 'Prompt工程', value: 92 },
      { name: 'RAG技术', value: 88 }, { name: 'Agent框架', value: 85 },
      { name: 'Python开发', value: 82 }, { name: '多智能体协同', value: 78 },
      { name: '模型微调', value: 72 }, { name: '系统集成', value: 68 }
    ]
  },
  '大模型应用专家': {
    color: '#67C23A',
    skills: [
      { name: '大模型选型', value: 94 }, { name: '模型微调', value: 90 },
      { name: 'Prompt设计', value: 88 }, { name: 'RAG应用', value: 84 },
      { name: '模型评估', value: 80 }, { name: '数据清洗', value: 76 },
      { name: '部署运维', value: 72 }, { name: 'AI安全', value: 66 }
    ]
  },
  '传统数据分析师': {
    color: '#909399',
    skills: [
      { name: 'Excel分析', value: 90 }, { name: 'SQL查询', value: 85 },
      { name: '数据清洗', value: 82 }, { name: '报表制作', value: 78 },
      { name: '统计分析', value: 74 }, { name: 'Tableau', value: 68 },
      { name: 'Python基础', value: 62 }, { name: 'ETL开发', value: 56 }
    ]
  },
  '基础运维工程师': {
    color: '#E6A23C',
    skills: [
      { name: 'Linux管理', value: 92 }, { name: '网络配置', value: 88 },
      { name: 'Docker容器', value: 84 }, { name: '监控告警', value: 80 },
      { name: 'Shell脚本', value: 76 }, { name: 'K8s编排', value: 72 },
      { name: 'CI/CD', value: 68 }, { name: '故障排查', value: 64 }
    ]
  },
  '标准化测试工程师': {
    color: '#9B59B6',
    skills: [
      { name: '测试用例设计', value: 90 }, { name: '功能测试', value: 86 },
      { name: '自动化测试', value: 82 }, { name: '性能测试', value: 78 },
      { name: '测试流程管理', value: 74 }, { name: '接口测试', value: 70 },
      { name: 'Python脚本', value: 64 }, { name: 'CI集成', value: 58 }
    ]
  }
}

export const learningResourceData = [
  { name: '视频', value: 256 },
  { name: '课程', value: 188 },
  { name: '资料', value: 320 },
  { name: '案例', value: 145 },
  { name: '试题', value: 98 }
]

// ===== 新岗位发现数据 =====
export const newPositions = [
  { id: 1, name: 'AI Agent工程师', icon: 'Cpu', stars: 5, developYear: 2026, dataCount: 1258, coreSkills: ['Python', '大模型', 'Prompt Engineering'], description: '负责设计和开发智能AI Agent系统，实现自主决策与任务执行', tags: ['新兴岗位', 'AI驱动', '快速增长'], companyCount: 186, sourceCount: 1258 },
  { id: 2, name: '智能体运营师', icon: 'Operation', stars: 4.5, developYear: 2026, dataCount: 986, coreSkills: ['用户运营', '数据分析', 'AI落地应用'], description: '负责智能体产品的日常运营与优化，提升用户活跃度与转化率', tags: ['新兴岗位', 'AI驱动', '快速增长'], companyCount: 142, sourceCount: 986 },
  { id: 3, name: 'AIGC内容工程师', icon: 'EditPen', stars: 4.5, developYear: 2026, dataCount: 1102, coreSkills: ['AIGC', 'Prompt Engineering', '内容创作'], description: '利用AI生成技术进行内容创作与优化，提升内容生产效率', tags: ['新兴岗位', 'AI驱动', '快速增长'], companyCount: 168, sourceCount: 1102 },
  { id: 4, name: '数据产品经理', icon: 'DataBoard', stars: 4.5, developYear: 2026, dataCount: 1546, coreSkills: ['数据分析', '产品设计', 'SQL', '数据可视化'], description: '负责数据产品的规划与设计，驱动数据化决策', tags: ['新兴岗位', 'AI驱动', '快速增长'], companyCount: 215, sourceCount: 1546 },
  { id: 5, name: '工业智能训练师', icon: 'Monitor', stars: 4.5, developYear: 2026, dataCount: 875, coreSkills: ['机器学习', '深度学习', '工业物联', '模型训练'], description: '负责工业场景下AI模型的训练与优化', tags: ['新兴岗位', 'AI驱动', '快速增长'], companyCount: 98, sourceCount: 875 },
  { id: 6, name: '区块链解决方案架构师', icon: 'Link', stars: 4, developYear: 2026, dataCount: 654, coreSkills: ['区块链', '分布式系统', '密码学'], description: '设计企业级区块链解决方案架构', tags: ['新兴岗位', '快速增长'], companyCount: 76, sourceCount: 654 },
  { id: 7, name: '智能硬件产品经理', icon: 'Iphone', stars: 4, developYear: 2026, dataCount: 523, coreSkills: ['硬件设计', '嵌入式', '产品管理'], description: '负责智能硬件产品的全生命周期管理', tags: ['新兴岗位'], companyCount: 62, sourceCount: 523 },
  { id: 8, name: '数据中心能效专家', icon: 'TrendCharts', stars: 4, developYear: 2026, dataCount: 412, coreSkills: ['能效管理', '数据中心', '绿色计算'], description: '优化数据中心能源效率，降低运营成本', tags: ['新兴岗位'], companyCount: 45, sourceCount: 412 },
  { id: 9, name: '隐私计算工程师', icon: 'Lock', stars: 4, developYear: 2026, dataCount: 378, coreSkills: ['隐私计算', '密码学', '数据安全'], description: '负责隐私计算平台的设计与开发', tags: ['新兴岗位', 'AI驱动'], companyCount: 52, sourceCount: 378 },
  { id: 10, name: '数字孪生架构师', icon: 'Cloudy', stars: 4, developYear: 2026, dataCount: 345, coreSkills: ['数字孪生', '3D建模', 'IoT'], description: '构建数字孪生系统架构', tags: ['新兴岗位'], companyCount: 38, sourceCount: 345 },
  { id: 11, name: '量子计算应用工程师', icon: 'MagicStick', stars: 4, developYear: 2026, dataCount: 298, coreSkills: ['量子计算', '算法设计', '物理模拟'], description: '探索量子计算在行业中的应用', tags: ['新兴岗位'], companyCount: 28, sourceCount: 298 },
  { id: 12, name: '脑机接口研究员', icon: 'Microscope', stars: 4, developYear: 2026, dataCount: 256, coreSkills: ['神经科学', '信号处理', 'AI'], description: '研究脑机接口技术在人机交互中的应用', tags: ['新兴岗位'], companyCount: 22, sourceCount: 256 }
]

// ===== 演化分析数据 =====
export const evolutionPosition = {
  name: 'AI Agent工程师',
  brief: 'AI Agent工程师是负责设计、开发和维护基于大语言模型的智能代理系统的专业技术人员，是AI时代最具发展潜力的新兴岗位之一。',
  responsibilities: '1. 设计并开发基于大语言模型的AI Agent系统\n2. 构建Agent的感知、决策、执行能力模块\n3. 优化Prompt Engineering策略提升Agent表现\n4. 开发多智能体协作系统\n5. 负责Agent的安全性与可控性',
  coreSkills: ['大模型应用', 'Prompt Engineering', 'Python', 'RAG', 'Agent框架'],
  plusSkills: ['多智能体协作', '模型微调', '工具调用', '语义理解'],
  applicableIndustries: ['人工智能', '互联网', '金融科技', '智能制造'],
  evolutionYears: 2.8,
  historyData: 128456,
  abilityStages: 15,
  keySkills: 8,
  evolutionCompleteness: '92.4%',
  salaryIncrease: '+356%',
  sourcePositions: [
    { name: '软件开发', value: 35 },
    { name: '数据分析', value: 25 },
    { name: '产品经理', value: 20 },
    { name: '测试工程师', value: 15 }
  ],
  sankeyData: {
    nodes: [
      { name: '软件开发', category: 0 },
      { name: '数据分析', category: 0 },
      { name: '产品经理', category: 0 },
      { name: '测试工程师', category: 0 },
      { name: '编程基础', category: 1 },
      { name: '数据处理', category: 1 },
      { name: '产品思维', category: 1 },
      { name: '系统设计', category: 1 },
      { name: 'AI算法', category: 2 },
      { name: '工程实现', category: 2 },
      { name: '业务理解', category: 2 },
      { name: '模型优化', category: 2 },
      { name: '大模型应用', category: 3 },
      { name: 'Agent开发', category: 3 },
      { name: '多智能体系统', category: 3 },
      { name: 'AI Agent工程师', category: 4 }
    ],
    links: [
      { source: '软件开发', target: '编程基础', value: 40 },
      { source: '软件开发', target: '系统设计', value: 30 },
      { source: '数据分析', target: '数据处理', value: 35 },
      { source: '数据分析', target: '业务理解', value: 20 },
      { source: '产品经理', target: '产品思维', value: 30 },
      { source: '产品经理', target: '业务理解', value: 25 },
      { source: '测试工程师', target: '编程基础', value: 15 },
      { source: '测试工程师', target: '系统设计', value: 10 },
      { source: '编程基础', target: '工程实现', value: 40 },
      { source: '编程基础', target: 'AI算法', value: 25 },
      { source: '数据处理', target: 'AI算法', value: 40 },
      { source: '数据处理', target: '工程实现', value: 15 },
      { source: '产品思维', target: '业务理解', value: 35 },
      { source: '系统设计', target: '工程实现', value: 30 },
      { source: 'AI算法', target: '模型优化', value: 40 },
      { source: 'AI算法', target: '大模型应用', value: 30 },
      { source: '工程实现', target: 'Agent开发', value: 35 },
      { source: '工程实现', target: '大模型应用', value: 25 },
      { source: '业务理解', target: '多智能体系统', value: 30 },
      { source: '模型优化', target: '大模型应用', value: 35 },
      { source: '模型优化', target: 'Agent开发', value: 25 },
      { source: '大模型应用', target: 'AI Agent工程师', value: 50 },
      { source: 'Agent开发', target: 'AI Agent工程师', value: 45 },
      { source: '多智能体系统', target: 'AI Agent工程师', value: 30 }
    ],
    categories: [
      { name: '传统岗位' },
      { name: '底层技能' },
      { name: '中层能力' },
      { name: '高阶能力' },
      { name: '聚合能力' }
    ]
  }
}

// ===== 技能演化数据 =====
export const skillEvolutionData = {
  positionName: 'AI Agent工程师',
  timeline: ['2023', '2024', '2025', '2026'],
  skills: {
    '2023': [
      { name: 'Python', status: 'keep' },
      { name: 'NLP', status: 'keep' },
      { name: 'API集成', status: 'keep' },
      { name: '数据结构', status: 'keep' },
      { name: '数据库基础', status: 'keep' }
    ],
    '2024': [
      { name: 'Python', status: 'keep' },
      { name: 'NLP', status: 'keep' },
      { name: 'API集成', status: 'keep' },
      { name: 'LLM应用', status: 'new' },
      { name: 'Prompt Engineering', status: 'new' },
      { name: '数据结构', status: 'delete' },
      { name: '数据库基础', status: 'modify' }
    ],
    '2025': [
      { name: 'Python', status: 'keep' },
      { name: 'LLM应用', status: 'keep' },
      { name: 'Prompt Engineering', status: 'keep' },
      { name: 'RAG', status: 'new' },
      { name: 'Agent框架', status: 'new' },
      { name: 'NLP', status: 'modify' },
      { name: 'API集成', status: 'keep' },
      { name: '数据库基础', status: 'delete' }
    ],
    '2026': [
      { name: 'Python', status: 'keep' },
      { name: 'LLM应用', status: 'keep' },
      { name: 'Prompt Engineering', status: 'modify' },
      { name: 'RAG', status: 'keep' },
      { name: 'Agent框架', status: 'keep' },
      { name: '多智能体协同', status: 'new' },
      { name: '模型评测', status: 'new' },
      { name: 'NLP', status: 'keep' },
      { name: 'API集成', status: 'keep' }
    ]
  }
}

// 多套技能演化数据（关键词映射）
export function getSkillDataByKeyword(keyword) {
  const kw = keyword.toLowerCase()
  if (kw.includes('智能体') || kw.includes('agent') || kw.includes('ai agent')) return skillEvolutionData
  if (kw.includes('产品经理') || kw.includes('产品')) return {
    positionName: 'AI产品经理',
    timeline: ['2023', '2024', '2025', '2026'],
    skills: {
      '2023': [{name:'需求分析',status:'keep'},{name:'用户调研',status:'keep'},{name:'原型设计',status:'keep'},{name:'数据分析',status:'keep'},{name:'项目管理',status:'keep'}],
      '2024': [{name:'需求分析',status:'keep'},{name:'用户调研',status:'keep'},{name:'原型设计',status:'keep'},{name:'数据分析',status:'modify'},{name:'项目管理',status:'keep'},{name:'AI产品设计',status:'new'},{name:'A/B测试',status:'new'}],
      '2025': [{name:'需求分析',status:'keep'},{name:'用户调研',status:'modify'},{name:'原型设计',status:'keep'},{name:'数据分析',status:'keep'},{name:'AI产品设计',status:'keep'},{name:'A/B测试',status:'keep'},{name:'Prompt工程',status:'new'},{name:'用户增长',status:'new'}],
      '2026': [{name:'需求分析',status:'keep'},{name:'原型设计',status:'keep'},{name:'数据分析',status:'keep'},{name:'AI产品设计',status:'keep'},{name:'A/B测试',status:'keep'},{name:'Prompt工程',status:'keep'},{name:'用户增长',status:'modify'},{name:'多模态产品',status:'new'},{name:'AI评估',status:'new'}]
    }
  }
  if (kw.includes('数据') || kw.includes('分析')) return {
    positionName: '数据分析专家',
    timeline: ['2023', '2024', '2025', '2026'],
    skills: {
      '2023': [{name:'SQL',status:'keep'},{name:'Excel',status:'keep'},{name:'Python',status:'keep'},{name:'Tableau',status:'keep'},{name:'统计学',status:'keep'}],
      '2024': [{name:'SQL',status:'keep'},{name:'Excel',status:'keep'},{name:'Python',status:'keep'},{name:'Tableau',status:'keep'},{name:'统计学',status:'keep'},{name:'机器学习',status:'new'},{name:'A/B测试',status:'new'}],
      '2025': [{name:'SQL',status:'keep'},{name:'Python',status:'keep'},{name:'Tableau',status:'modify'},{name:'统计学',status:'keep'},{name:'机器学习',status:'keep'},{name:'A/B测试',status:'keep'},{name:'深度学习',status:'new'},{name:'数据治理',status:'new'}],
      '2026': [{name:'SQL',status:'keep'},{name:'Python',status:'keep'},{name:'机器学习',status:'keep'},{name:'深度学习',status:'keep'},{name:'A/B测试',status:'keep'},{name:'数据治理',status:'keep'},{name:'大模型应用',status:'new'},{name:'数据产品',status:'new'}]
    }
  }
  return null // 无匹配
}

// ===== 岗位定义数据 =====
export const positionDefinition = {
  name: 'AI Agent工程师',
  avatar: 'Cpu',
  brief: '负责设计、开发和维护基于大语言模型的智能代理系统',
  responsibilities: '1. 设计并开发基于大语言模型的AI Agent核心系统\n2. 构建Agent感知-决策-执行完整闭环\n3. 优化Prompt Engineering策略\n4. 开发多智能体协作框架\n5. 保障Agent的安全性、可控性和可解释性',
  updateTime: '2026-07-17',
  coreSkills: ['Python编程能力','数据结构与算法基础','机器学习基础知识','大语言模型原理与应用','Prompt Engineering能力','RAG检索增强生成能力','Agent框架使用（如LangChain / AutoGPT等）','API开发与系统集成能力','数据库与数据处理能力','问题分析与系统设计能力'],
  plusSkills: ['多模态理解与生成能力','强化学习基础','向量数据库使用经验','微服务与云原生部署经验','前端交互开发能力','行业知识（如金融、医疗、教育等）','低代码/无代码平台经验','数据可视化能力','MLOps与模型部署经验','开源项目贡献或技术博客输出'],
  industryScenarios: [
    { name: '医疗行业', image: 'medical', case: '智能问诊助手、病历分析、药物研发辅助', value: '提升问诊效率，减少人工负担，优化医疗资源配置' },
    { name: '教育行业', image: 'education', case: '个性化学习助手、智能答疑、课程辅导', value: '提升学习效果，个性化教学，减轻教师负担' },
    { name: '金融行业', image: 'finance', case: '智能投顾、风险评估、反欺诈检测', value: '提升风控能力，优化投资决策，降低风险成本' },
    { name: '电子商务', image: 'ecommerce', case: '智能客服、商品推荐，用户行为分析', value: '提升用户体验，优化用户价值，增加销售额' },
    { name: '科技行业', image: 'tech', case: '研发助手、代码生成、自动化测试', value: '提升研发效率，加速创新，降低研发成本' }
  ],
  salaryTrend: {
    periods: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    values: [24.8, 26.7, 29.1, 31.8, 34.6, 37.5, 40.6, 44.3]
  },
  salaryDistribution: [
    { name: '10k以下', value: 8.2, count: 2642 },
    { name: '10k~20k', value: 15.6, count: 5013 },
    { name: '20k~30k', value: 24.8, count: 7967 },
    { name: '30k~40k', value: 28.7, count: 9231 },
    { name: '40k~50k', value: 18.5, count: 5942 },
    { name: '50k以上', value: 4.2, count: 1361 }
  ],
  demandTrend: {
    years: ['2023上半年', '2023下半年', '2024上半年', '2024下半年', '2025上半年', '2025下半年', '2026上半年', '2026下半年'],
    data: [4200, 5600, 7000, 8800, 10500, 12000, 13500, 14800]
  },
  trendInterpretation: {
    increment: '2023-2026年岗位需求量从5,620增长至14,230，增长超2.5倍，预计未来将突破20,000大关。',
    marketSpace: '随着大模型技术成熟和AI应用在各行业的深度渗透，AI Agent工程师已成为企业智能化转型的核心人才缺口。',
    talentAdvice: '建议重点掌握大模型应用开发、Prompt Engineering、RAG与Agent框架等前沿技术，同时培养系统架构设计与问题分析能力。'
  },
  positioning: 'AI Agent工程师是专门从事基于大语言模型构建智能代理系统的专业技术人才，负责从需求分析到系统部署的全链路开发。',
  introduction: 'AI Agent工程师是人工智能领域的新兴核心岗位，融合自然语言处理、知识图谱、推理决策等多学科技术。该岗位需要掌握大模型应用开发、Prompt Engineering、RAG等前沿技术，同时具备系统架构设计能力。随着AI技术在各行业的深度渗透，AI Agent工程师已成为企业智能化转型的关键人才。',
  responsibilitiesList: ['设计并开发基于大语言模型的AI Agent核心系统', '构建Agent感知-决策-执行完整闭环', '优化Prompt Engineering策略与模型表现', '开发多智能体协作框架', '保障Agent安全性、可控性与可解释性'],
  codes: ['NEW-2026-0001', 'NEW-2028-0001'],
  positionType: '技术研发类',
  domain: '人工智能',
  updateFreq: '每月更新'
}

export const hotPositions = [
  { name: 'AI Agent工程师', heat: '9.3k', id: 1 },
  { name: 'AIGC产品经理', heat: '8.7k', id: 2 },
  { name: '智能机器人训练师', heat: '7.6k', id: 3 },
  { name: '数据标注专家', heat: '6.8k', id: 4 },
  { name: '低代码开发工程师', heat: '6.2k', id: 5 },
  { name: '智能体运营师', heat: '8.5k', id: 6 },
  { name: 'AIGC内容工程师', heat: '8.2k', id: 7 },
  { name: '数据产品经理', heat: '9.1k', id: 8 },
  { name: '工业智能训练师', heat: '7.6k', id: 9 },
  { name: '区块链解决方案架构师', heat: '6.8k', id: 10 },
  { name: '智能硬件产品经理', heat: '6.2k', id: 11 },
  { name: '数据中心能效专家', heat: '5.8k', id: 12 },
  { name: '隐私计算工程师', heat: '6.5k', id: 13 },
  { name: '数字孪生架构师', heat: '6.0k', id: 14 },
  { name: '量子计算应用工程师', heat: '5.2k', id: 15 },
  { name: '脑机接口研究员', heat: '4.8k', id: 16 }
]

// 16套岗位完整数据（热门岗位切换+搜索用）
export const positionDataMap = {
  1: { ...positionDefinition, name: 'AI Agent工程师', lastUpdate: '2026-07-17',
    coreSkills: positionDefinition.coreSkills, plusSkills: positionDefinition.plusSkills,
    salaryTrend: positionDefinition.salaryTrend,
    salaryDistribution: positionDefinition.salaryDistribution,
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [4200, 5600, 7000, 8800, 10500, 12000, 13500, 14800] },
    trendInterpretation: { increment: '2023-2026年岗位需求量从5,620增长至14,230，增长超2.5倍，预计未来将突破20,000大关。', marketSpace: '随着大模型技术成熟和AI应用在各行业的深度渗透，AI Agent工程师已成为企业智能化转型的核心人才缺口。', talentAdvice: '建议重点掌握大模型应用开发、Prompt Engineering、RAG与Agent框架等前沿技术，同时培养系统架构设计与问题分析能力。' }
  },
  2: { ...positionDefinition, name: 'AIGC产品经理', lastUpdate: '2026-07-16',
    codes: ['NEW-2026-0002', 'NEW-2028-0002'], positionType: '产品管理类', domain: 'AIGC/内容生成', updateFreq: '每周更新',
    positioning: 'AIGC产品经理是负责AI内容生成产品的规划、设计与运营的专业人才，打通技术与内容创作边界。',
    introduction: 'AIGC产品经理是AI与内容产业融合催生的新兴岗位，需要深刻理解大模型能力边界与内容创作流程。该岗位负责从用户需求分析到产品落地的全流程管理。',
    responsibilitiesList: ['规划AIGC产品路线图与功能迭代', '分析用户需求与内容创作场景', '设计AI生成内容的质量标准', '协调研发与运营团队推进产品', '跟踪行业趋势与竞品动态'],
    coreSkills: ['产品设计与规划能力','用户需求分析与调研','AIGC工具与技术理解','数据分析与A/B测试','项目管理与跨部门协作','内容生态理解','Prompt Engineering基础','产品运营策略','用户体验设计','商业分析能力'],
    plusSkills: ['多模态内容理解','AI模型能力评估','社区运营经验','国际化产品经验','增长黑客思维','技术文档撰写','知识产权基础知识','低代码/无代码平台理解','数据可视化能力','创新方法论'],
    industryScenarios: [
      { name: '文化传媒', image: 'medical', case: 'AI辅助内容创作平台、智能编辑工具', value: '提升内容生产效率200%，降低创作门槛' },
      { name: '广告营销', image: 'education', case: 'AI广告创意生成、个性化营销文案', value: '广告转化率提升35%，创意产出周期缩短60%' },
      { name: '教育培训', image: 'finance', case: 'AI课程内容生成、智能教学辅助', value: '教学资源开发效率提升3倍，个性化学习路径' },
      { name: '电商零售', image: 'ecommerce', case: 'AI商品描述生成、营销素材自动化', value: '商品上架效率提升5倍，内容转化率提升25%' },
      { name: '游戏娱乐', image: 'tech', case: 'AI角色对话、剧情生成、关卡设计辅助', value: '游戏内容开发成本降低40%，玩家留存提升' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [22.5, 24.8, 27.2, 30.1, 33.5, 36.8, 39.2, 42.5] },
    salaryDistribution: [
      { name: '10k以下', value: 6.5, count: 1820 },{ name: '10k~20k', value: 18.2, count: 5120 },
      { name: '20k~30k', value: 26.5, count: 7450 },{ name: '30k~40k', value: 28.2, count: 7920 },
      { name: '40k~50k', value: 15.8, count: 4450 },{ name: '50k以上', value: 4.8, count: 1350 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [2800, 3800, 5200, 6200, 7800, 9200, 11000, 12800] },
    trendInterpretation: { increment: '2023-2026年AIGC产品经理需求量从3,800增长至12,800，增长超3倍。', marketSpace: 'AIGC产业爆发式增长带动产品经理需求激增，市场缺口预计超过30万人。', talentAdvice: '建议深入理解AI技术能力边界，培养数据驱动产品思维，积累AIGC行业实战经验。' }
  },
  3: { ...positionDefinition, name: '智能机器人训练师', lastUpdate: '2026-07-15',
    codes: ['NEW-2026-0003', 'NEW-2028-0003'], positionType: '技术研发类', domain: '智能机器人/自动化', updateFreq: '每月更新',
    positioning: '智能机器人训练师是专注于机器人AI模型训练、行为优化与场景适配的专业技术人才。',
    introduction: '智能机器人训练师是机器人智能化升级中的关键角色，融合机器学习、强化学习与机器人控制系统等技术。该岗位负责机器人从仿真训练到真机部署的全流程。',
    responsibilitiesList: ['设计机器人AI训练方案与数据采集策略', '训练和优化机器人感知与决策模型', '搭建仿真训练环境进行模型迭代', '部署模型到真机并进行实景测试', '持续监控与优化机器人运行表现'],
    coreSkills: ['机器学习与深度学习','强化学习算法','机器人操作系统(ROS)','传感器数据处理','计算机视觉基础','自然语言理解','仿真环境搭建','Python/C++编程','数据标注与管理','模型评估与优化'],
    plusSkills: ['多模态感知融合','运动规划与控制','边缘计算部署','SLAM技术','数字孪生技术','硬件选型与调试','人机交互设计','故障诊断与分析','项目管理','技术文档撰写'],
    industryScenarios: [
      { name: '智能制造', image: 'medical', case: '工业机器人智能分拣、质检、装配', value: '生产效率提升40%，不良率降低60%' },
      { name: '物流仓储', image: 'education', case: 'AGV自主导航、智能分拣与搬运', value: '仓储运营成本降低35%，分拣效率提升3倍' },
      { name: '医疗康养', image: 'finance', case: '手术辅助机器人、康复训练机器人', value: '手术精度提升，康复效率提高50%' },
      { name: '商业服务', image: 'ecommerce', case: '智能接待、清洁、配送服务机器人', value: '服务标准化水平提升，人工成本降低45%' },
      { name: '安防巡检', image: 'tech', case: '自主巡检机器人、异常检测与预警', value: '巡检覆盖率提升100%，响应速度提升5倍' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [26.0, 28.5, 31.2, 34.0, 37.5, 40.8, 43.5, 46.2] },
    salaryDistribution: [
      { name: '10k以下', value: 4.8, count: 1250 },{ name: '10k~20k', value: 14.2, count: 3680 },
      { name: '20k~30k', value: 22.5, count: 5840 },{ name: '30k~40k', value: 30.8, count: 7980 },
      { name: '40k~50k', value: 20.2, count: 5240 },{ name: '50k以上', value: 7.5, count: 1950 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [2000, 2800, 3800, 4800, 6200, 7200, 8800, 10500] },
    trendInterpretation: { increment: '2023-2026年智能机器人训练师需求增长超3.7倍。', marketSpace: '智能制造2025战略推进，机器人训练师成为工业4.0核心人才。', talentAdvice: '建议重点掌握强化学习、ROS与仿真训练技术，积累工业场景落地经验。' }
  },
  4: { ...positionDefinition, name: '数据标注专家', lastUpdate: '2026-07-14',
    codes: ['NEW-2026-0004', 'NEW-2028-0004'], positionType: '数据管理类', domain: '人工智能/数据服务', updateFreq: '每周更新',
    positioning: '数据标注专家是负责AI训练数据的设计、标注、质量管控与流程优化的专业人才。',
    introduction: '数据标注专家是AI产业链中的基础支撑角色，确保模型训练数据的质量与规模。该岗位需要理解AI模型原理，掌握标注工具与质量管理方法，协调标注团队高效交付。',
    responsibilitiesList: ['设计标注规范与质检标准', '管理标注团队与产能规划', '执行标注质量审核与反馈', '优化标注工具与工作流', '参与数据预处理与清洗'],
    coreSkills: ['数据标注方法论','质量管理体系','标注工具使用','数据分析能力','项目管理能力','AI基础原理','标注团队管理','Excel/数据处理','质量控制流程','跨部门沟通'],
    plusSkills: ['Python脚本编写','数据标注平台搭建','自动化质检工具','图像/文本/语音标注','标注成本管控','众包平台管理','数据安全合规','标注SOP制定','标注培训体系','AI模型评估'],
    industryScenarios: [
      { name: '自动驾驶', image: 'medical', case: '3D点云标注、车道线标注、目标检测', value: '标注准确率99.5%，交付效率提升2倍' },
      { name: '医疗AI', image: 'education', case: '医学影像标注、病理标注、基因数据', value: '标注数据支撑诊断模型准确率达95%' },
      { name: '智慧安防', image: 'finance', case: '人脸标注、行为识别标注、异常事件', value: '百万级标注数据支撑安防模型迭代' },
      { name: '电商平台', image: 'ecommerce', case: '商品图片标注、属性标签、评论分类', value: '日均处理百万级商品数据标注需求' },
      { name: '金融风控', image: 'tech', case: '单据OCR标注、风险行为标注、审核数据', value: '标注数据支撑风控模型准确率提升40%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [16.5, 18.2, 20.0, 22.5, 25.0, 27.8, 30.2, 32.5] },
    salaryDistribution: [
      { name: '10k以下', value: 12.5, count: 3850 },{ name: '10k~20k', value: 32.0, count: 9850 },
      { name: '20k~30k', value: 28.5, count: 8760 },{ name: '30k~40k', value: 18.2, count: 5600 },
      { name: '40k~50k', value: 6.5, count: 2000 },{ name: '50k以上', value: 2.3, count: 710 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [3500, 4500, 5500, 6200, 7500, 8500, 9800, 11200] },
    trendInterpretation: { increment: '2023-2026年数据标注专家需求稳步增长超2.4倍。', marketSpace: 'AI训练数据需求持续增长，专业数据标注成为AI产业链关键环节。', talentAdvice: '建议掌握多模态标注技能，积累团队管理经验，关注标注自动化工具发展。' }
  },
  5: { ...positionDefinition, name: '低代码开发工程师', lastUpdate: '2026-07-13',
    codes: ['NEW-2026-0005', 'NEW-2028-0005'], positionType: '技术研发类', domain: '低代码/零代码平台', updateFreq: '每月更新',
    positioning: '低代码开发工程师是负责基于低代码平台构建企业应用的快速开发人才，连接业务需求与技术实现。',
    introduction: '低代码开发工程师是企业数字化转型中的新兴角色，通过低代码平台加速应用交付。该岗位需要理解业务流程，掌握低代码开发工具，同时具备传统开发思维以便处理复杂逻辑。',
    responsibilitiesList: ['基于低代码平台构建企业级应用', '设计数据模型与业务逻辑', '开发自定义组件与集成接口', '编写技术文档与使用指南', '培训业务部门使用低代码工具'],
    coreSkills: ['低代码平台使用（如OutSystems/Mendix等）','数据库设计与SQL','业务需求分析','API集成开发','工作流设计','UI/UX设计基础','数据建模能力','版本管理基础','测试与部署','技术文档编写'],
    plusSkills: ['传统编程语言（Java/JS/Python）','云服务部署','微服务架构理解','DevOps基础','企业级应用架构','移动端开发','数据分析与报表','项目管理','客户沟通技巧','技术培训能力'],
    industryScenarios: [
      { name: '企业服务', image: 'medical', case: 'CRM/ERP/OA等企业系统快速搭建', value: '应用交付周期缩短70%，开发成本降低50%' },
      { name: '金融科技', image: 'education', case: '风控系统、审批流、客户管理平台', value: '金融应用快速迭代，合规需求快速响应' },
      { name: '电商零售', image: 'finance', case: '订单管理系统、库存管理、运营后台', value: '电商后台搭建效率提升5倍' },
      { name: '医疗健康', image: 'ecommerce', case: '患者管理系统、预约系统、病历管理', value: '医疗信息系统建设成本降低60%' },
      { name: '教育培训', image: 'tech', case: '教务管理系统、在线学习平台、评估系统', value: '教育机构数字化升级周期缩短80%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [20.0, 22.5, 25.0, 28.0, 31.5, 34.8, 37.5, 40.2] },
    salaryDistribution: [
      { name: '10k以下', value: 5.8, count: 1650 },{ name: '10k~20k', value: 20.5, count: 5820 },
      { name: '20k~30k', value: 30.2, count: 8580 },{ name: '30k~40k', value: 25.5, count: 7240 },
      { name: '40k~50k', value: 12.5, count: 3550 },{ name: '50k以上', value: 5.5, count: 1560 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [2500, 3200, 4500, 5200, 6500, 7800, 9200, 11000] },
    trendInterpretation: { increment: '2023-2026年低代码开发工程师需求增长超3.4倍。', marketSpace: '企业数字化转型加速，低代码成为应用交付主流方式之一。', talentAdvice: '建议精通主流低代码平台，同时保持传统开发技能，培养业务分析与咨询能力。' }
  },
  6: { ...positionDefinition, name: '智能体运营师', lastUpdate: '2026-07-18',
    codes: ['NEW-2026-0006', 'NEW-2028-0006'], positionType: '运营管理类', domain: 'AI产品运营', updateFreq: '每周更新',
    positioning: '智能体运营师是负责AI智能体产品日常运营策略制定、用户增长与生态建设的专业人才。',
    introduction: '智能体运营师是AI产品商业化的关键角色，融合用户运营、数据分析与AI落地应用等能力。该岗位需要理解AI技术边界，通过数据驱动运营策略制定，推动智能体产品在B端和C端的规模化应用。',
    responsibilitiesList: ['制定智能体产品运营策略与增长计划', '分析用户行为数据并优化产品体验', '策划运营活动提升用户活跃度与留存', '管理智能体内容生态与创作者社区', '跟踪行业趋势并输出运营分析报告'],
    coreSkills: ['用户运营策略','数据分析能力','AI落地应用理解','内容生态运营','增长黑客方法论','用户分层与精细化运营','A/B测试与效果评估','社群运营与管理','竞品分析与市场调研','数据可视化与报告撰写'],
    plusSkills: ['Prompt Engineering基础','智能体产品设计思维','多平台运营能力','用户增长模型搭建','品牌营销策划','全球化运营经验','社区裂变玩法设计','运营自动化工具开发','付费转化策略','跨部门沟通与协调'],
    industryScenarios: [
      { name: '互联网平台', image: 'medical', case: 'AI助手类智能体产品用户增长与留存', value: '用户月活提升120%，留存率提高35%' },
      { name: '企业服务', image: 'education', case: '企业级智能体运营仪表盘与效能分析', value: '企业客户续费率提升45%，使用深度增加2倍' },
      { name: '电子商务', image: 'finance', case: '电商导购智能体运营策略与转化优化', value: '导购转化率提升28%，GMV增长15%' },
      { name: '内容社区', image: 'ecommerce', case: 'UGC智能体创作平台运营与生态建设', value: '创作者数量增长200%，内容产出提升3倍' },
      { name: '教育科技', image: 'tech', case: 'AI学习助手运营推广与用户分层', value: '付费转化率提升40%，完课率提高55%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [18.0, 20.5, 23.0, 25.8, 28.5, 31.2, 34.0, 36.5] },
    salaryDistribution: [
      { name: '10k以下', value: 7.2, count: 2150 },{ name: '10k~20k', value: 24.5, count: 7350 },
      { name: '20k~30k', value: 32.0, count: 9600 },{ name: '30k~40k', value: 22.8, count: 6840 },
      { name: '40k~50k', value: 10.5, count: 3150 },{ name: '50k以上', value: 3.0, count: 900 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [1800, 2400, 3200, 4200, 5500, 6800, 8200, 9500] },
    trendInterpretation: { increment: '2023-2026年智能体运营师需求从2,400增长至9,500，增长近4倍。', marketSpace: 'AI智能体商业化加速，运营人才缺口持续扩大，预计2027年需求将突破15,000。', talentAdvice: '建议深入理解AI产品生态，培养数据分析与用户增长能力，积累智能体运营实战经验。' }
  },
  7: { ...positionDefinition, name: 'AIGC内容工程师', lastUpdate: '2026-07-18',
    codes: ['NEW-2026-0007', 'NEW-2028-0007'], positionType: '内容技术类', domain: 'AIGC/内容生成', updateFreq: '每周更新',
    positioning: 'AIGC内容工程师是利用AI技术进行内容创作、优化与全流程管理的复合型技术人才。',
    introduction: 'AIGC内容工程师是AI生成内容浪潮中的核心岗位，融合内容创作、Prompt工程与技术开发能力。该岗位负责从内容策略制定到AI生成效果优化，实现高效的规模化内容生产。',
    responsibilitiesList: ['设计AIGC内容生产流程与Prompt策略', '训练和优化内容生成模型的效果', '搭建内容质量评估体系与审核标准', '开发自动化内容生产管线', '跟踪AIGC技术前沿与工具迭代'],
    coreSkills: ['AIGC工具使用（Midjourney/SD/DALL-E等）','Prompt Engineering高级技巧','内容创作与策划','Python脚本编写','图像/视频生成技术','自然语言处理基础','模型微调与LoRA训练','版权知识与内容合规','数据分析与效果评估','多模态内容理解'],
    plusSkills: ['3D内容生成技术','音频/音乐生成','视频编辑与后期','模型蒸馏与部署','前端展示开发','社区运营思维','多语言内容能力','AI绘画风格开发','知识图谱构建','技术教程撰写'],
    industryScenarios: [
      { name: '影视传媒', image: 'medical', case: 'AI辅助影视剧本生成、分镜设计与预渲染', value: '前期制作周期缩短60%，创意产出提升3倍' },
      { name: '广告营销', image: 'education', case: 'AI创意素材批量化生成与个性化投放', value: '素材生产效率提升8倍，点击率提高25%' },
      { name: '游戏开发', image: 'finance', case: 'AI角色原画、场景概念图与道具设计', value: '美术资产制作成本降低50%，迭代速度提升5倍' },
      { name: '出版传媒', image: 'ecommerce', case: 'AI辅助插画、排版设计与内容配图', value: '出版周期缩短40%，插图成本降低65%' },
      { name: '电商零售', image: 'tech', case: 'AI商品主图、详情页与营销海报批量生成', value: '上架效率提升10倍，点击转化率提升18%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [20.0, 22.8, 25.5, 28.5, 32.0, 35.5, 38.8, 42.0] },
    salaryDistribution: [
      { name: '10k以下', value: 5.5, count: 1650 },{ name: '10k~20k', value: 18.5, count: 5550 },
      { name: '20k~30k', value: 28.0, count: 8400 },{ name: '30k~40k', value: 28.5, count: 8550 },
      { name: '40k~50k', value: 15.0, count: 4500 },{ name: '50k以上', value: 4.5, count: 1350 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [2200, 3200, 4500, 5800, 7200, 8800, 10500, 12000] },
    trendInterpretation: { increment: '2023-2026年AIGC内容工程师需求从3,200增长至12,000，增长超3.7倍。', marketSpace: 'AIGC产业爆发推动内容工程师需求激增，成为数字内容领域最热门岗位之一。', talentAdvice: '建议精通主流AIGC工具，深耕Prompt Engineering与模型调优，保持对技术迭代的敏感度。' }
  },
  8: { ...positionDefinition, name: '数据产品经理', lastUpdate: '2026-07-18',
    codes: ['NEW-2026-0008', 'NEW-2028-0008'], positionType: '产品管理类', domain: '数据产品/BI', updateFreq: '每月更新',
    positioning: '数据产品经理是负责数据产品规划、设计与全生命周期管理的专业产品人才。',
    introduction: '数据产品经理是数据驱动决策时代的核心岗位，融合数据分析、产品设计与商业理解等能力。该岗位负责从数据采集、分析到可视化展示的全链路产品设计，推动企业数据资产价值变现。',
    responsibilitiesList: ['规划数据产品路线图与功能迭代', '分析用户需求并设计数据分析产品', '制定数据指标体系和数据治理规范', '协同数据工程师推进产品开发', '跟踪数据产品使用效果并持续优化'],
    coreSkills: ['数据分析与统计学基础','产品规划与设计能力','SQL与数据提取能力','数据可视化工具使用','用户需求分析与调研','数据指标体系建设','A/B测试与实验设计','项目管理与跨部门协作','数据治理基础知识','商业分析思维'],
    plusSkills: ['Python/R数据分析','机器学习基础','数据仓库与数据湖理解','BI工具开发（Tableau/PowerBI）','数据中台产品经验','埋点设计与行为分析','增长黑客方法论','数据产品商业化','行业数据洞察','数据故事化表达能力'],
    industryScenarios: [
      { name: '金融保险', image: 'medical', case: '用户画像系统、智能风控数据产品', value: '风险识别效率提升60%，用户转化率提高22%' },
      { name: '电商零售', image: 'education', case: '商品推荐系统、用户行为分析平台', value: '推荐点击率提升35%，GMV增长18%' },
      { name: '在线教育', image: 'finance', case: '学习行为分析、教学效果评估数据产品', value: '教学效果量化评估，完课率提升40%' },
      { name: '医疗健康', image: 'ecommerce', case: '患者数据分析平台、医疗质量监控', value: '医疗服务质量提升25%，运营效率提高30%' },
      { name: '交通出行', image: 'tech', case: '出行数据分析、智能调度与路线规划', value: '调度效率提升45%，用户等待时间缩短30%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [22.0, 24.5, 27.5, 30.8, 34.0, 37.5, 41.0, 44.5] },
    salaryDistribution: [
      { name: '10k以下', value: 3.5, count: 1050 },{ name: '10k~20k', value: 15.0, count: 4500 },
      { name: '20k~30k', value: 28.5, count: 8550 },{ name: '30k~40k', value: 30.0, count: 9000 },
      { name: '40k~50k', value: 16.5, count: 4950 },{ name: '50k以上', value: 6.5, count: 1950 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [2800, 3600, 4800, 6200, 7800, 9200, 10800, 12500] },
    trendInterpretation: { increment: '2023-2026年数据产品经理需求从3,600增长至12,500，增长超3.4倍。', marketSpace: '企业数字化转型深入，数据产品经理成为连接业务与技术的关键桥梁，市场需求持续走高。', talentAdvice: '建议强化数据分析和产品设计能力，深入理解业务场景，培养数据驱动决策思维。' }
  },
  9: { ...positionDefinition, name: '工业智能训练师', lastUpdate: '2026-07-17',
    codes: ['NEW-2026-0009', 'NEW-2028-0009'], positionType: '技术研发类', domain: '智能制造/工业自动化', updateFreq: '每月更新',
    positioning: '工业智能训练师是专注于工业场景下AI模型训练、部署与持续优化的工程技术人才。',
    introduction: '工业智能训练师是智能制造升级中的关键技术岗位，融合机器学习、工业物联网与自动化控制等技术。该岗位负责从数据采集、模型训练到产线部署的全流程AI落地，推动工业4.0智能化转型。',
    responsibilitiesList: ['设计工业AI模型训练方案与数据采集策略', '训练和优化工业视觉/检测/预测模型', '搭建仿真环境进行模型验证与迭代', '将模型部署到工业产线并监控运行', '持续优化模型精度与推理性能'],
    coreSkills: ['机器学习与深度学习','计算机视觉','工业物联网基础知识','传感器数据处理','模型训练与调优','Python/C++编程','数据标注与管理','模型压缩与部署','工业通信协议','质量检测算法'],
    plusSkills: ['强化学习','数字孪生技术','边缘计算部署','自动化控制基础','工业机器人编程','MES/SCADA系统理解','故障预测与健康管理','实时数据处理','项目管理和敏捷开发','技术文档标准编写'],
    industryScenarios: [
      { name: '汽车制造', image: 'medical', case: '车辆零部件视觉质检、焊接质量检测', value: '质检准确率99.8%，检测效率提升5倍' },
      { name: '电子装配', image: 'education', case: 'PCB缺陷检测、元器件定位与组装', value: '缺陷检出率提升至99.5%，误判率降低70%' },
      { name: '食品加工', image: 'finance', case: '食品外观分拣、异物检测与品质分级', value: '分拣效率提升3倍，品质一致性提高45%' },
      { name: '钢铁冶金', image: 'ecommerce', case: '钢材表面缺陷检测、炉温智能调控', value: '缺陷发现时间缩短80%，能源消耗降低12%' },
      { name: '纺织服装', image: 'tech', case: '面料瑕疵检测、颜色对版与裁剪优化', value: '面料利用率提升8%，次品率降低55%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [24.0, 26.5, 29.5, 32.8, 36.0, 39.5, 42.5, 45.8] },
    salaryDistribution: [
      { name: '10k以下', value: 4.2, count: 1050 },{ name: '10k~20k', value: 12.8, count: 3200 },
      { name: '20k~30k', value: 24.5, count: 6120 },{ name: '30k~40k', value: 30.0, count: 7500 },
      { name: '40k~50k', value: 20.5, count: 5120 },{ name: '50k以上', value: 8.0, count: 2000 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [1500, 2200, 3200, 4200, 5500, 6800, 8200, 9500] },
    trendInterpretation: { increment: '2023-2026年工业智能训练师需求增长超4.3倍，从2,200增至9,500。', marketSpace: '智能制造2025战略全面落地，工业AI成为制造业升级核心驱动力。', talentAdvice: '建议重点掌握计算机视觉与边缘部署技术，积累工业场景实战经验，深入了解产线工艺流程。' }
  },
  10: { ...positionDefinition, name: '区块链解决方案架构师', lastUpdate: '2026-07-17',
    codes: ['NEW-2026-0010', 'NEW-2028-0010'], positionType: '架构设计类', domain: '区块链/Web3', updateFreq: '每月更新',
    positioning: '区块链解决方案架构师是企业级区块链系统架构设计与技术选型的高级技术专家。',
    introduction: '区块链解决方案架构师是区块链技术商业化的关键角色，融合分布式系统、密码学与行业领域知识。该岗位负责从业务需求分析到区块链网络设计、部署与运维的全流程技术方案。',
    responsibilitiesList: ['设计企业级区块链网络架构与技术方案', '进行共识机制选型与智能合约设计', '制定区块链安全策略与隐私保护方案', '指导开发团队进行链上应用开发', '跟踪区块链技术演进与行业合规要求'],
    coreSkills: ['区块链核心原理','分布式系统设计','共识算法（PBFT/PoS/DAG）','智能合约开发（Solidity/Rust）','密码学基础','架构设计能力','跨链技术','去中心化应用设计','系统安全与审计','性能优化与扩容策略'],
    plusSkills: ['Web3全栈开发','零知识证明','DeFi协议设计','NFT标准与生态','节点运维与监控','Layer2扩容技术','Tokenomics设计','数据上链方案','企业合规与监管','技术社区运营'],
    industryScenarios: [
      { name: '供应链金融', image: 'medical', case: '应收账款的区块链确权与可信流转', value: '融资效率提升5倍，信用风险降低40%' },
      { name: '数字身份', image: 'education', case: '去中心化数字身份管理与验证系统', value: '身份验证成本降低70%，数据泄露风险减少85%' },
      { name: '版权保护', image: 'finance', case: '数字内容版权存证与交易溯源平台', value: '版权确权时间从30天缩短至2小时' },
      { name: '能源交易', image: 'ecommerce', case: '分布式能源的点对点可信交易网络', value: '交易成本降低60%，结算效率提升20倍' },
      { name: '医疗数据共享', image: 'tech', case: '医疗健康数据的隐私安全共享与授权', value: '数据共享效率提升10倍，合规成本降低50%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [28.0, 31.0, 34.5, 38.0, 42.0, 46.0, 50.0, 54.0] },
    salaryDistribution: [
      { name: '10k以下', value: 2.0, count: 400 },{ name: '10k~20k', value: 8.5, count: 1700 },
      { name: '20k~30k', value: 18.0, count: 3600 },{ name: '30k~40k', value: 28.5, count: 5700 },
      { name: '40k~50k', value: 28.0, count: 5600 },{ name: '50k以上', value: 15.0, count: 3000 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [1200, 1600, 2200, 2800, 3500, 4200, 5000, 5800] },
    trendInterpretation: { increment: '2023-2026年区块链架构师需求增长超3.8倍，从1,600增至5,800。', marketSpace: 'Web3与实体经济融合加速，企业级区块链应用进入快速发展期。', talentAdvice: '建议深耕共识机制与密码学底层技术，关注行业合规动态，积累跨行业解决方案设计经验。' }
  },
  11: { ...positionDefinition, name: '智能硬件产品经理', lastUpdate: '2026-07-16',
    codes: ['NEW-2026-0011', 'NEW-2028-0011'], positionType: '产品管理类', domain: '智能硬件/IoT', updateFreq: '每月更新',
    positioning: '智能硬件产品经理是负责智能硬件产品从概念定义到量产上市的全流程产品管理者。',
    introduction: '智能硬件产品经理是AIoT时代的核心产品角色，融合硬件设计、嵌入式系统与互联网产品思维。该岗位需要协调工业设计、硬件研发、固件开发与供应链等多团队，将创新概念转化为可量产的产品。',
    responsibilitiesList: ['定义智能硬件产品需求与功能规格', '协同工业设计与硬件研发推进产品开发', '管理产品开发周期与关键里程碑', '制定产品定价策略与上市计划', '跟踪产品上市后用户反馈并迭代优化'],
    coreSkills: ['硬件产品规划与定义','工业设计基础','嵌入式系统理解','项目管理能力','供应链管理基础','用户研究与需求分析','跨团队协调沟通','产品生命周期管理','成本分析与控制','品质管控流程'],
    plusSkills: ['IoT云平台对接','App端产品设计','AI语音/视觉交互设计','无线通信技术（BLE/WiFi/Zigbee）','电池与功耗管理','传感器选型','3D打印与手板验证','FCC/CE认证流程','电商运营思维','技术专利申请'],
    industryScenarios: [
      { name: '智能家居', image: 'medical', case: '智能音箱、智能照明、环境监测设备', value: '家居能源消耗降低25%，用户体验评分提升40%' },
      { name: '可穿戴设备', image: 'education', case: '智能手表、健康手环、智能眼镜', value: '健康监测准确率提升至95%，续航优化提高50%' },
      { name: '智慧安防', image: 'finance', case: '智能门锁、安防摄像头、传感器系统', value: '安防响应速度提升10倍，误报率降低80%' },
      { name: '医疗健康', image: 'ecommerce', case: '远程监护设备、智能药盒、健康检测仪', value: '患者依从性提升60%，远程诊疗覆盖扩大3倍' },
      { name: '智慧教育', image: 'tech', case: '智能学习平板、教育机器人、AR学习设备', value: '学习效率提升35%，教学互动性增强50%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [20.0, 22.5, 25.0, 28.0, 31.5, 35.0, 38.0, 41.0] },
    salaryDistribution: [
      { name: '10k以下', value: 4.5, count: 1080 },{ name: '10k~20k', value: 16.0, count: 3840 },
      { name: '20k~30k', value: 30.0, count: 7200 },{ name: '30k~40k', value: 28.0, count: 6720 },
      { name: '40k~50k', value: 15.5, count: 3720 },{ name: '50k以上', value: 6.0, count: 1440 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [1000, 1400, 2000, 2600, 3300, 4000, 4800, 5500] },
    trendInterpretation: { increment: '2023-2026年智能硬件产品经理需求增长超4.5倍，从1,400增至5,500。', marketSpace: 'AIoT设备市场持续扩张，智能硬件产品经理成为消费电子领域稀缺人才。', talentAdvice: '建议深入理解硬件开发全流程，积累多品类产品经验，培养软硬件结合的系统思维。' }
  },
  12: { ...positionDefinition, name: '数据中心能效专家', lastUpdate: '2026-07-16',
    codes: ['NEW-2026-0012', 'NEW-2028-0012'], positionType: '技术运维类', domain: '数据中心/绿色计算', updateFreq: '每月更新',
    positioning: '数据中心能效专家是专注于数据中心能源效率优化、绿色低碳运营与基础设施管理的专业技术人才。',
    introduction: '数据中心能效专家是双碳战略和AI算力爆发背景下的新兴关键岗位，融合电力工程、暖通空调与IT系统知识。该岗位负责从供电、散热到IT负载的全链路能效优化，确保数据中心安全、高效、绿色运行。',
    responsibilitiesList: ['评估数据中心能效水平并制定优化方案', '优化制冷系统与气流组织降低PUE', '部署智能能耗监控与管理系统', '规划绿色能源接入与储能方案', '跟踪能效指标并输出优化报告'],
    coreSkills: ['数据中心基础设施架构','电力系统与UPS','暖通空调与制冷技术','能效评估方法（PUE/DCiE）','能耗监控系统','气流仿真与优化','IT设备功耗管理','绿色能源技术','数据中心运维管理','项目管理与合规'],
    plusSkills: ['液冷技术部署','AI辅助能效调优','碳足迹核算','可再生能源接入','储能系统设计','数据中心自动化运维','热回收技术','水处理与节水技术','数据中心认证（LEED/CEEDA）','供应链绿色管理'],
    industryScenarios: [
      { name: '互联网/云计算', image: 'medical', case: '超大规模数据中心能效优化与智能调控', value: 'PUE从1.4降至1.15，年节电超3000万度' },
      { name: '金融行业', image: 'education', case: '金融数据中心高可靠与能效平衡方案', value: '可靠性99.999%同时能耗降低22%' },
      { name: '电信运营商', image: 'finance', case: '5G核心网数据中心绿色化改造', value: '单站功耗降低18%，机柜密度提升30%' },
      { name: '政府/公共服务', image: 'ecommerce', case: '政务云数据中心低碳运营与PUE优化', value: '运营成本降低35%，碳排放减少40%' },
      { name: '科研计算', image: 'tech', case: '高性能计算中心液冷散热与能效管理', value: '算力密度提升3倍，散热能耗降低50%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [18.0, 20.0, 22.5, 25.0, 28.0, 31.0, 34.0, 36.5] },
    salaryDistribution: [
      { name: '10k以下', value: 6.0, count: 1200 },{ name: '10k~20k', value: 20.0, count: 4000 },
      { name: '20k~30k', value: 32.0, count: 6400 },{ name: '30k~40k', value: 25.0, count: 5000 },
      { name: '40k~50k', value: 12.0, count: 2400 },{ name: '50k以上', value: 5.0, count: 1000 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [800, 1100, 1600, 2200, 2800, 3500, 4200, 5000] },
    trendInterpretation: { increment: '2023-2026年数据中心能效专家需求增长超4.2倍，从1,100增至5,000。', marketSpace: 'AI算力爆发推动数据中心建设高速增长，能效优化成为刚需，人才缺口持续扩大。', talentAdvice: '建议系统掌握数据中心全栈技术，深入液冷与AI能效调优等前沿方向，积累大型项目实战经验。' }
  },
  13: { ...positionDefinition, name: '隐私计算工程师', lastUpdate: '2026-07-15',
    codes: ['NEW-2026-0013', 'NEW-2028-0013'], positionType: '技术研发类', domain: '数据安全/隐私计算', updateFreq: '每月更新',
    positioning: '隐私计算工程师是负责隐私计算平台架构设计、算法研发与应用落地的专业技术人才。',
    introduction: '隐私计算工程师是数据要素时代的关键安全角色，融合密码学、分布式计算与机器学习等技术。该岗位负责设计并实现联邦学习、多方安全计算、可信执行环境等隐私保护技术方案，实现数据可用不可见。',
    responsibilitiesList: ['设计隐私计算平台架构与技术方案', '开发和优化联邦学习算法与安全协议', '实现多方安全计算与同态加密应用', '搭建可信执行环境并验证安全性', '支持业务方接入隐私计算平台'],
    coreSkills: ['密码学基础（同态加密/秘密分享等）','联邦学习框架','多方安全计算协议','可信执行环境（TEE/SGX）','分布式系统设计','机器学习基础','Python/C++/Rust编程','数据脱敏与匿名化','性能优化与工程化','安全协议设计与验证'],
    plusSkills: ['差分隐私技术','零知识证明','区块链与隐私计算融合','硬件安全模块（HSM）','数据资产管理与合规','MPC加速硬件','隐私保护机器学习','数据交易与定价','云计算安全架构','安全审计与渗透测试'],
    industryScenarios: [
      { name: '金融风控', image: 'medical', case: '银行间联合风控建模、黑名单共享查询', value: '风控模型准确率提升20%，数据不出域即可建模' },
      { name: '医疗健康', image: 'education', case: '多医院联合医疗AI训练、病历隐私保护', value: '训练数据规模扩大5倍，患者隐私零泄露' },
      { name: '广告营销', image: 'finance', case: '多方数据融合的精准营销、人群画像', value: '营销转化率提升35%，用户隐私得到合规保护' },
      { name: '政务数据', image: 'ecommerce', case: '政务数据安全共享、城市治理联合分析', value: '跨部门数据共享效率提升10倍，安全合规达标' },
      { name: '人力资源', image: 'tech', case: '多企业联合人才画像、薪酬水平安全比对', value: '人才匹配精准度提升40%，企业数据不泄露' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [24.0, 26.5, 29.5, 33.0, 36.5, 40.0, 44.0, 47.5] },
    salaryDistribution: [
      { name: '10k以下', value: 2.8, count: 560 },{ name: '10k~20k', value: 10.5, count: 2100 },
      { name: '20k~30k', value: 20.0, count: 4000 },{ name: '30k~40k', value: 30.5, count: 6100 },
      { name: '40k~50k', value: 24.0, count: 4800 },{ name: '50k以上', value: 12.2, count: 2440 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [900, 1400, 2100, 2800, 3600, 4500, 5500, 6500] },
    trendInterpretation: { increment: '2023-2026年隐私计算工程师需求从1,400增长至6,500，增长超4.6倍。', marketSpace: '数据要素市场化与隐私合规驱动隐私计算技术快速普及，专业人才供不应求。', talentAdvice: '建议深耕密码学底层技术，关注联邦学习与TEE工程化方向，积累跨行业落地案例。' }
  },
  14: { ...positionDefinition, name: '数字孪生架构师', lastUpdate: '2026-07-15',
    codes: ['NEW-2026-0014', 'NEW-2028-0014'], positionType: '架构设计类', domain: '数字孪生/仿真', updateFreq: '每月更新',
    positioning: '数字孪生架构师是负责数字孪生系统架构设计、三维建模与实时数据融合的高级技术专家。',
    introduction: '数字孪生架构师是物理世界数字化映射的核心建设者，融合3D可视化、IoT实时数据与仿真模拟等技术。该岗位负责从数据采集、模型构建到虚实同步的数字孪生全链路架构设计，赋能智慧城市与工业4.0。',
    responsibilitiesList: ['设计数字孪生平台整体架构与技术路线', '构建三维场景与物理模型的数字化映射', '实现IoT实时数据与数字孪生体同步', '开发仿真推演与预测分析能力', '优化大规模场景渲染与交互性能'],
    coreSkills: ['三维建模与渲染引擎','Unity/Unreal引擎开发','IoT数据采集与处理','实时数据同步技术','空间计算与GIS','3D可视化开发（WebGL/Three.js）','仿真建模与算法','云计算与分布式架构','数字孪生标准与协议','性能优化与LOD技术'],
    plusSkills: ['BIM/CIM技术','物理引擎仿真','AR/VR交互开发','数字孪生城市项目经验','大规模点云数据处理','AI辅助建模','数字孪生标准化（ISO 23247）','实时云渲染','多源数据融合','智慧城市解决方案'],
    industryScenarios: [
      { name: '智慧城市', image: 'medical', case: '城市级数字孪生底座、交通仿真与规划', value: '城市管理效率提升40%，应急响应速度提高60%' },
      { name: '工业制造', image: 'education', case: '工厂数字孪生、产线仿真与预测维护', value: '设备停机时间减少45%，生产效率提升25%' },
      { name: '建筑地产', image: 'finance', case: '建筑BIM数字孪生、施工进度可视化', value: '施工返工率降低35%，项目交付周期缩短20%' },
      { name: '能源电力', image: 'ecommerce', case: '风电场/电网数字孪生与运行优化', value: '发电效率提升8%，运维成本降低30%' },
      { name: '水利水务', image: 'tech', case: '流域数字孪生、防洪调度与水资源管理', value: '防洪预警提前2小时，水资源利用率提升15%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [25.0, 27.5, 30.5, 34.0, 38.0, 42.0, 46.0, 50.0] },
    salaryDistribution: [
      { name: '10k以下', value: 2.5, count: 450 },{ name: '10k~20k', value: 9.5, count: 1710 },
      { name: '20k~30k', value: 20.0, count: 3600 },{ name: '30k~40k', value: 28.0, count: 5040 },
      { name: '40k~50k', value: 25.0, count: 4500 },{ name: '50k以上', value: 15.0, count: 2700 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [800, 1200, 1800, 2500, 3200, 4000, 4800, 5600] },
    trendInterpretation: { increment: '2023-2026年数字孪生架构师需求从1,200增长至5,600，增长超4.6倍。', marketSpace: '智慧城市与工业4.0建设加速，数字孪生成核心技术底座，高端人才极度稀缺。', talentAdvice: '建议掌握3D可视化与实时数据融合核心技术，参与大型数字孪生项目，积累跨领域解决方案经验。' }
  },
  15: { ...positionDefinition, name: '量子计算应用工程师', lastUpdate: '2026-07-14',
    codes: ['NEW-2026-0015', 'NEW-2028-0015'], positionType: '前沿技术类', domain: '量子计算', updateFreq: '每月更新',
    positioning: '量子计算应用工程师是探索量子计算在行业场景中应用落地的前沿技术研究人才。',
    introduction: '量子计算应用工程师是量子技术商业化进程中的关键角色，融合量子算法、量子物理与行业应用知识。该岗位负责将量子计算理论转化为可解决实际问题的应用方案，推动量子计算在金融、制药、材料等领域的实用化进程。',
    responsibilitiesList: ['研究量子算法在行业场景中的适用性', '开发和优化量子电路与量子程序', '构建量子-经典混合计算应用方案', '在量子云平台上进行实验验证', '跟踪量子硬件与软件生态最新进展'],
    coreSkills: ['量子计算基础（叠加/纠缠/量子门）','量子算法设计（Shor/Grover/VQE）','量子编程框架（Qiskit/Cirq/Pennylane）','线性代数与量子力学','Python编程','算法复杂度分析','优化理论与组合优化','量子纠错基础','量子硬件原理（超导/离子阱）','技术文档与论文阅读'],
    plusSkills: ['量子化学模拟','量子机器学习','量子密码学与QKD','量子硬件校准与噪声建模','经典-HPC混合计算','量子退火（D-Wave）','量子随机数生成','量子传感技术','量子计算专利布局','开源量子社区贡献'],
    industryScenarios: [
      { name: '金融投资', image: 'medical', case: '量子投资组合优化、风险模拟与定价', value: '投资组合优化效率提升100倍，风险计算精度提高30%' },
      { name: '医药研发', image: 'education', case: '量子分子模拟加速药物分子筛选', value: '候选分子筛选速度提升1000倍，研发周期缩短60%' },
      { name: '材料科学', image: 'finance', case: '量子计算辅助新材料设计与性能预测', value: '新材料发现效率提升100倍，实验成本降低80%' },
      { name: '网络安全', image: 'ecommerce', case: '抗量子密码算法研发与安全迁移方案', value: '后量子安全方案覆盖2027年合规需求' },
      { name: '交通物流', image: 'tech', case: '量子优化求解大规模路径规划与调度', value: '配送效率提升15%，物流成本降低20%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [30.0, 33.0, 36.5, 40.0, 44.0, 48.0, 52.0, 56.0] },
    salaryDistribution: [
      { name: '10k以下', value: 1.5, count: 180 },{ name: '10k~20k', value: 5.0, count: 600 },
      { name: '20k~30k', value: 12.0, count: 1440 },{ name: '30k~40k', value: 22.0, count: 2640 },
      { name: '40k~50k', value: 30.0, count: 3600 },{ name: '50k以上', value: 29.5, count: 3540 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [500, 700, 1000, 1400, 1900, 2500, 3200, 3800] },
    trendInterpretation: { increment: '2023-2026年量子计算应用工程师需求从700增长至3,800，增长超5.4倍。', marketSpace: '量子计算产业化进程加速，金融、制药等行业先行布局，顶尖人才全球争抢。', talentAdvice: '建议夯实量子计算理论基础，掌握主流量子编程框架，关注量子硬件突破与行业应用场景探索。' }
  },
  16: { ...positionDefinition, name: '脑机接口研究员', lastUpdate: '2026-07-14',
    codes: ['NEW-2026-0016', 'NEW-2028-0016'], positionType: '前沿技术类', domain: '脑机接口/神经科学', updateFreq: '每月更新',
    positioning: '脑机接口研究员是探索大脑与计算机直接通信技术的前沿科学研究与工程应用人才。',
    introduction: '脑机接口研究员是人机交互革命的前沿探索者，融合神经科学、信号处理、机器学习与硬件工程等多学科知识。该岗位负责从神经信号采集、解码算法开发到BCI系统集成的全链条研究，推动脑机接口从实验室走向实际应用。',
    responsibilitiesList: ['设计脑机接口实验方案与数据采集流程', '开发神经信号解码算法（EEG/fNIRS等）', '优化信号处理与特征提取流水线', '搭建BCI原型系统并进行用户测试', '撰写研究报告与学术论文'],
    coreSkills: ['神经科学基础','脑电/神经信号处理','机器学习与模式识别','Python/MATLAB编程','信号滤波与特征提取','实验设计与数据分析','实时系统开发','人机交互基础','生物医学工程','学术论文阅读与撰写'],
    plusSkills: ['侵入式BCI技术','fMRI/fNIRS数据处理','神经反馈训练','嵌入式硬件开发','眼动追踪与多模态融合','脑机接口芯片设计','神经可塑性研究','AI辅助脑信号解码','医疗设备认证流程','开源BCI社区贡献'],
    industryScenarios: [
      { name: '医疗康复', image: 'medical', case: '运动功能障碍患者的脑控外骨骼康复', value: '运动功能恢复率提升40%，康复周期缩短50%' },
      { name: '人机交互', image: 'education', case: '非侵入式脑机打字、意念控制智能设备', value: '脑控打字速度提升至60字符/分，准确率95%' },
      { name: '教育培训', image: 'finance', case: '注意力监测与神经反馈提升学习效率', value: '学习专注度提升35%，知识留存率提高40%' },
      { name: '娱乐游戏', image: 'ecommerce', case: '脑波控制游戏、沉浸式VR神经交互', value: '游戏沉浸感提升200%，交互延迟降低至50ms' },
      { name: '军事航天', image: 'tech', case: '飞行员/航天员状态监测与辅助决策', value: '任务执行效率提升25%，疲劳风险降低60%' }
    ],
    salaryTrend: { periods: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], values: [28.0, 31.0, 34.5, 38.0, 42.0, 46.0, 50.0, 54.0] },
    salaryDistribution: [
      { name: '10k以下', value: 2.0, count: 200 },{ name: '10k~20k', value: 6.5, count: 650 },
      { name: '20k~30k', value: 14.0, count: 1400 },{ name: '30k~40k', value: 24.0, count: 2400 },
      { name: '40k~50k', value: 30.0, count: 3000 },{ name: '50k以上', value: 23.5, count: 2350 }
    ],
    demandTrend: { years: ['2023上半年','2023下半年','2024上半年','2024下半年','2025上半年','2025下半年','2026上半年','2026下半年'], data: [300, 500, 800, 1200, 1600, 2200, 2800, 3500] },
    trendInterpretation: { increment: '2023-2026年脑机接口研究员需求从500增长至3,500，增长超6倍。', marketSpace: '脑机接口技术进入加速突破期，Neuralink等公司推动产业化，高端研究人才全球紧缺。', talentAdvice: '建议深入掌握神经信号处理与机器学习，积累跨学科研究经验，关注侵入式与非侵入式两条技术路线。' }
  }
}

// ===== 全景图谱数据 =====
export const panoramaEntities = [
  // 岗位实体 (圆形)
  { id: 'job-1', name: 'Java开发工程师', category: 0, symbolSize: 60 },
  { id: 'job-2', name: '后端开发工程师', category: 0, symbolSize: 55 },
  { id: 'job-3', name: '服务开发工程师', category: 0, symbolSize: 50 },
  { id: 'job-4', name: '云原生开发工程师', category: 0, symbolSize: 55 },
  { id: 'job-5', name: '前端开发工程师', category: 0, symbolSize: 55 },
  { id: 'job-6', name: '全栈开发工程师', category: 0, symbolSize: 50 },
  { id: 'job-7', name: '数据分析师', category: 0, symbolSize: 55 },
  { id: 'job-8', name: '算法工程师', category: 0, symbolSize: 55 },
  { id: 'job-9', name: '测试开发工程师', category: 0, symbolSize: 50 },
  { id: 'job-10', name: '运维工程师', category: 0, symbolSize: 50 },
  // 等级实体 (六边形)
  { id: 'level-1', name: '初级工程师', category: 1, symbolSize: 45 },
  { id: 'level-2', name: '中级工程师', category: 1, symbolSize: 45 },
  { id: 'level-3', name: '高级工程师', category: 1, symbolSize: 45 },
  { id: 'level-4', name: '资深工程师', category: 1, symbolSize: 45 },
  // 技能实体 (矩形)
  { id: 'skill-1', name: 'Spring Boot', category: 2, symbolSize: 50 },
  { id: 'skill-2', name: 'JVM', category: 2, symbolSize: 45 },
  { id: 'skill-3', name: 'MySQL', category: 2, symbolSize: 45 },
  { id: 'skill-4', name: 'Docker', category: 2, symbolSize: 45 },
  { id: 'skill-5', name: 'Kubernetes', category: 2, symbolSize: 50 },
  { id: 'skill-6', name: '微服务', category: 2, symbolSize: 45 },
  { id: 'skill-7', name: 'Redis', category: 2, symbolSize: 45 },
  { id: 'skill-8', name: '消息队列', category: 2, symbolSize: 45 },
  { id: 'skill-9', name: '设计模式', category: 2, symbolSize: 45 },
  { id: 'skill-10', name: '分布式', category: 2, symbolSize: 45 },
  { id: 'skill-11', name: 'Python基础', category: 2, symbolSize: 45 },
  { id: 'skill-12', name: '机器学习', category: 2, symbolSize: 45 },
  { id: 'skill-13', name: '深度学习', category: 2, symbolSize: 45 },
  { id: 'skill-14', name: '数据分析', category: 2, symbolSize: 45 },
  { id: 'skill-15', name: '数据可视化', category: 2, symbolSize: 45 },
  { id: 'skill-16', name: 'Agents框架', category: 2, symbolSize: 45 },
  { id: 'skill-17', name: '大模型应用', category: 2, symbolSize: 45 },
  { id: 'skill-18', name: '前端框架', category: 2, symbolSize: 45 },
  { id: 'skill-19', name: 'Node.js', category: 2, symbolSize: 45 },
  { id: 'skill-20', name: 'CSS/样式', category: 2, symbolSize: 45 },
  { id: 'skill-21', name: '云原生', category: 2, symbolSize: 45 },
  // 技术栈实体 (三角形)
  { id: 'tech-1', name: 'Java', category: 3, symbolSize: 50 },
  { id: 'tech-2', name: 'Python', category: 3, symbolSize: 50 },
  { id: 'tech-3', name: 'SQL', category: 3, symbolSize: 45 },
  { id: 'tech-4', name: 'PyTorch', category: 3, symbolSize: 50 },
  { id: 'tech-5', name: 'RAG', category: 3, symbolSize: 45 },
  { id: 'tech-6', name: 'Go', category: 3, symbolSize: 45 },
  { id: 'tech-7', name: 'TypeScript', category: 3, symbolSize: 45 }
]

export const panoramaLinks = [
  // Java开发工程师关联
  { source: 'job-1', target: 'skill-1', value: 1 },
  { source: 'job-1', target: 'skill-2', value: 1 },
  { source: 'job-1', target: 'skill-3', value: 1 },
  { source: 'job-1', target: 'tech-1', value: 1 },
  // 后端开发工程师关联
  { source: 'job-2', target: 'skill-1', value: 1 },
  { source: 'job-2', target: 'skill-7', value: 1 },
  { source: 'job-2', target: 'skill-8', value: 1 },
  { source: 'job-2', target: 'tech-1', value: 1 },
  // 服务开发工程师关联
  { source: 'job-3', target: 'skill-9', value: 1 },
  { source: 'job-3', target: 'skill-10', value: 1 },
  { source: 'job-3', target: 'tech-6', value: 1 },
  // 云原生开发工程师关联
  { source: 'job-4', target: 'skill-4', value: 1 },
  { source: 'job-4', target: 'skill-5', value: 1 },
  { source: 'job-4', target: 'skill-6', value: 1 },
  // 其他岗位-技能关联
  { source: 'job-5', target: 'tech-7', value: 1 },
  { source: 'job-6', target: 'tech-1', value: 1 },
  { source: 'job-6', target: 'tech-7', value: 1 },
  { source: 'job-7', target: 'tech-2', value: 1 },
  { source: 'job-7', target: 'tech-3', value: 1 },
  { source: 'job-8', target: 'tech-2', value: 1 },
  { source: 'job-8', target: 'tech-4', value: 1 },
  { source: 'job-9', target: 'tech-2', value: 1 },
  { source: 'job-10', target: 'skill-4', value: 1 },
  { source: 'job-10', target: 'skill-5', value: 1 },
  // 技能-技术栈关联
  { source: 'skill-1', target: 'tech-1', value: 1 },
  { source: 'skill-2', target: 'tech-1', value: 1 },
  { source: 'skill-3', target: 'tech-3', value: 1 },
  { source: 'skill-4', target: 'tech-1', value: 1 },
  { source: 'skill-5', target: 'tech-1', value: 1 },
  { source: 'skill-6', target: 'tech-1', value: 1 },
  { source: 'skill-1', target: 'tech-2', value: 1 },
  // 等级关联
  { source: 'level-1', target: 'skill-1', value: 1 },
  { source: 'level-2', target: 'skill-2', value: 1 },
  { source: 'level-3', target: 'skill-10', value: 1 },
  { source: 'level-4', target: 'skill-5', value: 1 },
  // 岗位-等级（全部岗位统一绑定等级）
  { source: 'job-1', target: 'level-1', value: 1 },
  { source: 'job-1', target: 'level-2', value: 1 },
  { source: 'job-1', target: 'level-3', value: 1 },
  { source: 'job-1', target: 'level-4', value: 1 },
  { source: 'job-2', target: 'level-1', value: 1 },
  { source: 'job-2', target: 'level-2', value: 1 },
  { source: 'job-2', target: 'level-3', value: 1 },
  { source: 'job-2', target: 'level-4', value: 1 },
  { source: 'job-3', target: 'level-1', value: 1 },
  { source: 'job-3', target: 'level-2', value: 1 },
  { source: 'job-3', target: 'level-3', value: 1 },
  { source: 'job-3', target: 'level-4', value: 1 },
  { source: 'job-4', target: 'level-1', value: 1 },
  { source: 'job-4', target: 'level-2', value: 1 },
  { source: 'job-4', target: 'level-3', value: 1 },
  { source: 'job-4', target: 'level-4', value: 1 },
  { source: 'job-5', target: 'level-1', value: 1 },
  { source: 'job-5', target: 'level-2', value: 1 },
  { source: 'job-5', target: 'level-3', value: 1 },
  { source: 'job-5', target: 'level-4', value: 1 },
  { source: 'job-6', target: 'level-1', value: 1 },
  { source: 'job-6', target: 'level-2', value: 1 },
  { source: 'job-6', target: 'level-3', value: 1 },
  { source: 'job-6', target: 'level-4', value: 1 },
  { source: 'job-7', target: 'level-1', value: 1 },
  { source: 'job-7', target: 'level-2', value: 1 },
  { source: 'job-7', target: 'level-3', value: 1 },
  { source: 'job-7', target: 'level-4', value: 1 },
  { source: 'job-8', target: 'level-1', value: 1 },
  { source: 'job-8', target: 'level-2', value: 1 },
  { source: 'job-8', target: 'level-3', value: 1 },
  { source: 'job-8', target: 'level-4', value: 1 },
  { source: 'job-9', target: 'level-1', value: 1 },
  { source: 'job-9', target: 'level-2', value: 1 },
  { source: 'job-9', target: 'level-3', value: 1 },
  { source: 'job-9', target: 'level-4', value: 1 },
  { source: 'job-10', target: 'level-1', value: 1 },
  { source: 'job-10', target: 'level-2', value: 1 },
  { source: 'job-10', target: 'level-3', value: 1 },
  { source: 'job-10', target: 'level-4', value: 1 },
  // 高级等级→技能（各岗位高级工程师绑定专属技能）
  { source: 'level-3', target: 'skill-1', value: 1 },
  { source: 'level-3', target: 'skill-10', value: 1 },
  { source: 'level-3', target: 'tech-1', value: 1 },
  { source: 'level-3', target: 'tech-2', value: 1 },
  { source: 'level-3', target: 'tech-3', value: 1 },
  { source: 'level-3', target: 'tech-4', value: 1 },
  { source: 'level-3', target: 'tech-5', value: 1 },
  // 技术栈视图扩展关联
  { source: 'skill-11', target: 'tech-2', value: 1 },
  { source: 'skill-12', target: 'tech-2', value: 1 },
  { source: 'skill-13', target: 'tech-2', value: 1 },
  { source: 'skill-14', target: 'tech-2', value: 1 },
  { source: 'skill-15', target: 'tech-2', value: 1 },
  { source: 'skill-16', target: 'tech-2', value: 1 },
  { source: 'skill-17', target: 'tech-2', value: 1 },
  { source: 'skill-18', target: 'tech-7', value: 1 },
  { source: 'skill-19', target: 'tech-7', value: 1 },
  { source: 'skill-20', target: 'tech-7', value: 1 },
  { source: 'skill-21', target: 'tech-6', value: 1 },
  { source: 'skill-5', target: 'tech-6', value: 1 },
  { source: 'skill-3', target: 'tech-7', value: 1 },
  { source: 'skill-14', target: 'tech-3', value: 1 }
]

export const panoramaCategories = [
  { name: '岗位实体', itemStyle: { color: '#F56C2D' } },
  { name: '等级实体', itemStyle: { color: '#9B59B6' } },
  { name: '技能实体', itemStyle: { color: '#409EFF' } },
  { name: '技术栈实体', itemStyle: { color: '#67C23A' } },
  { name: '行业实体', itemStyle: { color: '#00B4D8' } }
]

// 技术栈详情
export const techStackDetail = {
  Python: {
    name: 'Python',
    definition: 'Python是一种广泛使用的高级编程语言，以其简洁的语法和强大的生态系统在数据科学、AI开发领域占据主导地位。',
    difficulty: '入门',
    fields: ['数据科学', '人工智能', 'Web开发', '自动化测试', '后端服务'],
    resources: ['Python官方文档', '《流畅的Python》', 'LeetCode Python题库', 'Coursera Python专项课程']
  },
  Java: {
    name: 'Java',
    definition: 'Java是一种面向对象的编程语言，以"一次编写，到处运行"的理念在企业级应用开发中拥有不可替代的地位。',
    difficulty: '进阶',
    fields: ['企业应用', '微服务', '大数据', 'Android开发'],
    resources: ['Java官方文档', '《Java核心技术》', 'Spring官方指南']
  },
  SQL: {
    name: 'SQL',
    definition: '结构化查询语言是管理和操作关系型数据库的标准语言，是数据岗位的核心基础技能。',
    difficulty: '入门',
    fields: ['数据分析', '后端开发', '数据库管理', '商业智能'],
    resources: ['SQL教程', '《SQL必知必会》', 'LeetCode SQL题库']
  }
}

// 岗位等级视图
export const positionLevelData = {
  targetPosition: 'Java开发工程师',
  levels: [
    {
      name: '初级',
      required: ['Java基础', 'Spring Boot入门', 'MySQL基础'],
      plus: ['Git', 'Linux基础'],
      industry: '互联网中小企业'
    },
    {
      name: '中级',
      required: ['JVM优化', 'Spring Cloud', 'Redis', '消息队列'],
      plus: ['设计模式', '性能调优'],
      industry: '互联网中大型企业'
    },
    {
      name: '高级',
      required: ['分布式架构', '高并发设计', '系统设计', '微服务架构'],
      plus: ['团队管理', '技术选型'],
      industry: '大型互联网/金融企业'
    },
    {
      name: '资深',
      required: ['架构设计', '技术战略', '创新能力', '组织影响力'],
      plus: ['行业洞察', '技术品牌'],
      industry: '头部互联网/技术驱动型企业'
    }
  ],
  marketTrend: {
    categories: ['初级', '中级', '高级', '资深'],
    demandData: [40, 35, 18, 7],
    supplyData: [45, 30, 15, 10]
  }
}

// ===== 简历解析数据 =====
export const resumeList = [
  { id: 1, fileName: '张三_简历_2026.pdf', name: '张三', position: '前端开发工程师', size: '1.2MB', uploadTime: '2026-07-24 10:30', parseTime: '2026-07-24 10:32', status: '已解析' },
  { id: 2, fileName: '李四_简历_2026.pdf', name: '李四', position: 'Java工程师', size: '980KB', uploadTime: '2026-07-24 10:31', parseTime: '2026-07-24 10:33', status: '已解析' },
  { id: 3, fileName: '王五_简历_2026.docx', name: '王五', position: '产品经理', size: '1.5MB', uploadTime: '2026-07-24 10:32', parseTime: '2026-07-24 10:34', status: '已解析' },
  { id: 4, fileName: '赵六_简历_2026.pdf', name: '赵六', position: 'UI设计师', size: '2.1MB', uploadTime: '2026-07-24 10:33', parseTime: '2026-07-24 10:35', status: '已解析' },
  { id: 5, fileName: '孙七_简历_2026.pdf', name: '孙七', position: '数据分析师', size: '1.1MB', uploadTime: '2026-07-24 10:34', parseTime: '2026-07-24 10:36', status: '已解析' }
]

export const singleResumeData = {
  basicInfo: {
    name: '张三',
    gender: '男',
    age: 28,
    phone: '138****5678',
    email: 'zhangsan@email.com',
    city: '上海市',
    targetPosition: '前端开发工程师',
    targetSalary: '25K-35K'
  },
  education: [
    { period: '2016.09 - 2020.06', school: '上海交通大学', major: '计算机科学与技术', degree: '本科' }
  ],
  workExperience: [
    { period: '2022.03 - 至今', company: '某科技公司', position: '前端开发工程师', description: '负责公司核心产品前端架构设计与开发，使用Vue3 + TypeScript技术栈' },
    { period: '2020.07 - 2022.02', company: '某互联网公司', position: '初级前端工程师', description: '参与多个项目的前端开发，积累了丰富的组件化开发经验' }
  ],
  skills: ['Vue3', 'TypeScript', 'JavaScript', 'React', 'Webpack', 'Node.js', 'CSS/SCSS', 'ECharts'],
  projects: [
    { name: '智能数据分析平台', role: '前端负责人', description: '负责前端架构设计，使用Vue3+Element Plus实现复杂数据可视化功能' },
    { name: '电商管理系统', role: '前端开发', description: '负责商品管理、订单系统等核心模块的开发' }
  ],
  selfEvaluation: '拥有5年前端开发经验，熟悉Vue3/React等主流框架，具备良好的系统设计能力和团队协作精神，善于解决复杂技术问题。'
}

// 以下 resume 相关 mock 数据已 deprecated，由后端 /api/resume/analyze 提供真实数据。
export const resumeDetailDataMap = {
  '1': {
    basicInfo: { name: '张三', gender: '男', age: 28, phone: '138****5678', email: 'zhangsan@email.com', city: '上海市', address: '上海市浦东新区张江高科技园区', targetPosition: '前端开发工程师', targetIndustry: '互联网/科技', targetCity: '上海市', targetSalary: '25K-35K' },
    avatar: '张三',
    skills: ['Vue3', 'TypeScript', 'JavaScript', 'React', 'Webpack', 'Node.js', 'CSS/SCSS', 'ECharts', 'Webpack', 'Git'],
    summary: '拥有5年前端开发经验，精通Vue3/React等主流前端框架，具备大型项目架构设计能力。善于解决复杂技术问题，有良好的团队协作精神和系统设计能力。',
    education: [
      { period: '2016.09 - 2020.06', school: '上海交通大学', degree: '本科', major: '计算机科学与技术', gpa: '3.8/4.0', courses: '数据结构、操作系统、计算机网络、数据库原理、软件工程' }
    ],
    workExperience: [
      { period: '2022.03 - 至今', company: '某科技公司', position: '前端开发工程师', points: ['负责公司核心产品前端架构设计与开发，使用Vue3 + TypeScript技术栈', '主导前端组件库建设，封装30+通用组件，提升团队开发效率40%', '优化首屏加载性能，LCP从3.2s降至1.1s，提升用户体验', '推动前端工程化建设，搭建CI/CD流水线，实现自动化构建部署'] },
      { period: '2020.07 - 2022.02', company: '某互联网公司', position: '初级前端工程师', points: ['参与多个项目的前端开发，积累了丰富的组件化开发经验', '负责CRM系统前端模块开发，独立完成客户管理、数据看板等核心功能', '参与前端性能优化项目，页面渲染效率提升35%'] }
    ],
    projects: [
      { name: '智能数据分析平台', role: '前端负责人', time: '2023.06 - 2024.02', description: '企业级数据可视化分析平台，支持多数据源接入、拖拽式报表设计、实时数据监控', responsibilities: '负责前端架构设计和技术选型，搭建基于Vue3+ECharts的可视化框架，设计可扩展的报表引擎', achievement: '平台上线后服务200+企业客户，日均处理数据量超过500万条' },
      { name: '电商管理系统', role: '前端开发', time: '2021.08 - 2022.01', description: 'B2B电商后台管理系统，包括商品管理、订单处理、库存管理等核心业务模块', responsibilities: '负责商品管理、订单系统等核心模块的前端开发，设计与后端API对接方案', achievement: '系统支撑日均10万+订单处理，页面响应速度提升50%' }
    ],
    selfEvaluation: '拥有5年前端开发经验，熟悉Vue3/React等主流框架，具备良好的系统设计能力和团队协作精神，善于解决复杂技术问题。积极关注前端技术发展，持续学习新技术并应用于实际项目。'
  },
  '2': {
    basicInfo: { name: '李四', gender: '男', age: 30, phone: '136****9012', email: 'lisi@email.com', city: '北京市', address: '北京市海淀区中关村', targetPosition: 'Java工程师', targetIndustry: '互联网/科技', targetCity: '北京市', targetSalary: '30K-45K' },
    avatar: '李四',
    skills: ['Java', 'Spring Boot', 'Spring Cloud', 'MySQL', 'Redis', 'RabbitMQ', 'Docker', 'Kubernetes', 'MyBatis'],
    summary: '8年Java开发经验，精通微服务架构设计，有高并发系统设计与调优经验。主导过多个千万级用户量的平台建设，具备良好的技术视野和团队管理能力。',
    education: [
      { period: '2014.09 - 2018.06', school: '北京理工大学', degree: '本科', major: '软件工程', gpa: '3.6/4.0', courses: 'Java程序设计、数据库系统、软件架构设计、算法分析与设计' }
    ],
    workExperience: [
      { period: '2020.04 - 至今', company: '某互联网公司', position: '高级Java工程师', points: ['主导公司核心交易系统的微服务架构改造，拆分12个微服务模块', '设计高并发订单处理方案，系统QPS从2000提升至15000', '搭建分布式日志追踪和监控体系，实现全链路可观测性', '负责技术方案评审和代码审查，指导初中级工程师成长'] },
      { period: '2018.03 - 2020.03', company: '某科技公司', position: 'Java工程师', points: ['负责用户增长系统的后端开发，支持日均百万级用户访问', '参与消息推送平台建设，实现多通道智能推送，触达率提升60%', '优化数据库查询性能，慢查询数量降低80%'] }
    ],
    projects: [
      { name: '分布式交易中台', role: '技术负责人', time: '2021.06 - 2023.12', description: '支撑公司核心业务的高可用分布式交易平台，支持多种交易模式和结算方式', responsibilities: '负责中台架构设计和核心模块开发，制定技术规范和开发标准', achievement: '系统可用性达99.99%，日均处理交易额超5亿元' },
      { name: '智能营销平台', role: '后端开发', time: '2020.04 - 2021.05', description: '基于用户画像的智能营销自动化平台，支持多渠道精准营销', responsibilities: '负责用户标签系统和营销引擎的后端开发', achievement: '营销转化率提升45%，用户活跃度提升30%' }
    ],
    selfEvaluation: '8年后端开发经验，精通Java技术栈和微服务架构。具备大型分布式系统设计和调优能力，善于解决复杂业务问题和技术难题。热衷于技术分享和团队建设。'
  },
  '3': {
    basicInfo: { name: '王五', age: 29, phone: '137****4567', email: 'wangwu@email.com', city: '杭州市', targetPosition: '产品经理', targetIndustry: '互联网', targetCity: '杭州市', targetSalary: '20K-30K' },
    education: [{ period: '2015.09 - 2019.06', school: '浙江大学', degree: '本科', major: '市场营销', courses: '消费者行为学、市场调研、数据分析' }],
    workExperience: [
      { period: '2021.03 - 至今', company: '某电商平台', position: '产品经理', points: ['负责C端用户产品规划与迭代，推动产品DAU增长40%', '搭建用户需求反馈体系，产品NPS提升25%'] },
      { period: '2019.07 - 2021.02', company: '某创业公司', position: '助理产品经理', points: ['协助产品负责人完成需求文档编写与原型设计', '跟踪产品数据指标并进行竞品分析'] }
    ],
    skills: ['Axure', 'Figma', '数据分析', '用户调研', 'A/B测试', 'PRD', 'MindManager'],
    projects: [{ name: '用户增长中台', role: '产品负责人', time: '2022.06 - 2023.12', responsibilities: '负责用户增长中台的产品规划与落地', achievement: '赋能多条业务线，用户获取成本降低30%' }],
    selfEvaluation: '6年产品经验，擅长用户增长与数据驱动产品迭代。具备良好的跨团队协作能力和商业敏感度。'
  },
  '4': {
    basicInfo: { name: '赵六', age: 27, phone: '136****7890', email: 'zhaoliu@email.com', city: '深圳市', targetPosition: '数据分析师', targetIndustry: '互联网/科技', targetCity: '深圳市', targetSalary: '18K-28K' },
    education: [{ period: '2016.09 - 2020.06', school: '武汉大学', degree: '本科', major: '统计学', gpa: '3.5/4.0', courses: '概率论、数理统计、数据库原理' }],
    workExperience: [
      { period: '2022.04 - 至今', company: '某数据公司', position: '数据分析师', points: ['负责业务数据指标体系搭建，产出数据报表50+', '通过用户画像分析提升营销ROI 35%'] },
      { period: '2020.07 - 2022.03', company: '某咨询公司', position: '数据分析助理', points: ['协助完成客户数据分析报告20+份', '参与市场调研数据采集与清洗工作'] }
    ],
    skills: ['SQL', 'Python', 'Tableau', 'Excel', '统计学', '数据可视化', 'A/B测试'],
    projects: [{ name: '用户行为分析平台', role: '数据分析师', time: '2023.01 - 2023.12', responsibilities: '负责用户行为数据采集与分析模型设计', achievement: '输出核心分析报告30+，推动产品改进点20个' }],
    selfEvaluation: '4年数据分析经验，精通SQL/Python，具备扎实的统计学基础和业务分析能力。'
  },
  '5': {
    basicInfo: { name: '陈七', age: 26, phone: '135****2345', email: 'chenqi@email.com', city: '上海市', targetPosition: 'UI设计师', targetIndustry: '互联网/设计', targetCity: '上海市', targetSalary: '18K-26K' },
    education: [{ period: '2017.09 - 2021.06', school: '中国美术学院', degree: '本科', major: '视觉传达设计', courses: '平面设计、UI设计、品牌设计' }],
    workExperience: [
      { period: '2022.06 - 至今', company: '某设计公司', position: 'UI设计师', points: ['负责B端产品界面设计，设计规范制定', '独立完成3个大型项目的视觉设计方案'] },
      { period: '2021.07 - 2022.05', company: '某互联网公司', position: '初级UI设计师', points: ['配合完成产品界面设计与切图标注', '参与设计系统组件库建设'] }
    ],
    skills: ['Figma', 'Sketch', 'Photoshop', 'AE', '交互动效', '设计系统', 'UI/UX'],
    projects: [{ name: '企业管理系统重设计', role: 'UI设计师', time: '2023.03 - 2023.10', responsibilities: '负责整体视觉风格定调和页面设计', achievement: '设计系统覆盖50+页面，开发效率提升40%' }],
    selfEvaluation: '3年UI设计经验，精通Figma/Sketch，有设计系统搭建经验。具备良好的视觉审美和交互思维。'
  },
  '6': {
    basicInfo: { name: '孙八', age: 30, phone: '134****6789', email: 'sunba@email.com', city: '北京市', targetPosition: '算法工程师', targetIndustry: 'AI/科技', targetCity: '北京市', targetSalary: '30K-45K' },
    education: [{ period: '2014.09 - 2018.06', school: '清华大学', degree: '硕士', major: '计算机科学', gpa: '3.7/4.0' }],
    workExperience: [
      { period: '2020.04 - 至今', company: '某AI公司', position: '算法工程师', points: ['负责推荐算法研发，CTR提升15%', '构建离线训练pipeline，训练效率提升3倍'] },
      { period: '2018.07 - 2020.03', company: '某科技公司', position: '算法实习生', points: ['参与NLP模型训练与优化工作', '协助完成数据分析与特征工程'] }
    ],
    skills: ['Python', 'TensorFlow', 'PyTorch', '机器学习', '深度学习', '推荐系统', 'SQL'],
    projects: [{ name: '智能推荐系统', role: '算法工程师', time: '2021.06 - 2023.12', responsibilities: '负责召回排序算法研发与优化', achievement: '核心指标CTR提升15%，用户停留时长提升20%' }],
    selfEvaluation: '6年算法经验，精通机器学习与深度学习，有推荐系统大规模落地经验。'
  },
  '7': {
    basicInfo: { name: '周九', age: 28, phone: '133****5678', email: 'zhoujiu@email.com', city: '广州市', targetPosition: '产品运营', targetIndustry: '互联网', targetCity: '广州市', targetSalary: '15K-25K' },
    education: [{ period: '2015.09 - 2019.06', school: '中山大学', degree: '本科', major: '电子商务', courses: '市场营销、数据分析、用户运营' }],
    workExperience: [
      { period: '2021.05 - 至今', company: '某互联网平台', position: '产品运营', points: ['负责用户运营策略制定，月活增长30%', '搭建用户分层运营体系，转化率提升20%'] },
      { period: '2019.08 - 2021.04', company: '某电商公司', position: '运营专员', points: ['负责活动策划与执行，单场活动GMV破百万', '协助数据分析团队完成用户行为分析'] }
    ],
    skills: ['用户运营', '数据分析', '活动策划', '内容运营', 'A/B测试', 'Excel'],
    projects: [{ name: '用户增长运营体系', role: '产品运营', time: '2022.01 - 2023.12', responsibilities: '负责用户增长策略制定与执行', achievement: '年度新增用户增长50%，留存率提升15%' }],
    selfEvaluation: '5年运营经验，擅长用户增长与分层运营。具备数据驱动运营思维和较强的执行力。'
  },
  '8': {
    basicInfo: { name: '吴十', age: 27, phone: '132****9012', email: 'wushi@email.com', city: '成都市', targetPosition: '测试工程师', targetIndustry: '互联网/科技', targetCity: '成都市', targetSalary: '14K-22K' },
    education: [{ period: '2016.09 - 2020.06', school: '电子科技大学', degree: '本科', major: '软件工程', courses: '软件测试、数据结构、操作系统' }],
    workExperience: [
      { period: '2021.04 - 至今', company: '某科技公司', position: '测试工程师', points: ['负责全流程质量保障，编写测试用例200+', '搭建自动化测试框架，回归效率提升50%'] },
      { period: '2020.07 - 2021.03', company: '某软件公司', position: '测试实习生', points: ['参与功能测试与Bug跟踪工作', '编写测试报告与操作手册'] }
    ],
    skills: ['功能测试', '自动化测试', 'Python', 'Selenium', 'JMeter', '性能测试', 'MySQL'],
    projects: [{ name: '自动化测试平台', role: '测试工程师', time: '2022.06 - 2023.12', responsibilities: '负责自动化测试框架设计与实施', achievement: '自动化覆盖率达80%，测试周期缩短60%' }],
    selfEvaluation: '4年测试经验，精通功能测试与自动化测试。具备质量保障体系建设能力，擅长从用户角度发现产品问题。'
  }
}

// ===== 人岗匹配数据 =====
export const jobList = [
  { id: 1, name: '前端开发工程师', area: '上海市', company: '某科技公司', salary: '25K-35K', description: '负责Web前端架构设计与开发，使用Vue3/React技术栈，参与前端组件库建设', requirements: '精通Vue3/React，5年以上经验，熟悉TypeScript' },
  { id: 2, name: 'Java开发工程师', area: '北京市', company: '某互联网公司', salary: '30K-45K', description: '负责后端服务开发，参与微服务架构设计与实现', requirements: '精通Java、Spring Boot、MySQL，3年以上经验' },
  { id: 3, name: '产品经理', area: '杭州市', company: '某电商平台', salary: '20K-35K', description: '负责产品规划与设计，推动产品迭代升级', requirements: '3年以上产品经验，熟悉数据分析' },
  { id: 4, name: 'UI设计师', area: '上海市', company: '某设计公司', salary: '18K-28K', description: '负责产品UI设计，制定设计规范', requirements: '精通Figma/Sketch，2年以上设计经验' },
  { id: 5, name: '数据分析师', area: '深圳市', company: '某金融科技', salary: '22K-38K', description: '负责数据分析与建模，为业务决策提供数据支持', requirements: '精通SQL、Python，3年以上数据分析经验' },
  { id: 6, name: '运营专员', area: '广州市', company: '某电商平台', salary: '12K-20K', description: '负责用户运营，提升用户活跃度与留存', requirements: '1年以上运营经验，数据驱动思维' },
  { id: 7, name: '高级前端工程师', area: '上海市', company: '某互联网集团', salary: '35K-50K', description: '负责前端架构升级与性能优化，主导技术方案设计', requirements: '精通Vue3/React/TypeScript，7年以上前端经验' },
  { id: 8, name: '全栈开发工程师', area: '杭州市', company: '某科技公司', salary: '25K-40K', description: '负责前后端全链路开发，独立完成模块设计', requirements: '精通Java/Node.js/Vue，全栈开发能力' },
  { id: 9, name: '后端开发工程师', area: '北京市', company: '某互联网平台', salary: '28K-42K', description: '负责核心业务系统的后端开发与维护', requirements: '精通Java/Go，熟悉微服务架构，3年以上经验' },
  { id: 10, name: 'Java架构师', area: '上海市', company: '某头部科技公司', salary: '45K-65K', description: '负责整体技术架构设计，技术选型与规范制定', requirements: '精通Java生态，8年以上经验，有大规模分布式系统设计经验' },
  { id: 11, name: '高级产品经理', area: '深圳市', company: '某互联网大厂', salary: '30K-50K', description: '负责核心产品线规划，驱动产品创新与增长', requirements: '5年以上产品经验，有B端/C端产品经验均可' },
  { id: 12, name: 'UX设计师', area: '杭州市', company: '某知名互联网企业', salary: '20K-35K', description: '负责产品用户体验设计，用户研究与交互设计', requirements: '精通Figma/Sketch，3年以上UX设计经验' },
  { id: 13, name: '大数据开发工程师', area: '北京市', company: '某科技巨头', salary: '30K-50K', description: '负责大数据平台开发与数据管道建设', requirements: '精通Spark/Flink/Hadoop，3年以上大数据开发经验' },
  { id: 14, name: '数据工程师', area: '上海市', company: '某金融科技公司', salary: '25K-40K', description: '负责数据仓库建设与ETL开发', requirements: '精通SQL/Python，有数据仓库建模经验' },
  { id: 15, name: '视觉设计师', area: '广州市', company: '某大型互联网公司', salary: '16K-28K', description: '负责品牌视觉设计与营销素材设计', requirements: '精通PS/AI，2年以上视觉设计经验' },
  { id: 16, name: '用户运营专家', area: '杭州市', company: '某头部电商平台', salary: '20K-35K', description: '负责用户增长策略制定与执行', requirements: '3年以上用户运营经验，擅长数据分析' },
  { id: 17, name: '内容运营', area: '北京市', company: '某内容平台', salary: '14K-22K', description: '负责内容生态建设与创作者运营', requirements: '2年以上内容运营经验，熟悉内容平台机制' },
  { id: 18, name: 'H5前端开发', area: '深圳市', company: '某移动互联网公司', salary: '18K-30K', description: '负责移动端H5页面开发与性能优化', requirements: '精通Vue/React，有移动端开发经验' },
  { id: 19, name: 'Web前端架构师', area: '杭州市', company: '某知名科技集团', salary: '40K-60K', description: '负责前端架构体系设计与技术标准制定', requirements: '精通前端全栈技术，8年以上前端开发经验' },
  { id: 20, name: 'Spring Boot开发工程师', area: '上海市', company: '某企业服务公司', salary: '22K-35K', description: '负责基于Spring Boot的企业级应用开发', requirements: '精通Spring Boot/MyBatis/MySQL，2年以上经验' },
  { id: 21, name: 'Vue前端开发', area: '上海市', company: '某互联网科技', salary: '20K-35K', description: '负责Web前端开发与组件化建设', requirements: '精通Vue3/TypeScript，3年前端经验' },
  { id: 22, name: 'React开发工程师', area: '杭州市', company: '某电商平台', salary: '22K-38K', description: '负责React技术栈前端开发', requirements: '精通React/Hooks，3年以上经验' },
  { id: 23, name: 'Node.js后端开发', area: '深圳市', company: '某科技公司', salary: '25K-40K', description: '负责Node.js后端服务开发', requirements: '精通Node.js/Express/MongoDB' },
  { id: 24, name: 'Python开发工程师', area: '北京市', company: '某AI公司', salary: '28K-45K', description: '负责Python后端与AI服务开发', requirements: '精通Python/FastAPI/PostgreSQL' },
  { id: 25, name: 'Go语言开发', area: '成都市', company: '某云厂商', salary: '25K-42K', description: '负责Go语言微服务开发', requirements: '精通Go/Gin/微服务架构' },
  { id: 26, name: '测试开发工程师', area: '上海市', company: '某金融科技', salary: '20K-35K', description: '负责自动化测试框架开发', requirements: '精通Python/Java/Selenium/性能测试' },
  { id: 27, name: '数据仓库工程师', area: '杭州市', company: '某大数据公司', salary: '28K-45K', description: '负责数据仓库建设与ETL开发', requirements: '精通SQL/Hive/Spark/数据建模' },
  { id: 28, name: '数据开发工程师', area: '深圳市', company: '某互联网集团', salary: '25K-42K', description: '负责大数据处理平台开发', requirements: '精通Flink/Spark/Kafka/Hadoop' },
  { id: 29, name: 'BI工程师', area: '北京市', company: '某企业服务', salary: '22K-36K', description: '负责BI报表与数据可视化开发', requirements: '精通Tableau/PowerBI/SQL' },
  { id: 30, name: '数据分析经理', area: '上海市', company: '某电商平台', salary: '30K-50K', description: '带领数据分析团队驱动业务决策', requirements: '精通数据分析/SQL/Python，5年以上经验' },
  { id: 31, name: 'AI产品经理', area: '深圳市', company: '某AI独角兽', salary: '30K-55K', description: '负责AI产品规划与设计', requirements: '熟悉AI技术栈，3年以上产品经验' },
  { id: 32, name: '数据产品专家', area: '杭州市', company: '某数据中台', salary: '35K-55K', description: '负责数据产品体系规划建设', requirements: '精通数据产品设计，5年以上经验' },
  { id: 33, name: '增长产品经理', area: '北京市', company: '某互联网大厂', salary: '28K-50K', description: '负责用户增长策略与产品迭代', requirements: '精通增长方法论，3年以上产品经验' },
  { id: 34, name: '高级UI设计师', area: '上海市', company: '某设计咨询', salary: '25K-40K', description: '负责产品UI设计与设计系统建设', requirements: '精通Figma/Sketch，5年设计经验' },
  { id: 35, name: 'UX交互设计师', area: '杭州市', company: '某用户体验公司', salary: '22K-38K', description: '负责产品交互设计与用户研究', requirements: '精通交互设计工具，3年以上经验' },
  { id: 36, name: '品牌视觉设计师', area: '深圳市', company: '某品牌公司', salary: '20K-35K', description: '负责品牌视觉体系与创意设计', requirements: '精通PS/AI，有品牌设计案例' },
  { id: 37, name: '前端架构师', area: '北京市', company: '某头部科技', salary: '45K-65K', description: '负责前端技术架构与基础设施建设', requirements: '精通前端全栈，8年以上经验' },
  { id: 38, name: '后端架构师', area: '上海市', company: '某互联网集团', salary: '50K-70K', description: '负责后端技术架构与核心系统设计', requirements: '精通分布式架构，8年以上经验' },
  { id: 39, name: '云原生架构师', area: '杭州市', company: '某云服务商', salary: '45K-65K', description: '负责云原生技术架构设计与落地', requirements: '精通K8s/云原生，5年以上经验' },
  { id: 40, name: '安全架构师', area: '深圳市', company: '某安全公司', salary: '48K-68K', description: '负责安全体系架构设计', requirements: '精通安全攻防/合规，8年以上经验' },
  { id: 41, name: '算法工程师(推荐)', area: '北京市', company: '某推荐平台', salary: '35K-60K', description: '负责推荐算法研发与优化', requirements: '精通机器学习/推荐系统，3年以上经验' },
  { id: 42, name: 'NLP算法工程师', area: '上海市', company: '某AI实验室', salary: '38K-65K', description: '负责自然语言处理算法研发', requirements: '精通NLP/大模型/pytorch，3年以上经验' },
  { id: 43, name: '计算机视觉工程师', area: '杭州市', company: '某视觉公司', salary: '35K-60K', description: '负责计算机视觉算法研发与落地', requirements: '精通CV/深度学习，3年以上经验' },
  { id: 44, name: '大模型应用开发', area: '深圳市', company: '某大模型公司', salary: '40K-70K', description: '负责大模型应用与Agent开发', requirements: '精通LLM应用/Prompt/RAG，2年以上经验' },
  { id: 45, name: 'AI训练师', area: '北京市', company: '某数据服务', salary: '20K-35K', description: '负责AI模型训练与数据标注管理', requirements: '了解机器学习，有数据管理经验' },
  { id: 46, name: 'DevOps工程师', area: '上海市', company: '某云计算公司', salary: '25K-42K', description: '负责CI/CD流水线与运维自动化', requirements: '精通Jenkins/Docker/K8s，3年以上经验' },
  { id: 47, name: 'SRE工程师', area: '杭州市', company: '某互联网平台', salary: '30K-48K', description: '负责系统可靠性保障与运维', requirements: '精通Linux/监控/容灾，5年以上经验' },
  { id: 48, name: '项目经理(PMO)', area: '北京市', company: '某大型集团', salary: '22K-38K', description: '负责项目全生命周期管理与交付', requirements: '精通项目管理/PMP，5年以上经验' },
  { id: 49, name: '技术总监', area: '上海市', company: '某中型科技', salary: '50K-80K', description: '负责技术团队管理与技术战略', requirements: '8年以上开发经验，3年以上团队管理' },
  { id: 50, name: 'CTO/技术合伙人', area: '深圳市', company: '某创业公司', salary: '60K-100K', description: '负责公司技术战略与团队建设', requirements: '10年以上技术经验，有创业经历优先' },
  { id: 51, name: '高级产品经理(B端)', area: '杭州市', company: '某企业服务', salary: '28K-48K', description: '负责B端产品规划与商业化', requirements: '精通B端产品设计，5年以上经验' },
  { id: 52, name: '产品运营经理', area: '上海市', company: '某社交平台', salary: '22K-38K', description: '负责产品运营策略与用户增长', requirements: '精通数据分析，3年以上运营经验' },
  { id: 53, name: '用户增长专家', area: '北京市', company: '某移动互联网', salary: '25K-45K', description: '负责用户增长体系搭建与执行', requirements: '精通增长策略/渠道/A/B测试' },
  { id: 54, name: '全栈工程师(MERN)', area: '深圳市', company: '某出海企业', salary: '28K-45K', description: '负责MERN全栈开发', requirements: '精通Mongo/Express/React/Node' },
  { id: 55, name: 'Java高级开发', area: '成都市', company: '某金融公司', salary: '25K-42K', description: '负责Java核心业务系统开发', requirements: '精通Java/Spring Cloud/MySQL，5年以上经验' },
  { id: 56, name: '嵌入式开发工程师', area: '深圳市', company: '某硬件公司', salary: '22K-38K', description: '负责嵌入式系统开发与驱动移植', requirements: '精通C/C++/RTOS/Linux驱动' },
  { id: 57, name: '移动端Flutter开发', area: '上海市', company: '某移动应用', salary: '22K-38K', description: '负责Flutter跨平台移动开发', requirements: '精通Flutter/Dart，2年以上经验' },
  { id: 58, name: 'Android开发工程师', area: '北京市', company: '某应用商店', salary: '22K-38K', description: '负责Android客户端开发', requirements: '精通Android/Kotlin，3年以上经验' },
  { id: 59, name: 'iOS开发工程师', area: '杭州市', company: '某数字娱乐', salary: '22K-38K', description: '负责iOS客户端开发', requirements: '精通Swift/OC，3年以上经验' },
  { id: 60, name: '区块链开发工程师', area: '上海市', company: '某Web3公司', salary: '30K-55K', description: '负责区块链应用与智能合约开发', requirements: '精通Solidity/Web3，2年以上经验' },
  { id: 61, name: 'AI Agent工程师', area: '上海市', company: '某AI初创', salary: '35K-60K', description: '负责AI Agent系统设计与开发', requirements: '精通LLM/Agent框架/Python' },
  { id: 62, name: '大模型应用开发', area: '上海市', company: '某AI公司', salary: '40K-70K', description: '负责大模型应用开发与调优', requirements: '精通LLM/RAG/Prompt' },
  { id: 63, name: 'AI产品专家', area: '北京市', company: '某AI独角兽', salary: '35K-55K', description: '负责AI产品规划与商业化', requirements: '熟悉AI产品生态，5年以上经验' },
  { id: 64, name: '前端开发主管', area: '上海市', company: '某科技集团', salary: '35K-55K', description: '负责前端团队管理与架构', requirements: '精通前端技术栈，7年以上经验' },
  { id: 65, name: '高级前端工程师', area: '杭州市', company: '某互联网公司', salary: '28K-45K', description: '负责核心产品前端开发', requirements: '精通Vue/React，5年以上经验' },
  { id: 66, name: '中高级前端开发', area: '深圳市', company: '某科技公司', salary: '22K-38K', description: '负责Web前端开发与优化', requirements: '精通JavaScript/TypeScript，3年以上经验' },
  { id: 67, name: 'Java架构师', area: '上海市', company: '某大型互联网', salary: '48K-70K', description: '负责Java技术架构设计', requirements: '精通Java/Spring Cloud，8年以上经验' },
  { id: 68, name: 'Java后端开发', area: '杭州市', company: '某电商公司', salary: '22K-36K', description: '负责Java后端业务开发', requirements: '精通Java/Spring Boot/MySQL，2年以上经验' },
  { id: 69, name: 'Java开发主管', area: '北京市', company: '某金融科技', salary: '40K-60K', description: '负责Java开发团队管理', requirements: '精通Java/分布式，6年以上经验' },
  { id: 70, name: '资深Java工程师', area: '深圳市', company: '某互联网集团', salary: '32K-50K', description: '负责核心系统Java开发', requirements: '精通Java/微服务，5年以上经验' },
  { id: 71, name: '后端开发(Java方向)', area: '成都市', company: '某科技公司', salary: '18K-30K', description: '负责Java后端开发工作', requirements: '精通Java/Spring，1年以上经验' },
  { id: 72, name: '数据分析主管', area: '上海市', company: '某数据公司', salary: '30K-48K', description: '负责数据分析团队管理', requirements: '精通数据分析/团队管理，6年以上经验' },
  { id: 73, name: '高级数据分析师', area: '北京市', company: '某咨询公司', salary: '25K-42K', description: '负责复杂数据分析项目', requirements: '精通SQL/Python/统计学，5年以上经验' },
  { id: 74, name: '数据挖掘工程师', area: '杭州市', company: '某大数据公司', salary: '28K-45K', description: '负责数据挖掘模型研发', requirements: '精通机器学习/数据挖掘，3年以上经验' },
  { id: 75, name: '资深运营经理', area: '上海市', company: '某内容平台', salary: '25K-42K', description: '负责运营团队管理与策略', requirements: '精通用户运营/内容运营，6年以上经验' },
  { id: 76, name: '用户运营主管', area: '北京市', company: '某社交平台', salary: '22K-38K', description: '负责用户运营策略制定', requirements: '精通用户增长/活动策划，5年以上经验' },
  { id: 77, name: '社区运营专员', area: '杭州市', company: '某社区平台', salary: '14K-22K', description: '负责社区日常运营管理', requirements: '1年以上社区运营经验' },
  { id: 78, name: 'UI设计主管', area: '上海市', company: '某设计公司', salary: '28K-45K', description: '负责UI设计团队管理', requirements: '精通UI设计/团队管理，6年以上经验' },
  { id: 79, name: '高级UI/UX设计师', area: '北京市', company: '某产品公司', salary: '25K-40K', description: '负责产品UI/UX设计', requirements: '精通Figma/Sketch/交互设计，5年以上经验' },
  { id: 80, name: '视觉设计师', area: '深圳市', company: '某品牌公司', salary: '18K-30K', description: '负责品牌视觉与创意设计', requirements: '精通PS/AI/品牌设计，2年以上经验' },
  { id: 81, name: 'UI设计专家', area: '成都市', company: '某互联网平台', salary: '20K-35K', description: '负责核心产品UI设计与规范制定', requirements: '精通UI设计/设计规范，4年以上经验' },
  { id: 82, name: 'UI/UX设计师', area: '南京市', company: '某软件公司', salary: '18K-30K', description: '负责Web端和移动端UI/UX设计', requirements: '精通Sketch/Figma/原型设计，3年以上经验' },
  { id: 83, name: '资深UI设计师', area: '杭州市', company: '某科技集团', salary: '25K-40K', description: '负责B端产品UI设计与组件库建设', requirements: '精通设计系统/组件化/交互规范，5年以上经验' },
  { id: 84, name: 'UI视觉设计师', area: '上海市', company: '某文化传媒', salary: '16K-28K', description: '负责产品视觉设计与品牌形象', requirements: '精通VI设计/插画/C4D，2年以上经验' },
  { id: 85, name: '产品UI设计师', area: '北京市', company: '某移动互联网', salary: '20K-32K', description: '负责移动端产品UI设计与迭代', requirements: '精通移动端设计规范/动效/切图，3年以上经验' },
  { id: 86, name: 'AI算法工程师', area: '上海市', company: '某AI科技公司', salary: '38K-65K', description: '负责AI算法研发与模型优化', requirements: '精通深度学习/CV/NLP，3年以上算法经验' },
  { id: 87, name: 'AI应用工程师', area: '北京市', company: '某人工智能平台', salary: '35K-55K', description: '负责AI应用落地与系统集成', requirements: '精通AI框架/模型部署/API开发，3年以上经验' },
  { id: 88, name: 'AI Agent开发工程师', area: '杭州市', company: '某智能体公司', salary: '35K-60K', description: '负责AI Agent系统设计与开发', requirements: '精通LangChain/AutoGPT/Prompt Engineering，2年以上经验' },
  { id: 89, name: 'AI Agent算法工程师', area: '深圳市', company: '某AI创业公司', salary: '40K-65K', description: '负责多智能体系统算法研发', requirements: '精通强化学习/多Agent系统/大模型，3年以上经验' },
  { id: 90, name: 'AI Agent产品专家', area: '上海市', company: '某大模型公司', salary: '35K-60K', description: '负责AI Agent产品规划与设计', requirements: '精通AI产品设计/Agent框架/用户研究，4年以上经验' },
  { id: 91, name: 'AI Agent部署工程师', area: '北京市', company: '某云服务商', salary: '30K-50K', description: '负责AI Agent系统部署与运维', requirements: '精通K8s/云原生/CI/CD/Agent部署，2年以上经验' },
  { id: 92, name: 'AI Agent测试工程师', area: '杭州市', company: '某AI平台', salary: '25K-40K', description: '负责AI Agent系统功能与性能测试', requirements: '精通自动化测试/性能测试/AI测试，2年以上经验' },
  { id: 93, name: 'AI Agent架构师', area: '深圳市', company: '某科技巨头', salary: '45K-70K', description: '负责AI Agent整体架构设计', requirements: '精通分布式系统/大规模Agent架构/微服务，5年以上经验' },
  { id: 94, name: '前端架构专家', area: '北京市', company: '某头部互联网', salary: '45K-65K', description: '负责前端架构设计与技术规划', requirements: '精通前端架构/工程化/性能优化，7年以上经验' },
  { id: 95, name: '前端技术经理', area: '上海市', company: '某科技集团', salary: '40K-60K', description: '负责前端团队管理与技术决策', requirements: '精通前端技术栈/团队管理/架构设计，6年以上经验' },
  { id: 96, name: '资深前端架构师', area: '杭州市', company: '某电商平台', salary: '42K-62K', description: '负责前端基础设施与架构升级', requirements: '精通微前端/低代码/性能优化，6年以上经验' },
  { id: 97, name: '大模型训练工程师', area: '上海市', company: '某AI实验室', salary: '45K-75K', description: '负责大模型训练与优化', requirements: '精通大模型训练/分布式训练/模型压缩，3年以上经验' },
  { id: 98, name: '大模型推理工程师', area: '北京市', company: '某大模型公司', salary: '42K-68K', description: '负责大模型推理优化与部署', requirements: '精通模型推理/GPU优化/vLLM/TensorRT，2年以上经验' },
  { id: 99, name: '大模型应用架构师', area: '深圳市', company: '某AI平台', salary: '48K-78K', description: '负责大模型应用系统架构设计', requirements: '精通大模型应用/Agent/RAG/系统架构，5年以上经验' },
  { id: 100, name: '大模型产品经理', area: '杭州市', company: '某AI公司', salary: '32K-55K', description: '负责大模型产品规划与商业化', requirements: '精通AI产品/大模型应用/商业化，3年以上产品经验' },
  { id: 101, name: '大模型数据工程师', area: '上海市', company: '某数据科技', salary: '30K-50K', description: '负责大模型训练数据处理与管线', requirements: '精通数据处理/数据清洗/分布式存储，2年以上经验' },
  { id: 102, name: '大模型安全工程师', area: '北京市', company: '某安全公司', salary: '38K-60K', description: '负责大模型安全评估与防护', requirements: '精通AI安全/红队测试/对抗攻击，2年以上经验' },
  { id: 103, name: '大模型评测工程师', area: '杭州市', company: '某评测平台', salary: '28K-45K', description: '负责大模型能力评测与基准测试', requirements: '精通评测方法/数据分析/自动化测试，1年以上经验' },
  { id: 104, name: 'AI产品负责人', area: '北京市', company: '某AI独角兽', salary: '40K-65K', description: '负责AI产品线整体规划与策略', requirements: '精通AI产品/团队管理/商业分析，6年以上经验' },
  { id: 105, name: 'AI产品运营', area: '上海市', company: '某人工智能平台', salary: '22K-38K', description: '负责AI产品运营策略与增长', requirements: '精通用户增长/数据运营/AI产品，3年以上经验' },
  { id: 106, name: 'AI产品设计', area: '深圳市', company: '某科技公司', salary: '25K-42K', description: '负责AI产品交互与体验设计', requirements: '精通交互设计/用户体验/AI产品，3年以上经验' },
  { id: 107, name: 'Java高级架构师', area: '杭州市', company: '某大型互联网', salary: '45K-65K', description: '负责Java技术架构规划与演进', requirements: '精通Java生态/分布式架构/高并发，8年以上经验' },
  { id: 108, name: 'Java资深开发', area: '上海市', company: '某金融科技', salary: '35K-55K', description: '负责核心业务系统Java开发', requirements: '精通Spring Cloud/微服务/MySQL，5年以上经验' },
  { id: 109, name: 'Java开发专家', area: '北京市', company: '某电商集团', salary: '38K-58K', description: '负责高性能Java中间件开发', requirements: '精通JVM/中间件/高可用架构，6年以上经验' },
  { id: 110, name: 'Java技术主管', area: '深圳市', company: '某互联网平台', salary: '42K-60K', description: '负责Java研发团队与技术管理', requirements: '精通Java技术栈/团队管理/项目管理，7年以上经验' },
  { id: 111, name: 'Java后端架构师', area: '成都市', company: '某云服务商', salary: '40K-60K', description: '负责Java后端架构设计与演进', requirements: '精通后端架构/云原生/分布式系统，7年以上经验' },
  { id: 112, name: '高级数据产品经理', area: '深圳市', company: '某数据科技', salary: '30K-48K', description: '负责数据产品体系规划与建设', requirements: '精通数据产品/指标体系建设，5年以上产品经验' },
  { id: 113, name: '数据运营经理', area: '上海市', company: '某内容平台', salary: '25K-42K', description: '负责数据驱动运营策略优化', requirements: '精通数据分析/用户运营/A/B测试，4年以上经验' },
  { id: 114, name: '数据分析专家', area: '杭州市', company: '某数据服务公司', salary: '28K-48K', description: '负责复杂业务数据分析与洞察', requirements: '精通统计分析/Python/机器学习，5年以上经验' },
  { id: 115, name: '高级运营专员', area: '深圳市', company: '某互联网平台', salary: '16K-26K', description: '负责平台日常运营活动策划', requirements: '精通活动运营/文案策划/数据分析，2年以上经验' },
  { id: 116, name: '数据产品经理', area: '上海市', company: '某数据中台', salary: '28K-48K', description: '负责数据产品规划与指标体系设计', requirements: '精通数据产品/指标体系/A/B测试，4年以上经验' },
  { id: 117, name: '资深产品经理', area: '深圳市', company: '某互联网大厂', salary: '32K-55K', description: '负责核心业务产品规划与迭代', requirements: '精通产品设计/用户研究/数据分析，6年以上经验' },
  { id: 118, name: 'AI产品专家', area: '北京市', company: '某AI独角兽', salary: '35K-55K', description: '负责AI产品规划与商业化', requirements: '精通AI技术/产品设计/商业分析，5年以上经验' },
  { id: 119, name: 'UI动效设计师', area: '杭州市', company: '某游戏公司', salary: '22K-38K', description: '负责产品动效设计与交互动画', requirements: '精通动效设计/AE/Lottie，3年以上经验' },
  { id: 120, name: 'B端UI设计师', area: '成都市', company: '某企业服务', salary: '18K-30K', description: '负责B端产品UI设计与规范', requirements: '精通B端设计/组件库/Ant Design，3年以上经验' },
  { id: 121, name: '数据分析总监', area: '上海市', company: '某大型集团', salary: '45K-70K', description: '负责数据团队管理与分析策略', requirements: '精通数据分析/团队管理/数据治理，8年以上经验' },
  { id: 122, name: '数据策略分析师', area: '北京市', company: '某咨询公司', salary: '22K-38K', description: '负责数据驱动业务策略分析', requirements: '精通SQL/Python/数据建模，3年以上经验' },
  { id: 123, name: 'AI Agent语义理解工程师', area: '上海市', company: '某AI研究院', salary: '38K-60K', description: '负责AI Agent语义理解与对话系统', requirements: '精通NLP/语义理解/对话系统，3年以上经验' },
  { id: 124, name: 'UI设计专家', area: '广州市', company: '某数字科技', salary: '22K-36K', description: '负责全链路UI设计与设计规范', requirements: '精通UI设计/设计系统/品牌设计，5年以上经验' },
  { id: 125, name: '数据分析工程师', area: '南京市', company: '某金融科技', salary: '22K-38K', description: '负责业务数据分析与报表开发', requirements: '精通SQL/Python/数据可视化，2年以上经验' },
  { id: 126, name: '高级数据分析专家', area: '上海市', company: '某咨询集团', salary: '32K-50K', description: '负责数据建模与商业分析', requirements: '精通数据建模/统计学习/商业分析，6年以上经验' }
]

// deprecated: 由后端 /api/resume/tasks 提供真实数据
export const mockParsedResumes = [
  { id: 1, fileName: '张三_前端开发工程师.pdf', name: '张三', position: '前端开发工程师', fileSize: '1.2MB', completeTime: '2026-07-27 10:32' },
  { id: 2, fileName: '李四_Java工程师.docx', name: '李四', position: 'Java工程师', fileSize: '0.8MB', completeTime: '2026-07-27 10:30' },
  { id: 3, fileName: '王五_产品经理.pdf', name: '王五', position: '产品经理', fileSize: '1.5MB', completeTime: '2026-07-27 10:28' },
  { id: 4, fileName: '赵六_数据分析师.pdf', name: '赵六', position: '数据分析师', fileSize: '0.9MB', completeTime: '2026-07-27 10:25' },
  { id: 5, fileName: '陈七_UI设计师.doc', name: '陈七', position: 'UI设计师', fileSize: '2.1MB', completeTime: '2026-07-27 10:22' },
  { id: 6, fileName: '孙八_算法工程师.pdf', name: '孙八', position: '算法工程师', fileSize: '1.8MB', completeTime: '2026-07-27 10:18' },
  { id: 7, fileName: '周九_产品运营.docx', name: '周九', position: '产品运营', fileSize: '1.1MB', completeTime: '2026-07-27 10:15' },
  { id: 8, fileName: '吴十_测试工程师.pdf', name: '吴十', position: '测试工程师', fileSize: '0.7MB', completeTime: '2026-07-27 10:10' }
]

export const talentList = [
  { id: 1, name: '张三', skills: 'Vue3, TypeScript, React', targetSalary: '25K-35K', matchRate: 92, role: 'candidate' },
  { id: 2, name: '李四', skills: 'Java, Spring Boot, MySQL', targetSalary: '30K-40K', matchRate: 88, role: 'candidate' },
  { id: 3, name: '王五', skills: '产品设计, Axure, 数据分析', targetSalary: '20K-30K', matchRate: 85, role: 'candidate' },
  { id: 4, name: '赵六', skills: 'Figma, Sketch, 设计系统', targetSalary: '18K-28K', matchRate: 78, role: 'candidate' },
  { id: 5, name: '孙七', skills: 'Python, SQL, Tableau', targetSalary: '22K-35K', matchRate: 90, role: 'candidate' },
  { id: 6, name: '周八', skills: '运营策略, 数据分析, 用户增长', targetSalary: '15K-22K', matchRate: 72, role: 'candidate' }
]

export const matchDetail = {
  overallMatch: 87,
  dimensions: [
    { name: '技能匹配', value: 92 },
    { name: '经验匹配', value: 85 },
    { name: '教育匹配', value: 90 },
    { name: '薪资匹配', value: 78 }
  ],
  radarData: {
    categories: ['数据分析', '可视化', '工具使用', '问题解决', '沟通协作', '业务理解', '统计分析'],
    candidate: [85, 90, 88, 82, 78, 75, 80],
    position: [90, 85, 80, 85, 70, 85, 75]
  },
  advantages: ['技能匹配度高，前端技术栈全面覆盖', '项目经验丰富，有平台级产品开发经验', '学习能力强，持续关注前沿技术'],
  improvements: ['业务理解深度有待加强', '数据分析能力可进一步提升', '需要增加系统设计思维'],
  suggestions: '建议候选人进一步深化业务理解能力，同时拓展数据分析相关技能，这将有助于向更高阶的全栈或技术管理方向发展。'
}

// ===== 学习资源数据 =====
export const learningRecommendations = [
  { name: '数据分析', gap: 35, description: '提升数据处理与分析能力' },
  { name: 'SQL', gap: 28, description: '掌握数据库查询与优化' },
  { name: '数据可视化', gap: 22, description: '熟练使用可视化工具' },
  { name: '业务理解', gap: 18, description: '加深行业业务认知' }
]

export const resourceList = [
  { id: 1, name: 'Vue3高级实战课程', cover: '📺', type: '在线课程', difficulty: '进阶', duration: '20小时', learners: 12580, rating: 4.8, desc: '系统学习Vue3核心特性与企业级实战' },
  { id: 2, name: '深入理解TypeScript', cover: '📚', type: '书籍', difficulty: '中级', duration: '15小时', learners: 9800, rating: 4.7, desc: 'TypeScript类型系统深度解析' },
  { id: 3, name: '前端架构设计项目实战', cover: '🛠️', type: '实战项目', difficulty: '高级', duration: '40小时', learners: 6500, rating: 4.9, desc: '从零搭建企业级前端架构' },
  { id: 4, name: '数据可视化从入门到精通', cover: '📊', type: '在线课程', difficulty: '初级', duration: '12小时', learners: 15200, rating: 4.6, desc: 'ECharts/D3.js可视化全攻略' },
  { id: 5, name: '算法与数据结构学习路线', cover: '📋', type: '文档资料', difficulty: '中级', duration: '30小时', learners: 11200, rating: 4.5, desc: '系统化算法学习路径规划' },
  { id: 6, name: '设计模式视频教程', cover: '🎬', type: '视频教程', difficulty: '中级', duration: '18小时', learners: 7800, rating: 4.4, desc: '23种设计模式精讲与实战' },
  { id: 7, name: 'Python数据分析实战', cover: '🐍', type: '在线课程', difficulty: '初级', duration: '16小时', learners: 18800, rating: 4.8, desc: 'Pandas/NumPy数据分析全流程' },
  { id: 8, name: '系统设计面试指南', cover: '📖', type: '书籍', difficulty: '高级', duration: '25小时', learners: 8500, rating: 4.6, desc: '大厂系统设计面试深度解析' }
]

// ===== 数据源管理数据 =====
export const positionLibrary = [
  { id:1, name:'Java后端开发工程师', definition:'负责后端服务的设计、开发与维护', industry:'互联网', source:'智联招聘', updateTime:'2026-07-24' },
  { id:2, name:'高级产品经理', definition:'负责产品规划、需求分析与项目管理', industry:'互联网', source:'猎聘', updateTime:'2026-07-24' },
  { id:3, name:'前端开发工程师', definition:'负责Web前端界面开发与交互实现', industry:'科技', source:'拉勾网', updateTime:'2026-07-24' },
  { id:4, name:'数据分析师', definition:'负责业务数据分析与决策支持', industry:'金融', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:5, name:'算法研究员', definition:'负责机器学习模型的研发与优化', industry:'人工智能', source:'猎聘', updateTime:'2026-07-24' },
  { id:6, name:'前端实习生', definition:'参与前端项目开发与学习实践', industry:'科技', source:'企业官网', updateTime:'2026-07-24' },
  { id:7, name:'运维工程师', definition:'负责系统运维与基础架构保障', industry:'科技', source:'智联招聘', updateTime:'2026-07-24' },
  { id:8, name:'AI产品经理', definition:'负责AI产品规划与智能化解决方案设计', industry:'人工智能', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:9, name:'全栈开发工程师', definition:'负责前后端全链路开发与架构设计', industry:'科技', source:'拉勾网', updateTime:'2026-07-24' },
  { id:10, name:'测试开发工程师', definition:'负责自动化测试框架开发与质量保障', industry:'科技', source:'猎聘', updateTime:'2026-07-24' },
  { id:11, name:'数据仓库工程师', definition:'负责数据仓库建设与ETL开发', industry:'金融', source:'智联招聘', updateTime:'2026-07-24' },
  { id:12, name:'云计算架构师', definition:'负责云原生架构设计与技术选型', industry:'科技', source:'企业官网', updateTime:'2026-07-24' },
  { id:13, name:'安全研发工程师', definition:'负责安全产品研发与漏洞分析', industry:'安全', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:14, name:'区块链开发工程师', definition:'负责区块链底层研发与智能合约开发', industry:'金融', source:'拉勾网', updateTime:'2026-07-24' },
  { id:15, name:'物联网平台架构师', definition:'负责IoT平台架构设计与技术攻关', industry:'智能制造', source:'猎聘', updateTime:'2026-07-24' },
  { id:16, name:'推荐系统工程师', definition:'负责推荐算法研发与系统实现', industry:'互联网', source:'智联招聘', updateTime:'2026-07-24' },
  { id:17, name:'自然语言处理工程师', definition:'负责NLP模型研发与语义分析系统构建', industry:'人工智能', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:18, name:'计算机视觉工程师', definition:'负责CV算法研发与视觉识别系统', industry:'人工智能', source:'企业官网', updateTime:'2026-07-24' },
  { id:19, name:'Go后端开发工程师', definition:'负责Go语言后端微服务开发', industry:'科技', source:'拉勾网', updateTime:'2026-07-24' },
  { id:20, name:'大数据平台工程师', definition:'负责大数据平台建设与性能优化', industry:'互联网', source:'猎聘', updateTime:'2026-07-24' },
  { id:21, name:'技术总监', definition:'负责技术团队管理与技术战略规划', industry:'科技', source:'智联招聘', updateTime:'2026-07-24' },
  { id:22, name:'嵌入式开发工程师', definition:'负责嵌入式系统软件开发', industry:'硬件', source:'企业官网', updateTime:'2026-07-24' },
  { id:23, name:'数据分析实习生', definition:'参与数据分析项目与数据清洗工作', industry:'金融', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:24, name:'DevOps工程师', definition:'负责CI/CD流水线建设与运维自动化', industry:'科技', source:'拉勾网', updateTime:'2026-07-24' },
  { id:25, name:'数据库管理员', definition:'负责数据库运维、调优与高可用保障', industry:'金融', source:'猎聘', updateTime:'2026-07-24' },
  { id:26, name:'UX设计师', definition:'负责产品用户体验设计与交互原型', industry:'互联网', source:'智联招聘', updateTime:'2026-07-24' }
]

export const skillLibrary = [
  { id:1, name:'Spring Boot', description:'Spring Boot企业级应用开发框架', category:'编程语言', source:'行业标准', updateTime:'2026-07-24' },
  { id:2, name:'Axure RP', description:'产品原型设计与交互设计工具', category:'产品工具', source:'行业标准', updateTime:'2026-07-24' },
  { id:3, name:'Vue3', description:'渐进式前端开发框架', category:'编程语言', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:4, name:'Python', description:'通用高级编程语言', category:'编程语言', source:'行业标准', updateTime:'2026-07-24' },
  { id:5, name:'PyTorch', description:'深度学习框架', category:'AI技术', source:'学术论文', updateTime:'2026-07-24' },
  { id:6, name:'Docker', description:'容器化应用部署与管理', category:'运维技术', source:'企业官网', updateTime:'2026-07-24' },
  { id:7, name:'TypeScript', description:'类型安全的JavaScript超集', category:'编程语言', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:8, name:'React', description:'用于构建用户界面的前端库', category:'编程语言', source:'行业标准', updateTime:'2026-07-24' },
  { id:9, name:'Kubernetes', description:'容器编排与集群管理平台', category:'运维技术', source:'企业官网', updateTime:'2026-07-24' },
  { id:10, name:'TensorFlow', description:'开源机器学习框架', category:'AI技术', source:'学术论文', updateTime:'2026-07-24' },
  { id:11, name:'Redis', description:'高性能内存缓存数据库', category:'数据库', source:'行业标准', updateTime:'2026-07-24' },
  { id:12, name:'RabbitMQ', description:'消息队列中间件', category:'中间件', source:'行业标准', updateTime:'2026-07-24' },
  { id:13, name:'Nginx', description:'高性能Web服务器与反向代理', category:'运维技术', source:'企业官网', updateTime:'2026-07-24' },
  { id:14, name:'MongoDB', description:'NoSQL文档数据库', category:'数据库', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:15, name:'Figma', description:'在线协作UI设计工具', category:'产品工具', source:'行业标准', updateTime:'2026-07-24' },
  { id:16, name:'Flutter', description:'跨平台移动应用开发框架', category:'编程语言', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:17, name:'Spark', description:'大规模数据处理引擎', category:'AI技术', source:'学术论文', updateTime:'2026-07-24' },
  { id:18, name:'Elasticsearch', description:'分布式搜索与分析引擎', category:'数据库', source:'行业标准', updateTime:'2026-07-24' },
  { id:19, name:'Jenkins', description:'持续集成与持续交付工具', category:'运维技术', source:'企业官网', updateTime:'2026-07-24' },
  { id:20, name:'Grafana', description:'数据监控可视化平台', category:'运维技术', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:21, name:'GraphQL', description:'API查询语言与运行时', category:'编程语言', source:'GitHub招聘', updateTime:'2026-07-24' },
  { id:22, name:'Webpack', description:'前端模块打包工具', category:'编程语言', source:'行业标准', updateTime:'2026-07-24' },
  { id:23, name:'Scikit-learn', description:'Python机器学习算法库', category:'AI技术', source:'学术论文', updateTime:'2026-07-24' },
  { id:24, name:'Ansible', description:'IT自动化配置管理工具', category:'运维技术', source:'企业官网', updateTime:'2026-07-24' },
  { id:25, name:'PostgreSQL', description:'开源关系型数据库', category:'数据库', source:'行业标准', updateTime:'2026-07-24' },
  { id:26, name:'Three.js', description:'Web 3D图形渲染库', category:'编程语言', source:'GitHub招聘', updateTime:'2026-07-24' }
]

export const companyLibrary = [
  { id:1, name:'字节跳动', industry:'互联网', city:'北京', salaryRange:'30K-60K', scale:'10000人以上', source:'企业官网', updateTime:'2026-07-24' },
  { id:2, name:'腾讯科技', industry:'科技', city:'深圳', salaryRange:'30K-55K', scale:'10000人以上', source:'猎聘', updateTime:'2026-07-24' },
  { id:3, name:'阿里巴巴', industry:'电商', city:'杭州', salaryRange:'25K-50K', scale:'10000人以上', source:'智联招聘', updateTime:'2026-07-24' },
  { id:4, name:'华为技术', industry:'通信/IT', city:'深圳', salaryRange:'25K-50K', scale:'10000人以上', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:5, name:'美团', industry:'互联网', city:'北京', salaryRange:'25K-45K', scale:'10000人以上', source:'拉勾网', updateTime:'2026-07-24' },
  { id:6, name:'中科院计算所', industry:'科研', city:'北京', salaryRange:'20K-40K', scale:'1000-5000人', source:'企业官网', updateTime:'2026-07-24' },
  { id:7, name:'蚂蚁集团', industry:'金融科技', city:'杭州', salaryRange:'30K-60K', scale:'10000人以上', source:'猎聘', updateTime:'2026-07-24' },
  { id:8, name:'百度科技', industry:'科技', city:'北京', salaryRange:'25K-50K', scale:'10000人以上', source:'智联招聘', updateTime:'2026-07-24' },
  { id:9, name:'京东集团', industry:'电商', city:'北京', salaryRange:'20K-40K', scale:'10000人以上', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:10, name:'网易集团', industry:'互联网', city:'广州', salaryRange:'20K-35K', scale:'10000人以上', source:'拉勾网', updateTime:'2026-07-24' },
  { id:11, name:'快手科技', industry:'科技', city:'北京', salaryRange:'25K-50K', scale:'10000人以上', source:'企业官网', updateTime:'2026-07-24' },
  { id:12, name:'携程旅行', industry:'旅游', city:'上海', salaryRange:'20K-40K', scale:'10000人以上', source:'猎聘', updateTime:'2026-07-24' },
  { id:13, name:'哔哩哔哩', industry:'文化传媒', city:'上海', salaryRange:'20K-40K', scale:'5000-10000人', source:'智联招聘', updateTime:'2026-07-24' },
  { id:14, name:'滴滴出行', industry:'互联网', city:'北京', salaryRange:'25K-45K', scale:'10000人以上', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:15, name:'小米科技', industry:'智能硬件', city:'北京', salaryRange:'20K-40K', scale:'10000人以上', source:'拉勾网', updateTime:'2026-07-24' },
  { id:16, name:'拼多多', industry:'电商', city:'上海', salaryRange:'25K-50K', scale:'10000人以上', source:'企业官网', updateTime:'2026-07-24' },
  { id:17, name:'小红书', industry:'社交电商', city:'上海', salaryRange:'20K-40K', scale:'1000-5000人', source:'猎聘', updateTime:'2026-07-24' },
  { id:18, name:'得物', industry:'电商', city:'上海', salaryRange:'20K-35K', scale:'1000-5000人', source:'智联招聘', updateTime:'2026-07-24' },
  { id:19, name:'知乎', industry:'文化传媒', city:'北京', salaryRange:'20K-40K', scale:'1000-5000人', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:20, name:'微博', industry:'社交媒体', city:'北京', salaryRange:'20K-35K', scale:'5000-10000人', source:'拉勾网', updateTime:'2026-07-24' },
  { id:21, name:'贝壳找房', industry:'房地产', city:'北京', salaryRange:'20K-40K', scale:'10000人以上', source:'企业官网', updateTime:'2026-07-24' },
  { id:22, name:'中兴通讯', industry:'通信/IT', city:'深圳', salaryRange:'18K-35K', scale:'10000人以上', source:'猎聘', updateTime:'2026-07-24' },
  { id:23, name:'商汤科技', industry:'人工智能', city:'上海', salaryRange:'25K-50K', scale:'1000-5000人', source:'智联招聘', updateTime:'2026-07-24' },
  { id:24, name:'旷视科技', industry:'人工智能', city:'北京', salaryRange:'25K-45K', scale:'1000-5000人', source:'BOSS直聘', updateTime:'2026-07-24' },
  { id:25, name:'寒武纪科技', industry:'人工智能', city:'北京', salaryRange:'25K-50K', scale:'1000-5000人', source:'拉勾网', updateTime:'2026-07-24' },
  { id:26, name:'大疆创新', industry:'硬件', city:'深圳', salaryRange:'25K-50K', scale:'5000-10000人', source:'企业官网', updateTime:'2026-07-24' }
]

export const userList = [
  { id:1, username:'zhangsan', role:'求职者', phone:'138****5678', email:'zhangsan@email.com', company:'某科技公司', source:'自主注册', registerTime:'2026-07-01', lastLogin:'2026-07-24 09:30', status:'正常' },
  { id:2, username:'lisi', role:'HR', phone:'139****9012', email:'lisi@email.com', company:'某互联网公司', source:'HR邀请', registerTime:'2026-06-15', lastLogin:'2026-07-24 10:15', status:'正常' },
  { id:3, username:'wangwu', role:'求职者', phone:'137****3456', email:'wangwu@email.com', company:'某电商平台', source:'猎头推荐', registerTime:'2026-07-10', lastLogin:'2026-07-23 14:20', status:'正常' },
  { id:4, username:'zhaoliu', role:'求职者', phone:'136****7890', email:'zhaoliu@email.com', company:'某金融科技', source:'自主注册', registerTime:'2026-05-20', lastLogin:'2026-07-22 16:45', status:'已禁用' },
  { id:5, username:'sunqi', role:'HR', phone:'135****2345', email:'sunqi@email.com', company:'某教育集团', source:'企业导入', registerTime:'2026-07-05', lastLogin:'2026-07-24 08:00', status:'正常' },
  { id:6, username:'zhouba', role:'求职者', phone:'134****6789', email:'zhouba@email.com', company:'某医疗科技', source:'自主注册', registerTime:'2026-06-28', lastLogin:'2026-07-21 11:30', status:'正常' },
  { id:7, username:'chenyi', role:'求职者', phone:'133****1234', email:'chenyi@email.com', company:'某互联网公司', source:'猎头推荐', registerTime:'2026-07-12', lastLogin:'2026-07-24 07:15', status:'正常' },
  { id:8, username:'liuer', role:'HR', phone:'132****5678', email:'liuer@email.com', company:'某科技公司', source:'企业导入', registerTime:'2026-06-20', lastLogin:'2026-07-23 18:30', status:'正常' },
  { id:9, username:'huangshan', role:'求职者', phone:'131****9012', email:'huangshan@email.com', company:'某金融公司', source:'HR邀请', registerTime:'2026-07-08', lastLogin:'2026-07-22 10:00', status:'已禁用' },
  { id:10, username:'linyi', role:'求职者', phone:'130****3456', email:'linyi@email.com', company:'某电商公司', source:'自主注册', registerTime:'2026-07-15', lastLogin:'2026-07-24 11:20', status:'正常' },
  { id:11, username:'hesi', role:'HR', phone:'159****7890', email:'hesi@email.com', company:'某制造企业', source:'企业导入', registerTime:'2026-06-10', lastLogin:'2026-07-24 08:45', status:'正常' },
  { id:12, username:'mawu', role:'求职者', phone:'158****2345', email:'mawu@email.com', company:'某物流公司', source:'猎头推荐', registerTime:'2026-07-03', lastLogin:'2026-07-21 15:30', status:'正常' },
  { id:13, username:'liuliu', role:'求职者', phone:'157****6789', email:'liuliu@email.com', company:'某咨询公司', source:'自主注册', registerTime:'2026-05-28', lastLogin:'2026-07-20 09:10', status:'已禁用' },
  { id:14, username:'luoqi', role:'HR', phone:'156****1234', email:'luoqi@email.com', company:'某文化传媒', source:'HR邀请', registerTime:'2026-07-18', lastLogin:'2026-07-24 09:00', status:'正常' },
  { id:15, username:'xieba', role:'求职者', phone:'155****5678', email:'xieba@email.com', company:'某教育科技', source:'自主注册', registerTime:'2026-07-06', lastLogin:'2026-07-23 16:40', status:'正常' },
  { id:16, username:'caojiu', role:'求职者', phone:'154****9012', email:'caojiu@email.com', company:'某医疗健康', source:'猎头推荐', registerTime:'2026-06-25', lastLogin:'2026-07-22 14:20', status:'正常' },
  { id:17, username:'shiyi', role:'HR', phone:'153****3456', email:'shiyi@email.com', company:'某互联网大厂', source:'企业导入', registerTime:'2026-07-14', lastLogin:'2026-07-24 10:30', status:'正常' },
  { id:18, username:'faner', role:'求职者', phone:'152****7890', email:'faner@email.com', company:'某创业公司', source:'自主注册', registerTime:'2026-07-02', lastLogin:'2026-07-21 11:00', status:'正常' },
  { id:19, username:'chengshi', role:'求职者', phone:'151****2345', email:'chengshi@email.com', company:'某硬件公司', source:'HR邀请', registerTime:'2026-06-18', lastLogin:'2026-07-23 09:30', status:'已禁用' },
  { id:20, username:'weiyi', role:'HR', phone:'150****6789', email:'weiyi@email.com', company:'某人工智能公司', source:'企业导入', registerTime:'2026-07-09', lastLogin:'2026-07-24 07:50', status:'正常' },
  { id:21, username:'sunyuan', role:'求职者', phone:'186****1234', email:'sunyuan@email.com', company:'某游戏公司', source:'自主注册', registerTime:'2026-07-11', lastLogin:'2026-07-22 17:10', status:'正常' },
  { id:22, username:'hanyun', role:'求职者', phone:'185****5678', email:'hanyun@email.com', company:'某数据公司', source:'猎头推荐', registerTime:'2026-06-30', lastLogin:'2026-07-20 13:45', status:'正常' },
  { id:23, username:'wulei', role:'HR', phone:'184****9012', email:'wulei@email.com', company:'某电商集团', source:'企业导入', registerTime:'2026-07-16', lastLogin:'2026-07-24 09:20', status:'正常' },
  { id:24, username:'zhengyun', role:'求职者', phone:'183****3456', email:'zhengyun@email.com', company:'某通信公司', source:'自主注册', registerTime:'2026-05-15', lastLogin:'2026-07-19 15:00', status:'已禁用' },
  { id:25, username:'taoran', role:'求职者', phone:'182****7890', email:'taoran@email.com', company:'某云服务商', source:'HR邀请', registerTime:'2026-07-04', lastLogin:'2026-07-23 11:25', status:'正常' },
  { id:26, username:'xujie', role:'HR', phone:'181****2345', email:'xujie@email.com', company:'某安全科技', source:'企业导入', registerTime:'2026-06-22', lastLogin:'2026-07-24 08:10', status:'正常' }
]

export const collectionRecords = [
  { id: 1, source: '智联招聘', type: '岗位数据', time: '2026-07-24 08:00', status: '采集成功' },
  { id: 2, source: '猎聘', type: '岗位数据', time: '2026-07-24 07:00', status: '采集成功' },
  { id: 3, source: '企业官网', type: '公司数据', time: '2026-07-24 06:30', status: '采集成功' },
  { id: 4, source: 'BOSS直聘', type: '岗位数据', time: '2026-07-23 23:00', status: '采集成功' },
  { id: 5, source: '拉勾网', type: '岗位数据', time: '2026-07-23 22:00', status: '采集失败' },
  { id: 6, source: '学术论文', type: '技能数据', time: '2026-07-23 21:00', status: '采集成功' },
  { id: 7, source: 'GitHub', type: '技术栈数据', time: '2026-07-23 20:00', status: '采集中' },
  { id: 8, source: 'LinkedIn', type: '人才数据', time: '2026-07-23 19:00', status: '采集成功' }
]

// ===== 技术栈视图专用数据 =====
// 进阶依赖（技能↔技能）
export const techStackAdvancedDeps = [
  { source: 'skill-1', target: 'skill-10' },
  { source: 'skill-2', target: 'skill-10' },
  { source: 'skill-12', target: 'skill-13' },
  { source: 'skill-11', target: 'skill-12' },
  { source: 'skill-14', target: 'skill-15' },
  { source: 'skill-4', target: 'skill-5' },
  { source: 'skill-6', target: 'skill-21' },
  { source: 'skill-17', target: 'skill-16' },
  { source: 'skill-3', target: 'skill-14' },
  { source: 'skill-18', target: 'skill-19' }
]

// 技术栈详情面板数据
export const techStackDetailData = {
  Java: {
    name: 'Java',
    hotScore: 96,
    tags: ['热门技能', '开源生态', '企业级'],
    definition: 'Java是一种广泛使用的高级编程语言，以其"一次编写，到处运行"的理念在企业级应用开发中拥有不可替代的地位。拥有强大的生态系统和社区支持，是后端开发、大数据处理、Android应用等领域的核心技术。',
    features: ['跨平台运行', '面向对象', '自动内存管理(GC)', '丰富的类库', '强大的并发支持', '企业级稳定性'],
    type: '编程语言',
    domain: '企业应用开发 / 后端服务',
    maturity: 5,
    abilityBreakdown: {
      name: 'Java技术能力',
      children: [
        { name: '语言基础', value: 20, children: [{ name: '语法核心', value: 7 }, { name: '面向对象', value: 7 }, { name: '集合/泛型', value: 6 }] },
        { name: 'JVM生态', value: 30, children: [{ name: '内存模型', value: 12 }, { name: 'GC调优', value: 10 }, { name: '字节码', value: 8 }] },
        { name: '框架工具', value: 35, children: [{ name: 'Spring Boot', value: 15 }, { name: 'MyBatis', value: 10 }, { name: '构建工具', value: 10 }] },
        { name: '架构设计', value: 15, children: [{ name: '设计模式', value: 5 }, { name: '分布式', value: 5 }, { name: '微服务', value: 5 }] }
      ]
    },
    applicationDomains: [
      { name: '企业级应用', value: 35 },
      { name: '微服务架构', value: 25 },
      { name: '大数据处理', value: 18 },
      { name: 'Android开发', value: 12 },
      { name: '金融系统', value: 10 }
    ],
    learningPath: [
      { stage: '第一阶段', period: '1-2个月', title: 'Java基础入门', skills: ['Java语法核心', '面向对象编程', '集合框架', 'IO流'], desc: '掌握Java基本语法和面向对象编程思想' },
      { stage: '第二阶段', period: '2-3个月', title: 'Web开发实战', skills: ['Servlet/Tomcat', 'Spring Boot', 'MyBatis', 'MySQL'], desc: '能独立开发企业级Web应用' },
      { stage: '第三阶段', period: '3-4个月', title: '进阶提升', skills: ['JVM调优', '并发编程', '设计模式', 'Redis'], desc: '掌握性能优化和高并发编程技术' },
      { stage: '第四阶段', period: '4-6个月', title: '架构师之路', skills: ['微服务架构', '分布式系统', 'Docker/K8s', '系统设计'], desc: '具备系统架构设计与技术决策能力' }
    ]
  },
  Python: {
    name: 'Python',
    hotScore: 98,
    tags: ['热门技能', 'AI新技术', '开源生态'],
    definition: 'Python是一种简洁优雅的高级编程语言，凭借其清晰的语法和强大的科学计算生态，在数据科学、人工智能、Web开发等领域占据主导地位。拥有NumPy、Pandas、PyTorch等丰富的第三方库。',
    features: ['简洁易读', '动态类型', '丰富的第三方库', '科学计算生态', 'AI/ML首选', '跨平台'],
    type: '编程语言',
    domain: 'AI / 数据科学 / Web开发',
    maturity: 5,
    abilityBreakdown: {
      name: 'Python技术能力',
      children: [
        { name: '语言基础', value: 20, children: [{ name: '语法核心', value: 8 }, { name: '函数式编程', value: 6 }, { name: '模块/包', value: 6 }] },
        { name: '数据科学', value: 35, children: [{ name: 'NumPy/Pandas', value: 15 }, { name: '数据可视化', value: 10 }, { name: '统计分析', value: 10 }] },
        { name: 'AI/ML', value: 35, children: [{ name: '机器学习', value: 15 }, { name: '深度学习', value: 12 }, { name: 'NLP/CV', value: 8 }] },
        { name: '工程化', value: 10, children: [{ name: 'Web框架', value: 5 }, { name: '自动化', value: 5 }] }
      ]
    },
    applicationDomains: [
      { name: '人工智能', value: 35 },
      { name: '数据分析', value: 25 },
      { name: 'Web开发', value: 18 },
      { name: '自动化脚本', value: 12 },
      { name: '科学计算', value: 10 }
    ],
    learningPath: [
      { stage: '第一阶段', period: '1-2个月', title: 'Python基础入门', skills: ['Python语法', '数据类型', '函数与模块', '文件操作'], desc: '掌握Python基本编程能力' },
      { stage: '第二阶段', period: '2-3个月', title: '数据科学入门', skills: ['NumPy', 'Pandas', 'Matplotlib', 'Jupyter'], desc: '掌握数据处理与可视化基本技能' },
      { stage: '第三阶段', period: '3-4个月', title: '机器学习实战', skills: ['Scikit-learn', '机器学习算法', '模型评估', '特征工程'], desc: '能独立完成机器学习项目' },
      { stage: '第四阶段', period: '4-6个月', title: '深度学习进阶', skills: ['PyTorch', '深度学习', 'Transformer', '大模型应用'], desc: '掌握深度学习与大模型应用技术' }
    ]
  },
  TypeScript: {
    name: 'TypeScript',
    hotScore: 92,
    tags: ['热门技能', '开源生态'],
    definition: 'TypeScript是JavaScript的超集，引入静态类型检查，大幅提升大型项目的可维护性和开发效率。作为前端开发的主流语言，TypeScript已在企业级应用中广泛采用。',
    features: ['静态类型', '面向对象', '泛型支持', '装饰器', '工具生态丰富', '与JS完全兼容'],
    type: '编程语言',
    domain: '前端开发 / 全栈开发',
    maturity: 4,
    abilityBreakdown: {
      name: 'TypeScript技术能力',
      children: [
        { name: '类型系统', value: 35, children: [{ name: '基础类型', value: 10 }, { name: '泛型编程', value: 15 }, { name: '高级类型', value: 10 }] },
        { name: '工程化', value: 35, children: [{ name: '编译配置', value: 10 }, { name: '模块化', value: 12 }, { name: '类型声明', value: 13 }] },
        { name: '框架集成', value: 30, children: [{ name: 'React/TS', value: 12 }, { name: 'Vue/TS', value: 10 }, { name: 'Node/TS', value: 8 }] }
      ]
    },
    applicationDomains: [
      { name: '前端开发', value: 45 },
      { name: '全栈开发', value: 25 },
      { name: '工具库开发', value: 15 },
      { name: 'Node服务端', value: 15 }
    ],
    learningPath: [
      { stage: '第一阶段', period: '1-2个月', title: 'TypeScript基础', skills: ['基础类型', '接口与类', '函数类型', '枚举'], desc: '掌握TypeScript基础知识' },
      { stage: '第二阶段', period: '2-3个月', title: '进阶类型系统', skills: ['泛型', '高级类型', '装饰器', '声明文件'], desc: '掌握TypeScript类型系统' },
      { stage: '第三阶段', period: '3-4个月', title: '框架实战', skills: ['React+TS', 'Vue+TS', '状态管理', '类型安全'], desc: '在主流框架中熟练使用TS' },
      { stage: '第四阶段', period: '2-3个月', title: '工程化实践', skills: ['编译优化', 'Lint配置', '类型测试', 'Monorepo'], desc: '掌握大型项目TS工程化方案' }
    ]
  },
  SQL: {
    name: 'SQL',
    hotScore: 90,
    tags: ['热门技能', '企业级'],
    definition: '结构化查询语言(SQL)是管理和操作关系型数据库的标准语言。无论是后端开发、数据分析还是业务决策，SQL都是数据岗位不可或缺的核心技能。',
    features: ['声明式查询', '事务支持', '数据完整性', '标准统一', '高性能', '广泛应用'],
    type: '查询语言',
    domain: '数据管理 / 分析',
    maturity: 5,
    abilityBreakdown: {
      name: 'SQL技术能力',
      children: [
        { name: '查询基础', value: 30, children: [{ name: 'SELECT', value: 12 }, { name: 'JOIN', value: 10 }, { name: '子查询', value: 8 }] },
        { name: '数据操纵', value: 25, children: [{ name: 'DML', value: 10 }, { name: 'DDL', value: 8 }, { name: '事务', value: 7 }] },
        { name: '性能优化', value: 30, children: [{ name: '索引优化', value: 12 }, { name: '执行计划', value: 10 }, { name: 'SQL调优', value: 8 }] },
        { name: '高级特性', value: 15, children: [{ name: '窗口函数', value: 6 }, { name: 'CTE', value: 5 }, { name: '分区', value: 4 }] }
      ]
    },
    applicationDomains: [
      { name: '后端开发', value: 35 },
      { name: '数据分析', value: 30 },
      { name: '商业智能', value: 20 },
      { name: '数据运维', value: 15 }
    ],
    learningPath: [
      { stage: '第一阶段', period: '1个月', title: 'SQL基础入门', skills: ['SELECT查询', '条件过滤', '排序分组', '多表JOIN'], desc: '掌握SQL基本查询能力' },
      { stage: '第二阶段', period: '1-2个月', title: '进阶查询', skills: ['子查询', '聚合函数', '窗口函数', 'CTE'], desc: '掌握复杂查询与数据分析' },
      { stage: '第三阶段', period: '2-3个月', title: '性能优化', skills: ['索引优化', '执行计划', 'SQL调优', '分区设计'], desc: '掌握SQL性能分析与调优' },
      { stage: '第四阶段', period: '2-3个月', title: '数据库管理', skills: ['事务管理', '备份恢复', '高可用', '分布式SQL'], desc: '具备数据库架构设计与管理能力' }
    ]
  },
  Go: {
    name: 'Go',
    hotScore: 88,
    tags: ['热门技能', '开源生态'],
    definition: 'Go语言是Google开发的高性能编程语言，以其简洁的语法、出色的并发模型和快速的编译速度在云原生、微服务、网络编程等领域广受欢迎。',
    features: ['简洁语法', '原生并发', '快速编译', '静态类型', '跨平台', '云原生首选'],
    type: '编程语言',
    domain: '云原生 / 后端服务',
    maturity: 4,
    abilityBreakdown: {
      name: 'Go技术能力',
      children: [
        { name: '语言基础', value: 30, children: [{ name: '语法核心', value: 12 }, { name: '接口/结构体', value: 10 }, { name: '错误处理', value: 8 }] },
        { name: '并发编程', value: 35, children: [{ name: 'Goroutine', value: 15 }, { name: 'Channel', value: 12 }, { name: '并发模式', value: 8 }] },
        { name: '工程化', value: 35, children: [{ name: '网络编程', value: 12 }, { name: '微服务', value: 13 }, { name: '测试/部署', value: 10 }] }
      ]
    },
    applicationDomains: [
      { name: '云原生开发', value: 35 },
      { name: '微服务架构', value: 30 },
      { name: '网络编程', value: 20 },
      { name: 'DevOps工具', value: 15 }
    ],
    learningPath: [
      { stage: '第一阶段', period: '1-2个月', title: 'Go基础入门', skills: ['Go语法', '数据类型', '函数方法', '包管理'], desc: '掌握Go基本编程技能' },
      { stage: '第二阶段', period: '2-3个月', title: '并发编程', skills: ['Goroutine', 'Channel', '并发模式', '同步原语'], desc: '掌握Go并发编程模型' },
      { stage: '第三阶段', period: '3-4个月', title: 'Web服务开发', skills: ['HTTP服务', 'Gin框架', '数据库操作', '中间件'], desc: '能独立开发Web服务' },
      { stage: '第四阶段', period: '3-4个月', title: '云原生实践', skills: ['Docker', 'K8s部署', '微服务', 'gRPC'], desc: '掌握云原生开发与部署' }
    ]
  }
}

// ===== 岗位等级视图数据 =====
export const sameSourceJobs = [
  { source: 'job-1', target: 'job-2' },
  { source: 'job-1', target: 'job-6' },
  { source: 'job-2', target: 'job-3' },
  { source: 'job-4', target: 'job-10' },
  { source: 'job-5', target: 'job-6' },
  { source: 'job-7', target: 'job-8' }
]

export const levelDetailData = {
  'level-1': {
    id: 'level-1', name: '初级工程师',
    experience: '0-2年', stage: '基础执行期', heat: 85,
    description: '基础入门级别，掌握核心基础技能与工具使用，能够在指导下独立完成常规开发任务。',
    coreSkills: ['Java基础语法', 'Spring Boot入门', 'MySQL基础', 'Git版本控制', 'Linux基础操作'],
    industries: ['互联网中小企业', '创业公司', '信息技术服务'],
    careerPath: ['初级工程师', '中级工程师', '高级工程师', '技术专家', '架构师'],
    salaryTrend: { years: ['2022', '2023', '2024', '2025', '2026'], data: [12, 15, 18, 22, 25] }
  },
  'level-2': {
    id: 'level-2', name: '中级工程师',
    experience: '2-5年', stage: '独立贡献期', heat: 90,
    description: '独立工作级别，具备项目开发与问题解决能力，能主导模块级别的设计与实现。',
    coreSkills: ['JVM性能优化', 'Spring Cloud微服务', 'Redis缓存', '消息队列', '设计模式'],
    industries: ['互联网中大型企业', '金融科技', '电商平台'],
    careerPath: ['中级工程师', '高级工程师', '技术主管', '架构师', '技术总监'],
    salaryTrend: { years: ['2022', '2023', '2024', '2025', '2026'], data: [20, 25, 30, 36, 42] }
  },
  'level-3': {
    id: 'level-3', name: '高级工程师',
    experience: '5-8年', stage: '技术攻坚期', heat: 88,
    description: '技术骨干级别，具备系统设计与技术决策能力，能带领团队攻克技术难题。',
    coreSkills: ['分布式架构设计', '高并发系统', '系统设计', '微服务架构', '技术选型'],
    industries: ['大型互联网', '金融行业', '科技巨头', '技术驱动型企业'],
    careerPath: ['高级工程师', '资深工程师', '架构师', '技术总监', 'CTO'],
    salaryTrend: { years: ['2022', '2023', '2024', '2025', '2026'], data: [35, 42, 50, 58, 65] }
  },
  'level-4': {
    id: 'level-4', name: '资深工程师',
    experience: '8年以上', stage: '架构决策期', heat: 82,
    description: '专家级别，具备架构设计与团队技术领导力，能制定技术战略和团队发展方向。',
    coreSkills: ['系统架构设计', '技术战略规划', '创新能力', '组织影响力', '行业洞察'],
    industries: ['头部互联网', '技术驱动型企业', '前沿科技公司'],
    careerPath: ['资深工程师', '架构师', '技术总监', 'CTO', '技术合伙人'],
    salaryTrend: { years: ['2022', '2023', '2024', '2025', '2026'], data: [50, 58, 68, 78, 88] }
  }
}

// ============================================================
//  岗位演化分析数据生成器
// ============================================================

// 源岗位池（10 个基础岗位，按 ID 哈希选择）
const EVO_SOURCE_POOL = [
  { name: '软件工程师', skills: ['· 编程基础', '· 系统设计', '· 算法与数据结构'] },
  { name: '数据分析师', skills: ['· 数据采集', '· 统计分析', '· 数据可视化'] },
  { name: '产品经理',     skills: ['· 需求分析', '· 产品规划', '· 用户研究'] },
  { name: '测试工程师',   skills: ['· 测试策略', '· 质量保障', '· 自动化测试'] },
  { name: '算法工程师',   skills: ['· 机器学习', '· 深度学习', '· 模型优化'] },
  { name: '硬件工程师',   skills: ['· 电路设计', '· 嵌入式开发', '· 硬件测试'] },
  { name: '运营专员',     skills: ['· 内容运营', '· 活动策划', '· 用户运营'] },
  { name: '安全工程师',   skills: ['· 安全架构', '· 密码学', '· 威胁建模'] },
  { name: '架构师',       skills: ['· 系统架构', '· 技术选型', '· 方案设计'] },
  { name: '设计师',       skills: ['· 视觉设计', '· 交互设计', '· 用户体验'] },
]

// 12 岗位基本配置（文本内容 + 源岗位映射 + 演化参数）
const EVO_PROFILES = {
  'AI Agent工程师': {
    brief: '负责基于大语言模型构建智能代理系统的专业技术人员，是AI时代最具发展潜力的新兴岗位之一。',
    responsibilitiesList: ['设计并开发AI Agent核心系统', '构建Agent感知-决策-执行闭环', '优化Prompt Engineering策略', '开发多智能体协作框架', '保障Agent安全性与可控性'],
    coreSkills: ['Python', 'LLM', 'Prompt Engineering', 'RAG', 'Agent框架'],
    plusSkills: ['LangChain', '多智能体', '模型微调', '工具调用'],
    industries: ['科技', '金融', '医疗'],
    stats: { evolutionYears: 2.8, startDate: '2023.01', endDate: '2026.07', historyData: 128456, abilityStages: 15, keySkills: 8, completeness: '92.4%', growth: '+356%' },
    sources: [0, 1, 2, 3],
    extraSkills: ['大语言模型\n(LLM)', 'Prompt\nEngineering', 'RAG\n(检索增强)', '多智能体协作', '工作流编排'],
    capabilities: ['编程能力', '数据处理\n能力', '业务理解\n能力', 'AI技术能力', '系统设计\n能力', '协作与规划\n能力'],
    crossSrcSkills: [[0, 1, 2, 3], [0, 1, 2], [0, 1], [0, 3], [0, 2, 3]],
    finalNode: 'AI Agent\n工程师'
  },
  '智能体运营师': {
    brief: '负责智能体产品的日常运营、数据分析与用户增长，连接AI技术与商业价值的核心运营人才。',
    responsibilitiesList: ['负责智能体产品用户增长与活跃度提升', '通过数据分析驱动运营策略优化', '设计并执行智能体推广方案', '监控智能体运行质量与用户反馈', '协同技术团队优化产品体验'],
    coreSkills: ['用户运营', '数据分析', 'A/B测试', '内容运营', 'AI产品理解'],
    plusSkills: ['社群运营', '增长黑客', 'SQL', '用户画像'],
    industries: ['互联网', '电商', '金融'],
    stats: { evolutionYears: 2.5, startDate: '2023.06', endDate: '2026.07', historyData: 98650, abilityStages: 13, keySkills: 7, completeness: '89.7%', growth: '+285%' },
    sources: [2, 6, 1, 7],
    extraSkills: ['用户增长\n策略', 'AI产品\n认知', '智能体\n测评', '数据驱动\n运营'],
    capabilities: ['用户增长\n能力', '数据分析\n能力', '产品运营\n能力', 'AI应用\n能力', '渠道管理\n能力'],
    crossSrcSkills: [[2, 6], [2, 1], [6, 1, 7], [2, 6]],
    finalNode: '智能体\n运营师'
  },
  'AIGC内容工程师': {
    brief: '利用AI生成技术进行各类内容创作与优化，融合创意与技术的新型内容生产专业人才。',
    responsibilitiesList: ['利用AI工具进行文案/图片/视频等内容创作', '优化Prompt Engineering提升内容质量', '搭建AIGC内容生产流水线', '把控AI生成内容的风格一致性', '探索新的AI内容创作模式'],
    coreSkills: ['AIGC', 'Prompt Engineering', '内容创作', '图像生成', '视频制作'],
    plusSkills: ['Stable Diffusion', 'Midjourney', '剪辑', '编剧'],
    industries: ['文化传媒', '广告营销', '教育'],
    stats: { evolutionYears: 2.2, startDate: '2023.08', endDate: '2026.07', historyData: 110200, abilityStages: 12, keySkills: 6, completeness: '88.5%', growth: '+312%' },
    sources: [9, 2, 6, 1],
    extraSkills: ['AI绘图\n(MJ/SD)', 'AI视频\n生成', 'Prompt\nEngineering', '多模态\n理解'],
    capabilities: ['视觉创作\n能力', '文字创作\n能力', '视频创作\n能力', 'AI工具\n运用能力'],
    crossSrcSkills: [[9, 6], [2], [6, 9], [9, 2, 6]],
    finalNode: 'AIGC内容\n工程师'
  },
  '数据产品经理': {
    brief: '负责数据产品的规划、设计与生命周期管理，驱动企业数据化决策的复合型产品人才。',
    responsibilitiesList: ['负责数据产品线规划与路线图制定', '深入业务场景挖掘数据产品需求', '设计数据产品功能与交互方案', '协同数据/算法团队推动产品落地', '跟踪产品数据指标持续优化迭代'],
    coreSkills: ['数据分析', '产品设计', 'SQL', '数据可视化', 'A/B测试'],
    plusSkills: ['数据仓库', '用户增长', '机器学习', '数据治理'],
    industries: ['科技', '金融', '电商'],
    stats: { evolutionYears: 3.0, startDate: '2022.08', endDate: '2026.07', historyData: 154600, abilityStages: 14, keySkills: 7, completeness: '91.2%', growth: '+248%' },
    sources: [2, 1, 8, 3],
    extraSkills: ['数据可视化', 'A/B测试', '数据驱动\n思维', '指标体系'],
    capabilities: ['产品规划\n能力', '数据分\n析能力', '商业洞察\n能力', '项目管理\n能力'],
    crossSrcSkills: [[1, 2], [1, 2], [2, 1], [2, 8]],
    finalNode: '数据产品\n经理'
  },
  '工业智能训练师': {
    brief: '负责工业场景下AI模型的训练、优化与部署，连接智能制造与人工智能的关键技术人才。',
    responsibilitiesList: ['负责工业场景AI模型训练与调优', '构建工业数据采集与标注流程', '优化模型在工业边缘设备的部署性能', '协同机械与电气工程师完成智能产线集成', '持续监控模型运行质量并迭代优化'],
    coreSkills: ['机器学习', '深度学习', '工业物联', '模型训练', '数据标注'],
    plusSkills: ['边缘计算', '数字孪生', '传感器', 'PLC编程'],
    industries: ['智能制造', '工业', '能源'],
    stats: { evolutionYears: 3.2, startDate: '2022.05', endDate: '2026.07', historyData: 87500, abilityStages: 14, keySkills: 7, completeness: '87.8%', growth: '+268%' },
    sources: [4, 5, 8, 1],
    extraSkills: ['工业\n物联网', '边缘计算', '数据\n采集', '传感器\n技术'],
    capabilities: ['模型训练\n能力', '工业自动化\n能力', '工艺设计\n能力', '数据处理\n能力'],
    crossSrcSkills: [[4, 5], [5], [4, 5, 8], [1, 4]],
    finalNode: '工业智能\n训练师'
  },
  '区块链解决方案架构师': {
    brief: '设计企业级区块链解决方案架构，推动分布式账本技术在商业场景中落地应用。',
    responsibilitiesList: ['设计企业级区块链系统架构', '评估区块链平台选型与技术路线', '编写智能合约并指导开发团队', '制定区块链安全与隐私保护方案', '跟踪区块链前沿技术与行业趋势'],
    coreSkills: ['区块链', '分布式系统', '密码学', '智能合约', '共识算法'],
    plusSkills: ['Solidity', 'Hyperledger', 'DeFi', '零知识证明'],
    industries: ['金融', '供应链', '政务'],
    stats: { evolutionYears: 3.5, startDate: '2022.02', endDate: '2026.07', historyData: 65400, abilityStages: 12, keySkills: 6, completeness: '86.3%', growth: '+205%' },
    sources: [8, 7, 0, 1],
    extraSkills: ['共识算法', '智能合约', '分布式\n账本', 'token\n经济'],
    capabilities: ['系统架构\n能力', '安全防护\n能力', '分布式\n技术能力', '金融风控\n能力'],
    crossSrcSkills: [[8, 0], [7], [0, 8], [1, 8]],
    finalNode: '区块链解决\n方案架构师'
  },
  '智能硬件产品经理': {
    brief: '负责智能硬件产品的全生命周期管理，融合硬件制造与软件体验的复合型产品经理。',
    responsibilitiesList: ['负责智能硬件产品的规划与需求定义', '协调工业设计与硬件研发团队', '制定产品定价策略与上市计划', '跟踪硬件产品的用户反馈并迭代优化', '研究智能硬件行业趋势与技术发展'],
    coreSkills: ['硬件设计', '嵌入式', '产品管理', '供应链', '用户体验'],
    plusSkills: ['工业设计', '传感器', '蓝牙/WiFi', '模具制造'],
    industries: ['消费电子', '智能家居', '可穿戴'],
    stats: { evolutionYears: 3.8, startDate: '2022.01', endDate: '2026.07', historyData: 52300, abilityStages: 11, keySkills: 6, completeness: '85.6%', growth: '+192%' },
    sources: [5, 2, 9, 8],
    extraSkills: ['IoT/\n传感器', '无线\n连接', '嵌入式\n系统', '人机\n交互'],
    capabilities: ['硬件研发\n能力', '产品定义\n能力', '工业设计\n能力', '供应链\n管理能力'],
    crossSrcSkills: [[5, 9], [2], [9, 5], [5, 8]],
    finalNode: '智能硬件\n产品经理'
  },
  '数据中心能效专家': {
    brief: '负责数据中心能源效率优化与绿色计算方案设计，实现算力增长与碳排放脱钩的专业人才。',
    responsibilitiesList: ['制定数据中心能效优化策略', '设计绿色低碳数据中心解决方案', '监测与分析PUE等能效指标', '引入液冷/新能源等节能技术', '推动数据中心碳中和路线图'],
    coreSkills: ['能效管理', '数据中心', '绿色计算', '暖通空调', '电力系统'],
    plusSkills: ['液冷技术', '光伏储能', '碳排放核算', 'PUE优化'],
    industries: ['基础设施', '云计算', '能源'],
    stats: { evolutionYears: 4.0, startDate: '2021.08', endDate: '2026.07', historyData: 41200, abilityStages: 10, keySkills: 5, completeness: '84.2%', growth: '+178%' },
    sources: [5, 0, 6, 8],
    extraSkills: ['液冷\n技术', '新能源\n应用', 'PUE\n优化', '碳管理'],
    capabilities: ['暖通系统\n设计能力', '电力工程\n能力', '运维管理\n能力', '能效优化\n能力'],
    crossSrcSkills: [[5, 8], [0, 5], [0, 6], [5, 6, 8]],
    finalNode: '数据中心\n能效专家'
  },
  '隐私计算工程师': {
    brief: '负责隐私计算平台的设计、开发与部署，保障数据流通安全与隐私保护的核心技术人才。',
    responsibilitiesList: ['设计并开发隐私计算平台核心模块', '实现联邦学习/多方安全计算等算法', '优化隐私计算协议运行效率', '制定数据安全与隐私保护技术方案', '跟踪隐私计算前沿技术趋势'],
    coreSkills: ['隐私计算', '密码学', '数据安全', '联邦学习', '多方安全计算'],
    plusSkills: ['差分隐私', '同态加密', '可信执行环境', '零知识证明'],
    industries: ['金融', '医疗', '政务'],
    stats: { evolutionYears: 2.6, startDate: '2023.04', endDate: '2026.07', historyData: 37800, abilityStages: 11, keySkills: 5, completeness: '83.5%', growth: '+245%' },
    sources: [7, 4, 0, 1],
    extraSkills: ['联邦\n学习', '安全\n多方计算', '同态\n加密', '差分\n隐私'],
    capabilities: ['安全加密\n能力', '算法工程\n能力', '系统研发\n能力', '数据处理\n能力'],
    crossSrcSkills: [[7, 4], [4], [0, 7], [1]],
    finalNode: '隐私计算\n工程师'
  },
  '数字孪生架构师': {
    brief: '构建数字孪生系统架构，实现物理世界与数字世界的实时映射与智能交互。',
    responsibilitiesList: ['设计数字孪生平台整体架构', '构建物理实体高精度数字化模型', '实现实时数据采集与同步机制', '开发数字孪生可视化与仿真系统', '推动数字孪生技术在行业落地'],
    coreSkills: ['数字孪生', '3D建模', 'IoT', '仿真分析', '实时渲染'],
    plusSkills: ['Unity3D', 'WebGL', 'BIM', '点云处理'],
    industries: ['智能制造', '智慧城市', '建筑'],
    stats: { evolutionYears: 3.2, startDate: '2022.06', endDate: '2026.07', historyData: 34500, abilityStages: 11, keySkills: 6, completeness: '82.8%', growth: '+215%' },
    sources: [9, 8, 5, 0],
    extraSkills: ['3D引擎\n(Unity)', '实时\n渲染', '数字\n孪生', '仿真\n分析'],
    capabilities: ['建模与\n渲染能力', '系统架构\n能力', 'IoT数据\n能力', '可视化\n能力'],
    crossSrcSkills: [[9, 0], [8], [5, 0], [9, 0]],
    finalNode: '数字孪生\n架构师'
  },
  '量子计算应用工程师': {
    brief: '探索量子计算在行业中的应用，开发量子算法并推动量子计算与传统计算融合。',
    responsibilitiesList: ['研究量子算法在行业中的应用', '开发量子计算原型系统与应用', '与经典计算系统进行集成与对比', '优化量子电路执行效率', '跟踪量子计算硬件与软件前沿进展'],
    coreSkills: ['量子计算', '算法设计', '物理模拟', '线性代数', '量子编程'],
    plusSkills: ['Qiskit', 'Cirq', '量子纠错', '变分量子算法'],
    industries: ['科技', '金融', '医药'],
    stats: { evolutionYears: 4.5, startDate: '2021.02', endDate: '2026.07', historyData: 29800, abilityStages: 9, keySkills: 5, completeness: '78.6%', growth: '+160%' },
    sources: [4, 8, 0, 1],
    extraSkills: ['量子\n编程', '量子\n纠错', '量子\n算法', '量子\n模拟'],
    capabilities: ['算法理论\n能力', '物理基础\n能力', '工程实现\n能力', '数学分析\n能力'],
    crossSrcSkills: [[4, 8], [4], [0, 8], [1, 4]],
    finalNode: '量子计算\n应用工程师'
  },
  '脑机接口研究员': {
    brief: '研究脑机接口技术在人类与机器交互中的应用，探索神经科学与人工智能的融合创新。',
    responsibilitiesList: ['研究脑电信号采集与处理算法', '开发脑机接口应用原型系统', '优化神经信号解码准确率', '设计脑机交互实验方案', '探索BCI在不同场景下的应用潜力'],
    coreSkills: ['神经科学', '信号处理', 'AI', 'EEG', '模式识别'],
    plusSkills: ['fNIRS', '深度学习', '神经反馈', '实时系统'],
    industries: ['医疗', '科技', '教育'],
    stats: { evolutionYears: 5.0, startDate: '2020.08', endDate: '2026.07', historyData: 25600, abilityStages: 9, keySkills: 5, completeness: '76.2%', growth: '+188%' },
    sources: [4, 7, 0, 5],
    extraSkills: ['EEG\n采集', '神经\n解码', '脑机\n接口', '神经\n反馈'],
    capabilities: ['神经科学\n基础能力', '信号处理\n能力', 'AI建模\n能力', '工程实现\n能力'],
    crossSrcSkills: [[4, 7], [0, 4], [4], [5, 0]],
    finalNode: '脑机接口\n研究员'
  }
}

/**
 * 根据岗位名称获取演化分析数据
 * @param {string} positionName 岗位名称（必须与 newPositions 中的 name 一致）
 * @returns {Object|null} 演化数据，找不到返回 null
 */
export function getEvolutionData(positionName) {
  const profile = EVO_PROFILES[positionName]
  if (!profile) return null

  const { sources: srcIdxs, extraSkills, capabilities, crossSrcSkills, finalNode } = profile

  // ---- 1. 构建 subSkillMap & source 节点 ----
  const subSkillMap = {}
  const sourceNodes = srcIdxs.map((idx, i) => {
    const s = EVO_SOURCE_POOL[idx]
    const pctMap = [38.5, 28.2, 20.6, 12.7]
    const pct = ((pctMap[i] + idx * 1.5) % 28 + 10).toFixed(1) + '%'
    subSkillMap[s.name] = s.skills.join('\n')
    return { name: s.name + '\n' + pct, category: 0, depth: 0 }
  })

  // ---- 2. 构建 skill 节点 ----
  const allSkills = []
  const skillOwners = []
  srcIdxs.forEach((srcIdx, si) => {
    EVO_SOURCE_POOL[srcIdx].skills.forEach(sk => {
      allSkills.push(sk.replace(/^· /, ''))
      skillOwners.push(si)
    })
  })
  const extraStart = allSkills.length
  extraSkills.forEach(sk => {
    allSkills.push(sk)
    skillOwners.push(-1)
  })

  const skillNodes = allSkills.map(name => ({ name, category: 1, depth: 1 }))

  // ---- 3. 构建 capability 节点 ----
  const capaNodes = capabilities.map(name => ({ name, category: 2, depth: 2 }))

  // ---- 4. 构建 final 节点 ----
  const finalNodes = [{ name: finalNode, category: 3, depth: 3 }]

  // ---- 5. 构建 links ----
  const links = []

  // 5a. source → skill
  srcIdxs.forEach((srcIdx, si) => {
    const srcName = sourceNodes[si].name
    const skills = EVO_SOURCE_POOL[srcIdx].skills.map(s => s.replace(/^· /, ''))
    const baseWeight = 20 - si * 2
    skills.forEach((sk, skIdx) => {
      let cnt = 0
      for (let j = 0; j < si; j++) cnt += EVO_SOURCE_POOL[srcIdxs[j]].skills.length
      links.push({ source: srcName, target: allSkills[cnt + skIdx], value: Math.max(4, baseWeight - skIdx * 3) })
    })
  })

  // 5b. source → extra skill
  srcIdxs.forEach((srcIdx, si) => {
    const srcName = sourceNodes[si].name
    const extras = crossSrcSkills[Math.min(si, crossSrcSkills.length - 1)] || []
    extras.forEach((ei, i) => {
      const tIdx = extraStart + ei
      if (tIdx < allSkills.length) {
        links.push({ source: srcName, target: allSkills[tIdx], value: Math.max(2, 6 - i * 2) })
      }
    })
  })

  // 5c. skill → capability
  const skillsPerCapa = Math.max(1, Math.ceil(allSkills.length / capabilities.length))
  allSkills.forEach((sk, si) => {
    const ci = Math.min(Math.floor(si / skillsPerCapa), capabilities.length - 1)
    links.push({ source: sk, target: capabilities[ci], value: 10 + (si % 3) * 3 })
  })

  // 5d. capability → final
  capabilities.forEach((cap, ci) => {
    links.push({ source: cap, target: finalNode, value: 24 - ci * 3 })
  })

  return {
    name: positionName,
    brief: profile.brief,
    responsibilitiesList: profile.responsibilitiesList,
    coreSkills: profile.coreSkills,
    plusSkills: profile.plusSkills,
    industries: profile.industries,
    stats: profile.stats,
    sankeyData: { subSkillMap, nodes: [...sourceNodes, ...skillNodes, ...capaNodes, ...finalNodes], links }
  }
}

// ============================================================
//  技能演化数据生成器
// ============================================================

const COMPACT_SKILL_EVO = {
  'AI Agent工程师': [
    ['2023', 'Python:NLP:API集成:数据结构:数据库基础'],
    ['2024', 'Python:NLP:API集成:LLM应用:new:Prompt Engineering:new:数据结构:delete:数据库基础:modify'],
    ['2025', 'Python:LLM应用:Prompt Engineering:RAG:new:Agent框架:new:NLP:modify:API集成:数据库基础:delete'],
    ['2026', 'Python:LLM应用:Prompt Engineering:modify:RAG:Agent框架:多智能体协同:new:模型评测:new:NLP:API集成']
  ],
  '智能体运营师': [
    ['2023', '用户研究:内容运营:数据分析:活动策划:用户运营'],
    ['2024', '用户研究:内容运营:数据分析:活动策划:用户运营:AI产品认知:new:智能体测评:new'],
    ['2025', '用户研究:内容运营:数据分析:modify:AI产品认知:智能体测评:用户增长策略:new:A/B测试:new:活动策划:delete'],
    ['2026', '用户研究:内容运营:数据分析:AI产品认知:智能体测评:用户增长策略:A/B测试:数据驱动运营:new:用户运营:modify']
  ],
  'AIGC内容工程师': [
    ['2023', '视觉设计:文案撰写:视频剪辑:创意策划:色彩搭配'],
    ['2024', '视觉设计:文案撰写:视频剪辑:创意策划:AI绘图:new:Prompt工程:new:色彩搭配:modify'],
    ['2025', '视觉设计:文案撰写:AI绘图:Prompt工程:AI视频生成:new:多模态理解:new:视频剪辑:modify:创意策划'],
    ['2026', '视觉设计:文案撰写:AI绘图:Prompt工程:AI视频生成:多模态理解:AI工作流:new:视频剪辑:创意策划']
  ],
  '数据产品经理': [
    ['2023', '需求分析:SQL:产品规划:交互设计:项目管理'],
    ['2024', '需求分析:SQL:产品规划:交互设计:数据分析:new:数据可视化:new:项目管理:modify'],
    ['2025', '需求分析:SQL:产品规划:数据分析:数据可视化:A/B测试:new:指标体系:new:交互设计:modify:项目管理'],
    ['2026', '需求分析:SQL:产品规划:数据分析:数据可视化:A/B测试:指标体系:数据驱动决策:new:AI产品设计:new']
  ],
  '工业智能训练师': [
    ['2023', '模型开发:自动化控制:CAD设计:工艺设计:传感器基础'],
    ['2024', '模型开发:自动化控制:CAD设计:工艺设计:机器学习:new:工业物联网:new:传感器基础:modify'],
    ['2025', '模型开发:机器学习:工业物联网:边缘计算:new:数据采集:new:自动化控制:modify:CAD设计:delete'],
    ['2026', '模型开发:机器学习:工业物联网:边缘计算:数据采集:数字孪生:new:模型优化:new:自动化控制']
  ],
  '区块链解决方案架构师': [
    ['2023', '分布式系统:密码学:系统架构:技术选型:金融模型'],
    ['2024', '分布式系统:密码学:系统架构:技术选型:智能合约:new:共识算法:new:金融模型:modify'],
    ['2025', '分布式系统:密码学:系统架构:智能合约:共识算法:分布式账本:new:DeFi:new:技术选型'],
    ['2026', '分布式系统:密码学:系统架构:智能合约:共识算法:分布式账本:DeFi:零知识证明:new:token经济:new']
  ],
  '智能硬件产品经理': [
    ['2023', '硬件设计:产品管理:需求分析:供应链:用户体验'],
    ['2024', '硬件设计:产品管理:需求分析:供应链:嵌入式开发:new:IoT基础:new:用户体验:modify'],
    ['2025', '硬件设计:产品管理:嵌入式开发:IoT基础:无线连接:new:传感器技术:new:供应链:modify:需求分析'],
    ['2026', '硬件设计:产品管理:嵌入式开发:IoT基础:无线连接:传感器技术:人机交互:new:智能产品定义:new:用户体验']
  ],
  '数据中心能效专家': [
    ['2023', '暖通设计:电力系统:系统运维:能源审计:监控管理'],
    ['2024', '暖通设计:电力系统:系统运维:能源审计:监控管理:PUE优化:new:绿色计算:new'],
    ['2025', '暖通设计:电力系统:系统运维:能源审计:PUE优化:绿色计算:液冷技术:new:碳管理:new:监控管理:modify'],
    ['2026', '暖通设计:电力系统:系统运维:能源审计:PUE优化:绿色计算:液冷技术:碳管理:新能源应用:new:监控管理']
  ],
  '隐私计算工程师': [
    ['2023', '密码学:安全架构:算法设计:系统开发:数据处理'],
    ['2024', '密码学:安全架构:算法设计:系统开发:联邦学习:new:多方安全计算:new:数据处理:modify'],
    ['2025', '密码学:安全架构:算法设计:联邦学习:多方安全计算:同态加密:new:差分隐私:new:系统开发'],
    ['2026', '密码学:安全架构:联邦学习:多方安全计算:同态加密:差分隐私:可信执行环境:new:系统开发:算法设计']
  ],
  '数字孪生架构师': [
    ['2023', '3D建模:架构设计:IoT基础:Web开发:可视化基础'],
    ['2024', '3D建模:架构设计:IoT基础:Web开发:可视化基础:数字孪生:new:实时渲染:new'],
    ['2025', '3D建模:架构设计:IoT基础:数字孪生:实时渲染:仿真分析:new:数据同步:new:Web开发:modify:可视化基础:modify'],
    ['2026', '3D建模:架构设计:IoT基础:数字孪生:实时渲染:仿真分析:数据同步:Unity3D引擎:new:BIM应用:new']
  ],
  '量子计算应用工程师': [
    ['2023', '算法设计:线性代数:编程基础:数学建模:物理基础'],
    ['2024', '算法设计:线性代数:编程基础:数学建模:量子编程:new:量子算法:new:物理基础:modify'],
    ['2025', '算法设计:线性代数:编程基础:量子编程:量子算法:量子纠错:new:量子模拟:new:数学建模'],
    ['2026', '算法设计:线性代数:编程基础:量子编程:量子算法:量子纠错:量子模拟:变分算法:new:物理基础']
  ],
  '脑机接口研究员': [
    ['2023', '神经科学:信号处理:AI基础:嵌入式:认知科学'],
    ['2024', '神经科学:信号处理:AI基础:嵌入式:EEG采集:new:神经解码:new:认知科学:modify'],
    ['2025', '神经科学:信号处理:AI基础:EEG采集:神经解码:深度学习:new:脑机接口:new:嵌入式:modify'],
    ['2026', '神经科学:信号处理:EEG采集:神经解码:深度学习:脑机接口:神经反馈:new:fNIRS:new:AI基础']
  ]
}

function parseCompactSkillData(compact, positionName) {
  const timeline = []
  const skills = {}
  const STATUS = ['new', 'modify', 'delete', 'keep']
  compact.forEach(([year, skillStr]) => {
    timeline.push(year)
    const tokens = skillStr.split(':')
    const result = []
    for (let i = 0; i < tokens.length; i++) {
      const token = tokens[i].trim()
      if (!token) continue
      // 若当前 token 是状态词，则作为前一个技能的修饰
      if (STATUS.includes(token)) {
        if (result.length > 0) result[result.length - 1].status = token
        continue
      }
      // 看下一个 token 是否是状态词
      if (i + 1 < tokens.length && STATUS.includes(tokens[i + 1])) {
        result.push({ name: token, status: tokens[i + 1] })
        i++ // 跳过已被消费的状态词
      } else {
        result.push({ name: token, status: 'keep' })
      }
    }
    skills[year] = result
  })
  return { positionName, timeline, skills }
}

/**
 * 根据岗位名称获取技能演化数据
 * @param {string} positionName 岗位名称
 * @returns {Object|null}
 */
export function getSkillDataByName(positionName) {
  const compact = COMPACT_SKILL_EVO[positionName]
  if (!compact) return null
  return parseCompactSkillData(compact, positionName)
}
