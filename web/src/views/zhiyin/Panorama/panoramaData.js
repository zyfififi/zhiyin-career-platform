export const ENTITY_TYPES = {
  position: { label: '岗位', color: '#F56C2D', soft: '#FFF0E8', shape: 'circle' },
  level: { label: '岗位等级', color: '#7C3AED', soft: '#F1EAFF', shape: 'circle' },
  skill: { label: '技能', color: '#2563EB', soft: '#EAF2FF', shape: 'circle' },
  tech_stack: { label: '技术栈', color: '#DB2777', soft: '#FCE7F3', shape: 'circle' },
  industry: { label: '行业', color: '#0F766E', soft: '#E7F5F2', shape: 'circle' }
}

export const EXPLORE_ENTITY_TYPES = ['position', 'level', 'skill', 'tech_stack', 'industry']

export const RELATION_TYPES = {
  contains_level: { label: '包含', color: '#7C3AED', lineDash: null },
  understand: { label: '了解', color: '#60A5FA', lineDash: null },
  master: { label: '掌握', color: '#2563EB', lineDash: null },
  proficient: { label: '精通', color: '#1D4ED8', lineDash: null },
  stack_contains: { label: '包含', color: '#9333EA', lineDash: null },
  skill_prerequisite: { label: '进阶依赖', color: '#64748B', lineDash: [5, 4] },
  related_position: { label: '同源关联岗位', color: '#F59E0B', lineDash: [8, 5] },
  industry_position: { label: '行业适配', color: '#0F766E', lineDash: null }
}

const defineNode = (id, name, type, importance, detail = {}) => ({
  id,
  name,
  type,
  importance,
  industryId: detail.industryId || null,
  stackId: detail.stackId || null,
  ...detail
})

export const INDUSTRY_NODES = [
  defineNode('industry-ai', '人工智能', 'industry', 100),
  defineNode('industry-internet', '互联网软件', 'industry', 96),
  defineNode('industry-finance', '金融科技', 'industry', 91),
  defineNode('industry-manufacturing', '智能制造', 'industry', 93)
]

export const POSITION_NODES = [
  defineNode('position-agent', 'AI Agent工程师', 'position', 100, { industryId: 'industry-ai', shortName: 'AI Agent' }),
  defineNode('position-ml', '机器学习工程师', 'position', 96, { industryId: 'industry-ai', shortName: '机器学习' }),
  defineNode('position-java', 'Java后端工程师', 'position', 94, { industryId: 'industry-internet', shortName: 'Java后端' }),
  defineNode('position-frontend', '前端开发工程师', 'position', 92, { industryId: 'industry-internet', shortName: '前端开发' }),
  defineNode('position-data', '数据分析师', 'position', 90, { industryId: 'industry-finance', shortName: '数据分析' }),
  defineNode('position-iot', '工业物联网工程师', 'position', 88, { industryId: 'industry-manufacturing', shortName: '工业物联网' })
]

const LEVEL_STAGES = [
  { key: 'junior', label: '初级', importanceDelta: 6 },
  { key: 'middle', label: '中级', importanceDelta: 3 },
  { key: 'senior', label: '高级', importanceDelta: 0 }
]

export const LEVEL_NODES = POSITION_NODES.flatMap((position) => LEVEL_STAGES.map((stage) =>
  defineNode(
    `level-${position.id.replace('position-', '')}-${stage.key}`,
    `${position.shortName}·${stage.label}`,
    'level',
    position.importance - stage.importanceDelta,
    { positionId: position.id, stage: stage.key, stageLabel: stage.label, industryId: position.industryId }
  )
))

