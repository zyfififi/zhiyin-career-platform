// 职引模块路由 — 岗位能力图谱演化分析
import AppLayout from '@/layouts/AppLayout.vue'

const zhiyinRoutes = {
  path: '/zhiyin',
  component: AppLayout,
  children: [
    {
      path: '',
      redirect: '/zhiyin/dashboard'
    },
    {
      path: 'dashboard',
      name: 'ZhiyinDashboard',
      component: () => import('@/views/zhiyin/Dashboard/index.vue'),
      meta: { title: '首页', requiresAuth: false }
    },
    // 岗位发现与定义
    {
      path: 'position-discovery',
      name: 'ZhiyinPositionDiscovery',
      component: () => import('@/views/zhiyin/NewPositionDiscover/PositionDiscover.vue'),
      meta: { title: '新岗位发现', requiresAuth: false }
    },
    {
      path: 'evolution-search',
      name: 'ZhiyinEvolutionSearch',
      component: () => import('@/views/zhiyin/EvolutionAnalysis/search.vue'),
      meta: { title: '岗位演化分析', requiresAuth: false }
    },
    {
      path: 'evolution-viewer',
      name: 'ZhiyinEvolutionViewer',
      component: () => import('@/views/zhiyin/EvolutionAnalysis/EvolutionViewer.vue'),
      meta: { title: '岗位演化分析 · 详情', requiresAuth: false }
    },
    {
      path: 'evolution-detail',
      name: 'ZhiyinEvolutionDetail',
      component: () => import('@/views/zhiyin/NewPositionDiscover/EvolutionAnalysis.vue'),
      meta: { title: '岗位演化分析详情', requiresAuth: false }
    },
    {
      path: 'skill-evolution',
      name: 'ZhiyinSkillEvolution',
      component: () => import('@/views/zhiyin/EvolutionAnalysis/skill-evolution.vue'),
      meta: { title: '技能演化分析', requiresAuth: false }
    },
    {
      path: 'position-definition',
      name: 'ZhiyinPositionDefinition',
      component: () => import('@/views/zhiyin/PositionDefinition/index.vue'),
      meta: { title: '岗位定义', requiresAuth: false }
    },
    // 岗位全景图谱
    {
      path: 'panorama-explore',
      name: 'ZhiyinPanoramaExplore',
      component: () => import('@/views/zhiyin/Panorama/explore.vue'),
      meta: { title: '探查分析', requiresAuth: false }
    },
    {
      path: 'panorama-view',
      name: 'ZhiyinPanoramaView',
      component: () => import('@/views/zhiyin/Panorama/view-switch.vue'),
      meta: { title: '视图切换', requiresAuth: false }
    },
    {
      path: 'tech-stack-view',
      name: 'ZhiyinTechStackView',
      component: () => import('@/views/zhiyin/Panorama/TechStackView.vue'),
      meta: { title: '技术栈视图', requiresAuth: false }
    },
    // 简历解析
    {
      path: 'resume-parsing',
      name: 'ZhiyinResumeParsing',
      component: () => import('@/views/zhiyin/ResumeParsing/index.vue'),
      meta: { title: '简历解析', requiresAuth: false }
    },
    // 人岗匹配
    {
      path: 'job-matching',
      name: 'ZhiyinJobMatching',
      component: () => import('@/views/zhiyin/JobMatching/index.vue'),
      meta: { title: '人岗匹配', requiresAuth: false }
    },
    {
      path: 'match-detail',
      name: 'ZhiyinMatchDetail',
      component: () => import('@/views/zhiyin/JobMatching/match-detail.vue'),
      meta: { title: '匹配详情', requiresAuth: false }
    },
    {
      path: 'job-matching/learning-path',
      name: 'ZhiyinMatchLearningPath',
      component: () => import('@/views/zhiyin/JobMatching/LearningPath.vue'),
      meta: { title: '学习路径规划', requiresAuth: false }
    },
    {
      path: 'ai-interview',
      name: 'ZhiyinAiInterview',
      component: () => import('@/views/zhiyin/AiInterview/index.vue'),
      meta: { title: 'AI面试', requiresAuth: false }
    },
    // 学习资源推荐
    {
      path: 'learning-recommend',
      name: 'ZhiyinLearningRecommend',
      component: () => import('@/views/zhiyin/LearningRecommend/index.vue'),
      meta: { title: '学习资源推荐', requiresAuth: false }
    },
    {
      path: 'course-detail',
      name: 'ZhiyinCourseDetail',
      component: () => import('@/views/zhiyin/LearningRecommend/CourseDetail.vue'),
      meta: { title: '课程详情', requiresAuth: false }
    },
    // 数据源管理
    {
      path: 'data-source/position',
      name: 'ZhiyinDataSourcePosition',
      component: () => import('@/views/zhiyin/DataSource/position.vue'),
      meta: { title: '岗位库', requiresAuth: false }
    },
    {
      path: 'data-source/skill',
      name: 'ZhiyinDataSourceSkill',
      component: () => import('@/views/zhiyin/DataSource/skill.vue'),
      meta: { title: '技能库', requiresAuth: false }
    },
    {
      path: 'data-source/company',
      name: 'ZhiyinDataSourceCompany',
      component: () => import('@/views/zhiyin/DataSource/company.vue'),
      meta: { title: '公司库', requiresAuth: false }
    },
    {
      path: 'data-source/user',
      name: 'ZhiyinDataSourceUser',
      component: () => import('@/views/zhiyin/DataSource/user.vue'),
      meta: { title: '用户管理', requiresAuth: false }
    },
    {
      path: 'data-source/collect',
      name: 'ZhiyinDataSourceCollect',
      component: () => import('@/views/zhiyin/DataSource/collect.vue'),
      meta: { title: '数据采集', requiresAuth: false }
    }
  ]
}

export default zhiyinRoutes
