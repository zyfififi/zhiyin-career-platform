/**
 * 职引模块路由面包屑映射。
 *
 * 约定：
 * - 每一项 { label, path? }：path 缺省/为 null = 不可点击的"层级标题"
 * - 末项永远是"当前页"，永不传 path
 * - 在 ZhiyinTopBar 中：可点击中间项用 router-link，末项用 span
 *
 * 业务层级为多级树，但 router 仍保持扁平兄弟结构 — 映射表承担"层级还原"。
 */

const ZHIYIN_BREADCRUMB_MAP = {
  '/zhiyin/dashboard': [
    { label: '首页' }
  ],

  // === 岗位发现与定义 ===
  '/zhiyin/position-discovery': [
    { label: '岗位发现与定义', path: null },
    { label: '新岗位发现' }
  ],
  '/zhiyin/evolution-search': [
    { label: '岗位发现与定义', path: null },
    { label: '岗位演化分析' }
  ],
  // evolution-viewer 走动态 resolver
  '/zhiyin/evolution-detail': [
    { label: '岗位发现与定义', path: null },
    { label: '新岗位发现', path: '/zhiyin/position-discovery' },
    { label: '岗位演化分析详情' }
  ],
  '/zhiyin/skill-evolution': [
    { label: '岗位发现与定义', path: null },
    { label: '岗位演化分析', path: '/zhiyin/evolution-search' },
    { label: '技能演化分析' }
  ],
  '/zhiyin/position-definition': [
    { label: '岗位发现与定义', path: null },
    { label: '岗位定义' }
  ],

  // === 岗位全景图谱 ===
  '/zhiyin/panorama-explore': [
    { label: '岗位全景图谱', path: null },
    { label: '探查分析' }
  ],
  '/zhiyin/panorama-view': [
    { label: '岗位全景图谱', path: null },
    { label: '视图切换' }
  ],
  '/zhiyin/tech-stack-view': [
    { label: '岗位全景图谱', path: null },
    { label: '视图切换', path: '/zhiyin/panorama-view' },
    { label: '技术栈视图' }
  ],

  // === 简历解析 / 人岗匹配 / 学习推荐 ===
  '/zhiyin/resume-parsing': [
    { label: '简历解析' }
  ],
  '/zhiyin/job-matching': [
    { label: '人岗匹配' }
  ],
  '/zhiyin/match-detail': [
    { label: '人岗匹配', path: '/zhiyin/job-matching' },
    { label: '匹配详情' }
  ],
  '/zhiyin/job-matching/learning-path': [
    { label: '人岗匹配', path: '/zhiyin/job-matching' },
    { label: '学习路径规划' }
  ],
  '/zhiyin/learning-recommend': [
    { label: '学习资源推荐' }
  ],

  // === 数据源管理 ===
  '/zhiyin/data-source/position': [
    { label: '数据源管理', path: null },
    { label: '岗位库' }
  ],
  '/zhiyin/data-source/skill': [
    { label: '数据源管理', path: null },
    { label: '技能库' }
  ],
  '/zhiyin/data-source/company': [
    { label: '数据源管理', path: null },
    { label: '公司库' }
  ],
  '/zhiyin/data-source/user': [
    { label: '数据源管理', path: null },
    { label: '用户管理' }
  ],
  '/zhiyin/data-source/collect': [
    { label: '数据源管理', path: null },
    { label: '数据采集' }
  ]
}

/**
 * evolution-viewer 动态解析：
 * - mode=position → 父级「新岗位发现」
 * - 其他 → 父级「岗位演化分析」
 * - 末级「岗位演化分析 · {name}」或「岗位演化分析 · 详情」
 */
function resolveEvolutionViewerBreadcrumb(route) {
  const mode = route?.query?.mode
  const name = route?.query?.name
  const trail = []
  trail.push({ label: '岗位发现与定义', path: null })
  if (mode === 'position') {
    trail.push({ label: '新岗位发现', path: '/zhiyin/position-discovery' })
  } else {
    trail.push({ label: '岗位演化分析', path: '/zhiyin/evolution-search' })
  }
  trail.push({ label: name ? `岗位演化分析 · ${name}` : '岗位演化分析 · 详情' })
  return trail
}

/**
 * 根据当前路由返回面包屑数组。
 * 返回 [{ label, path? }]，末项永不传 path。
 */
export function resolveZhiyinBreadcrumb(route) {
  if (!route) return []
  if (route.path === '/zhiyin/evolution-viewer') {
    return resolveEvolutionViewerBreadcrumb(route)
  }
  return ZHIYIN_BREADCRUMB_MAP[route.path] || []
}

// 每个 zhiyin 路由的 15 字以内副标题（用于 TopBar 第二行）
const ZHIYIN_SUBTITLE_MAP = {
  '/zhiyin/dashboard': '整体数据概览看板',
  '/zhiyin/position-discovery': '新岗位趋势发现',
  '/zhiyin/evolution-search': '岗位演化路径分析',
  '/zhiyin/evolution-detail': '单岗位演化详情',
  '/zhiyin/skill-evolution': '技能谱系演化',
  '/zhiyin/position-definition': '岗位定义与画像',
  '/zhiyin/panorama-explore': '岗位图谱探查',
  '/zhiyin/panorama-view': '多维视图切换',
  '/zhiyin/tech-stack-view': '技术栈视图',
  '/zhiyin/resume-parsing': '智能解析简历内容，提取关键信息，生成结构化报告',
  '/zhiyin/job-matching': '选择归一化岗位，再从真实招聘岗位中生成匹配报告',
  '/zhiyin/match-detail': '匹配结果详情',
  '/zhiyin/job-matching/learning-path': '基于匹配差距生成结构化学习路径，循序渐进补齐技能',
  '/zhiyin/learning-recommend': '根据岗位要求与技能差距，推荐个性化学习资源，助力能力提升',
  '/zhiyin/data-source/position': '岗位库管理',
  '/zhiyin/data-source/skill': '技能库管理',
  '/zhiyin/data-source/company': '公司库管理',
  '/zhiyin/data-source/user': '用户管理',
  '/zhiyin/data-source/collect': '数据采集任务'
}

export function resolveZhiyinSubtitle(route) {
  if (!route) return ''
  return ZHIYIN_SUBTITLE_MAP[route.path] || ''
}