export const SKILL_NODES = [
  defineNode('skill-python', 'Python', 'skill', 100, { stackId: 'stack-agent' }),
  defineNode('skill-llm', '大模型应用', 'skill', 98, { stackId: 'stack-agent' }),
  defineNode('skill-agent-orchestration', '智能体编排', 'skill', 96, { stackId: 'stack-agent' }),
  defineNode('skill-prompt', '提示词工程', 'skill', 90, { stackId: 'stack-agent' }),
  defineNode('skill-java', 'Java', 'skill', 96, { stackId: 'stack-java' }),
  defineNode('skill-microservice', '微服务', 'skill', 93, { stackId: 'stack-java' }),
  defineNode('skill-distributed', '分布式系统', 'skill', 91, { stackId: 'stack-java' }),
  defineNode('skill-cloud-native', '云原生', 'skill', 89, { stackId: 'stack-java' }),
  defineNode('skill-javascript', 'JavaScript', 'skill', 95, { stackId: 'stack-frontend' }),
  defineNode('skill-vue', 'Vue', 'skill', 92, { stackId: 'stack-frontend' }),
  defineNode('skill-react', 'React', 'skill', 90, { stackId: 'stack-frontend' }),
  defineNode('skill-visualization', '数据可视化', 'skill', 88, { stackId: 'stack-frontend' }),
  defineNode('skill-sql', 'SQL', 'skill', 95, { stackId: 'stack-data' }),
  defineNode('skill-data-analysis', '数据分析', 'skill', 94, { stackId: 'stack-data' }),
  defineNode('skill-risk-model', '风险建模', 'skill', 87, { stackId: 'stack-data' }),
  defineNode('skill-machine-learning', '机器学习', 'skill', 97, { stackId: 'stack-data' }),
  defineNode('skill-industrial-protocol', '工业协议', 'skill', 84, { stackId: 'stack-industrial' })
]

export const TECH_STACK_NODES = [
  defineNode('stack-agent', '智能体应用技术栈', 'tech_stack', 100),
  defineNode('stack-java', 'Java云原生技术栈', 'tech_stack', 95),
  defineNode('stack-frontend', '前端工程技术栈', 'tech_stack', 92),
  defineNode('stack-data', '数据智能技术栈', 'tech_stack', 94)
]

export const PANORAMA_NODES = [
  ...INDUSTRY_NODES,
  ...POSITION_NODES,
  ...LEVEL_NODES,
  ...SKILL_NODES,
  ...TECH_STACK_NODES
]

const defineEdge = (id, source, target, type, detail = {}) => ({
  id,
  source,
  target,
  type,
  label: detail.label || RELATION_TYPES[type].label,
  proficiency: detail.proficiency || null,
  ...detail
})

const industryEdges = POSITION_NODES.map((position) =>
  defineEdge(`edge-${position.industryId}-${position.id}`, position.industryId, position.id, 'industry_position')
)

const positionLevelEdges = LEVEL_NODES.map((level) =>
  defineEdge(`edge-${level.positionId}-${level.id}`, level.positionId, level.id, 'contains_level')
)

const POSITION_SKILL_BLUEPRINTS = {
  'position-agent': {
    foundation: ['skill-python', 'skill-llm'],
    core: ['skill-agent-orchestration', 'skill-prompt'],
    advanced: ['skill-data-analysis']
  },
  'position-ml': {
    foundation: ['skill-python', 'skill-sql'],
    core: ['skill-machine-learning', 'skill-data-analysis'],
    advanced: ['skill-distributed']
  },
  'position-java': {
    foundation: ['skill-java', 'skill-sql'],
    core: ['skill-microservice', 'skill-distributed'],
    advanced: ['skill-cloud-native']
  },
  'position-frontend': {
    foundation: ['skill-javascript', 'skill-vue'],
    core: ['skill-react', 'skill-visualization'],
    advanced: ['skill-cloud-native']
  },
  'position-data': {
    foundation: ['skill-sql', 'skill-data-analysis'],
    core: ['skill-risk-model', 'skill-machine-learning'],
    advanced: ['skill-python']
  },
  'position-iot': {
    foundation: ['skill-industrial-protocol', 'skill-python'],
    core: ['skill-cloud-native', 'skill-data-analysis'],
    advanced: ['skill-distributed']
  }
}

const PROFICIENCY_LAYOUT = {
  junior: [
    ['foundation', 0, 'understand'],
    ['foundation', 1, 'understand']
  ],
  middle: [
    ['foundation', 0, 'master'],
    ['core', 0, 'master'],
    ['core', 1, 'understand']
  ],
  senior: [
    ['core', 0, 'proficient'],
    ['core', 1, 'master'],
    ['advanced', 0, 'proficient']
  ]
}

const levelSkillEdges = LEVEL_NODES.flatMap((level) => {
  const blueprint = POSITION_SKILL_BLUEPRINTS[level.positionId]
  return PROFICIENCY_LAYOUT[level.stage].map(([group, index, type]) => {
    const skillId = blueprint[group][index]
    return defineEdge(
      `edge-${level.id}-${skillId}-${type}`,
      level.id,
      skillId,
      type,
      { proficiency: RELATION_TYPES[type].label }
    )
  })
})

const STACK_SKILLS = {
  'stack-agent': ['skill-python', 'skill-llm', 'skill-agent-orchestration', 'skill-prompt'],
  'stack-java': ['skill-java', 'skill-microservice', 'skill-distributed', 'skill-cloud-native'],
  'stack-frontend': ['skill-javascript', 'skill-vue', 'skill-react', 'skill-visualization'],
  'stack-data': ['skill-sql', 'skill-data-analysis', 'skill-risk-model', 'skill-machine-learning']
}

const stackSkillEdges = Object.entries(STACK_SKILLS).flatMap(([stackId, skillIds]) =>
  skillIds.map((skillId) => defineEdge(`edge-${stackId}-${skillId}`, stackId, skillId, 'stack_contains'))
)

const dependencyPairs = [
  ['skill-agent-orchestration', 'skill-llm'],
  ['skill-prompt', 'skill-llm'],
  ['skill-machine-learning', 'skill-python'],
  ['skill-data-analysis', 'skill-sql'],
  ['skill-risk-model', 'skill-data-analysis'],
  ['skill-microservice', 'skill-java'],
  ['skill-distributed', 'skill-microservice'],
  ['skill-cloud-native', 'skill-distributed'],
  ['skill-vue', 'skill-javascript'],
  ['skill-react', 'skill-javascript'],
  ['skill-visualization', 'skill-javascript']
]

const skillDependencyEdges = dependencyPairs.map(([source, target]) =>
  defineEdge(`edge-${source}-${target}`, source, target, 'skill_prerequisite')
)

const relatedPositionEdges = [
  defineEdge('edge-related-agent-ml', 'position-agent', 'position-ml', 'related_position'),
  defineEdge('edge-related-java-frontend', 'position-java', 'position-frontend', 'related_position')
]

export const PANORAMA_EDGES = [
  ...industryEdges,
  ...positionLevelEdges,
  ...levelSkillEdges,
  ...stackSkillEdges,
  ...skillDependencyEdges,
  ...relatedPositionEdges
]

export const DEFAULT_EXPLORE_NODE_IDS = [
  'industry-ai',
  'industry-internet',
  'industry-finance',
  'industry-manufacturing',
  'position-agent',
  'position-java',
  'position-data',
  'level-agent-junior',
  'level-agent-middle',
  'level-agent-senior',
  'level-java-junior',
  'level-java-middle',
  'level-data-junior',
  'level-data-middle',
  'skill-python',
  'skill-llm',
  'skill-java',
  'skill-microservice',
  'skill-sql',
  'skill-data-analysis',
  'skill-machine-learning',
  'stack-agent',
  'stack-java',
  'stack-frontend',
  'stack-data'
]

export const VIEW_OPTIONS = [
  { id: 'integrated', label: '综合视图' },
  { id: 'level', label: '岗位等级视图' },
  { id: 'stack', label: '技术栈视图' },
  { id: 'industry', label: '行业视图' }
]
