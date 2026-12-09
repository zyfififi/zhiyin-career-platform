<template>
  <div class="learning-page">
    <!-- ===== 为你推荐的学习方向（数据驱动） ===== -->
    <div v-if="direction.status === 'ok'" class="lp-section">
      <div class="lp-section-header">
        <div>
          <h3 class="lp-section-title">为你推荐的学习方向</h3>
          <p class="lp-section-desc">基于您在人岗匹配中选择的岗位与简历技能差距分析</p>
        </div>
        <button class="lp-link-btn" @click="goTo('/zhiyin/job-matching')">去人岗匹配 &gt;</button>
      </div>

      <!-- 主推荐方向横幅 -->
      <div class="lp-direction-banner">
        <span class="lp-direction-icon">🎯</span>
        <div class="lp-direction-main">
          <div class="lp-direction-label">优先学习方向</div>
          <div class="lp-direction-name">{{ direction.mainDirection.name }}</div>
          <div class="lp-direction-desc">
            在您匹配的岗位中，该技能需求覆盖 {{ direction.mainDirection.occurrence }} 个岗位，当前掌握不足，建议优先补强
          </div>
        </div>
        <div class="lp-direction-meta">
          <div class="lp-direction-stat">
            <span>覆盖岗位</span>
            <b>{{ direction.mainDirection.occurrence }}</b>
          </div>
          <div class="lp-direction-stat">
            <span>技能差距</span>
            <b :style="{ color: gapColor(direction.mainDirection.gap) }">{{ gapText(direction.mainDirection.gap) }}</b>
          </div>
        </div>
      </div>

      <!-- 技能差距卡片 -->
      <div class="lp-skill-grid">
        <div v-for="g in direction.skillGaps" :key="g.name" class="lp-skill-card">
          <div class="lp-skill-icon" :style="{ background: CATEGORY_COLORS[g.category] || '#EEF2F7' }">
            {{ skillEmoji(g.name) }}
          </div>
          <div class="lp-skill-title">{{ g.name }}</div>
          <div class="lp-skill-sub">{{ g.category || '核心技能' }}</div>
          <div class="lp-skill-meta">
            <span>覆盖 {{ g.occurrence }} 个岗位</span>
            <span class="lp-meta-dot">｜</span>
            <span>差距<em :style="{ color: gapColor(g.gap) }">{{ gapText(g.gap) }}</em></span>
          </div>
          <div class="lp-skill-bar">
            <div class="lp-skill-fill" :class="gapBarClass(g.gap)" :style="{ width: (1 - g.gap) * 100 + '%' }"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- ===== 引导状态（未登录/无简历/无匹配） ===== -->
    <div v-else-if="direction.status !== 'loading'" class="lp-section">
      <div class="lp-direction-guide">
        <GraduationCap class="lp-guide-icon" size="40" :stroke-width="1.5" />
        <p class="lp-guide-title">{{ directionGuide.title }}</p>
        <p class="lp-guide-desc">{{ directionGuide.desc }}</p>
        <button class="lp-btn-primary" @click="goTo(directionGuide.to)">{{ directionGuide.action }}</button>
      </div>
    </div>

    <!-- ===== 课程区 ===== -->
    <div class="lp-section">
      <div v-if="focusSkill" class="lp-focus-banner">
        <span class="lp-focus-icon">🎯</span>
        <div>
          <div class="lp-focus-label">当前优先学习方向</div>
          <div class="lp-focus-name">{{ focusSkill }}</div>
        </div>
      </div>
      <div class="lp-section-row">
        <h3 class="lp-section-title" style="margin-bottom:0;">学习资源库</h3>
        <span class="lp-result-count">共 {{ courses.length }} 门课程</span>
      </div>

      <!-- 关键词搜索 -->
      <div class="lp-filter-row">
        <span class="lp-filter-label">关键词</span>
        <el-input
          v-model="keyword"
          clearable
          placeholder="输入技能或课程关键词"
          class="lp-keyword-input"
          @keyup.enter="applyKeyword"
          @clear="clearKeyword"
        />
      </div>

      <!-- 课程分类 -->
      <div class="lp-filter-row">
        <span class="lp-filter-label">课程分类</span>
        <button
          v-for="c in courseCategories"
          :key="c"
          class="lp-chip"
          :class="{ active: activeCategory === c }"
          @click="activeCategory = c"
        >{{ c }}</button>
      </div>

      <!-- 能力分级 -->
      <div class="lp-filter-row">
        <span class="lp-filter-label">能力分级</span>
        <button
          v-for="l in levelOptions"
          :key="l"
          class="lp-chip"
          :class="{ active: activeLevel === l }"
          @click="activeLevel = l"
        >{{ l }}</button>
      </div>

      <!-- 排序 Tab -->
      <div class="lp-sort-tabs">
        <button
          v-for="s in sortOptions"
          :key="s.value"
          class="lp-sort-tab"
          :class="{ active: activeSort === s.value }"
          @click="activeSort = s.value"
        >{{ s.label }}</button>
      </div>

      <!-- 课程卡片网格 -->
      <div v-loading="loading" class="lp-course-grid">
        <div v-for="c in courses" :key="c.id" class="lp-course-card" @click="goDetail(c)">
          <div class="lp-course-cover" :style="{ background: CATEGORY_COLORS[c.courseCategory] || '#EEF2F7' }">
            <img v-if="c.cover" :src="c.cover" alt="" class="lp-course-cover-img" />
            <component :is="categoryIcon(c.courseCategory)" v-else class="lp-course-cover-icon" size="34" />
            <span v-if="isRecommended(c.id)" class="lp-recommend-ribbon">为你推荐</span>
            <span v-if="c.quizAvailable" class="lp-quiz-ribbon">可刷题</span>
          </div>
          <div class="lp-course-body">
            <div class="lp-course-name" :title="c.title">{{ c.title }}</div>
            <div class="lp-course-meta">
              <span class="lp-course-level" :class="levelClass(c.level)">{{ c.level }}</span>
              <span class="lp-course-stars">
                <template v-for="i in 5" :key="i">
                  <span class="lp-star" :class="{ on: i <= Math.round(c.rating || 0) }">★</span>
                </template>
                <b class="lp-star-value">{{ (c.rating || 0).toFixed(1) }}</b>
              </span>
            </div>
            <div class="lp-course-platform">
              <span class="lp-course-provider">{{ c.provider }}</span>
              <span v-if="c.sourcePlatform" class="lp-platform-tag">{{ c.sourcePlatform }}</span>
            </div>
          </div>
        </div>
      </div>

      <p v-if="!loading && !courses.length" class="lp-no-more">该筛选条件下暂无课程</p>
      <p v-else-if="courses.length" class="lp-no-more">没有更多了</p>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Brain, Bug, Cloud, Code2, Cpu, Database, Globe, GraduationCap, Server, Smartphone
} from 'lucide-vue-next'
import { zhiyinApi } from '@/apis/zhiyin_api'

const router = useRouter()
const route = useRoute()

// === 筛选选项 ===
const courseCategories = ['全部课程', '大数据', '人工智能', '后端', '前端开发', '移动开发', '运维', '云计算', '软件测试', '物联网嵌入式']
const levelOptions = ['全部', '新手入门', '初级', '中级', '高级']
const sortOptions = [
  { label: '综合', value: 'default' },
  { label: '最新', value: 'latest' },
  { label: '最热', value: 'hot' }
]
const CATEGORY_COLORS = {
  大数据: '#E3F2FD', 人工智能: '#F3E5F5', 后端: '#E8F5E9', 前端开发: '#FFF8E1',
  移动开发: '#E8EAF6', 运维: '#FFEBEE', 云计算: '#E0F7FA', 软件测试: '#FCE4EC', 物联网嵌入式: '#E0F2F1'
}
const CATEGORY_ICONS = {
  大数据: Database, 人工智能: Brain, 后端: Code2, 前端开发: Globe,
  移动开发: Smartphone, 运维: Server, 云计算: Cloud, 软件测试: Bug, 物联网嵌入式: Cpu
}

const activeCategory = ref('全部课程')
const activeLevel = ref('全部')
const activeSort = ref('default')
const keyword = ref('')
const courses = ref([])
const loading = ref(false)
const direction = ref({ status: 'loading' })
const recommendedIds = ref(new Set())
const focusSkill = computed(() => route.query.focusSkill || '')

// === 学习方向推荐 ===
const directionGuide = computed(() => {
  switch (direction.value.status) {
    case 'no_auth':
      return { title: '登录后获取个性化学习方向', desc: '登录并完成简历解析与人岗匹配后，将基于您的技能差距推荐学习方向', action: '去登录', to: '/login' }
    case 'no_resume':
      return { title: '先上传简历，获取个性化学习方向', desc: '前往简历解析页上传并保存您的简历', action: '去简历解析', to: '/zhiyin/resume-parsing' }
    case 'no_match':
      return { title: '完成人岗匹配后获取个性化学习方向', desc: '前往人岗匹配页选择目标岗位，生成匹配报告', action: '去人岗匹配', to: '/zhiyin/job-matching' }
    default:
      return { title: '', desc: '', action: '', to: '' }
  }
})

function gapText(gap) {
  if (gap >= 0.8) return '较大'
  if (gap >= 0.4) return '中等'
  return '较小'
}
function gapColor(gap) {
  if (gap >= 0.8) return '#E45D4F'
  if (gap >= 0.4) return '#E6A23C'
  return '#67C23A'
}
function gapBarClass(gap) {
  if (gap >= 0.8) return 'orange'
  if (gap >= 0.4) return 'yellow'
  return 'green'
}
const SKILL_EMOJI = { Python: '🐍', SQL: '🗄️', JavaScript: '🟨', Java: '☕', Go: '🐹', Vue: '🖖', React: '⚛️', Linux: '🐧', Docker: '🐳', Kubernetes: '☸️', Flink: '🌊', Spark: '⚡', RAG: '📚', Agent: '🤖', Prompt: '💬', Android: '🤖', iOS: '🍎', Flutter: '🦋' }
function skillEmoji(name) { return SKILL_EMOJI[name] || '📘' }

async function loadDirection() {
  try {
    const data = await zhiyinApi.getLearningDirection()
    direction.value = data
    recommendedIds.value = new Set((data.recommendedCourses || []).map(c => c.id))
  } catch {
    direction.value = { status: 'no_auth' }
  }
}

// === 课程列表 ===
function categoryIcon(cat) { return CATEGORY_ICONS[cat] || GraduationCap }
function levelClass(level) {
  return { 新手入门: 'lv-1', 初级: 'lv-2', 中级: 'lv-3', 高级: 'lv-4' }[level] || 'lv-0'
}
function isRecommended(id) { return recommendedIds.value.has(id) }

async function loadCourses() {
  loading.value = true
  try {
    const data = await zhiyinApi.getLearningRecommendations({
      keyword: keyword.value || undefined,
      course_category: activeCategory.value,
      level: activeLevel.value === '全部' ? undefined : activeLevel.value,
      sort: activeSort.value
    })
    courses.value = data.items || []
  } catch {
    courses.value = []
  } finally {
    loading.value = false
  }
}

watch([activeCategory, activeLevel, activeSort, keyword], loadCourses)

function applyKeyword() {
  loadCourses()
}

function clearKeyword() {
  keyword.value = ''
}

// === 交互 ===
function goTo(path) { router.push(path) }
function goDetail(course) { router.push({ name: 'ZhiyinCourseDetail', query: { id: course.id } }) }

onMounted(() => {
  keyword.value = route.query.keyword || ''
  loadCourses()
  loadDirection()
})
</script>

<style scoped>
.learning-page { padding: 24px 32px 40px; background: #F7F9FC; min-height: calc(100vh - 120px); }

/* ===== 区域卡片 ===== */
.lp-section { background: #fff; border-radius: 14px; padding: 28px 32px; margin-bottom: 20px; border: 1px solid #F0F0F2; }
.lp-section-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.lp-section-title { font-size: 17px; font-weight: 600; color: var(--gray-1000); margin: 0 0 4px; }
.lp-section-desc { font-size: 12px; color: var(--gray-600); margin: 0; }
.lp-link-btn { font-size: 12px; color: #409EFF; background: none; border: none; cursor: pointer; white-space: nowrap; padding: 0; margin-top: 2px; }
.lp-section-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }

/* ===== 主推荐方向横幅 ===== */
.lp-direction-banner {
  display: flex; align-items: center; gap: 20px; padding: 20px 24px; margin-bottom: 20px;
  border-radius: 12px; background: linear-gradient(120deg, #FFF7EA, #FFFDF6); border: 1px solid #FFE9C2;
}
.lp-direction-icon { font-size: 40px; }
.lp-direction-main { flex: 1; min-width: 0; }
.lp-direction-label { font-size: 12px; color: #B8860B; margin-bottom: 4px; }
.lp-direction-name { font-size: 24px; font-weight: 700; color: var(--gray-1000); margin-bottom: 6px; }
.lp-direction-desc { font-size: 13px; color: var(--gray-600); }
.lp-direction-meta { display: flex; gap: 32px; }
.lp-direction-stat { text-align: center; }
.lp-direction-stat span { display: block; font-size: 11px; color: var(--gray-600); margin-bottom: 2px; }
.lp-direction-stat b { font-size: 22px; color: var(--gray-1000); }

/* ===== 技能差距卡片 ===== */
.lp-skill-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.lp-skill-card { background: #FAFAFC; border: 1px solid #F0F0F2; border-radius: 12px; padding: 20px; display: flex; flex-direction: column; }
.lp-skill-icon { width: 42px; height: 42px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 12px; }
.lp-skill-title { font-size: 15px; font-weight: 600; color: var(--gray-1000); margin-bottom: 2px; }
.lp-skill-sub { font-size: 12px; color: var(--gray-600); margin-bottom: 12px; }
.lp-skill-meta { font-size: 12px; color: #606266; margin-bottom: 12px; display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
.lp-meta-dot { color: #D0D5DD; font-size: 10px; }
.lp-skill-meta em { font-style: normal; font-weight: 600; }
.lp-skill-bar { height: 6px; border-radius: 3px; background: #F0F0F2; overflow: hidden; }
.lp-skill-fill { height: 100%; border-radius: 3px; transition: width 0.6s; }
.lp-skill-fill.orange { background: #E45D4F; }
.lp-skill-fill.yellow { background: #E6A23C; }
.lp-skill-fill.green { background: #67C23A; }

/* ===== 引导状态 ===== */
.lp-direction-guide { display: flex; flex-direction: column; align-items: center; padding: 40px 0; }
.lp-guide-icon { color: var(--gray-400); margin-bottom: 12px; }
.lp-guide-title { font-size: 16px; font-weight: 600; color: var(--gray-800); margin: 0 0 6px; }
.lp-guide-desc { font-size: 13px; color: var(--gray-600); margin: 0 0 18px; }
.lp-btn-primary {
  padding: 9px 28px; background: #F2A23C; border: none; border-radius: 8px; color: #fff;
  font-size: 14px; font-weight: 500; cursor: pointer; transition: background 0.2s;
}
.lp-btn-primary:hover { background: #E8962E; }

/* ===== 筛选行 ===== */
.lp-filter-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }
.lp-filter-label { font-size: 13px; color: var(--gray-600); margin-right: 4px; white-space: nowrap; }
.lp-chip {
  padding: 5px 14px; border: 1px solid #E5E6EB; border-radius: 999px; background: #fff;
  font-size: 12px; color: #606266; cursor: pointer; transition: all 0.2s;
}
.lp-chip:hover { border-color: #F2A23C; color: #F2A23C; }
.lp-chip.active { background: #FFF4E3; border-color: #F2A23C; color: #E8962E; font-weight: 500; }

/* ===== 排序 Tab ===== */
.lp-sort-tabs { display: flex; align-items: center; gap: 24px; border-bottom: 1px solid #F0F0F2; margin-bottom: 18px; }
.lp-sort-tab {
  padding: 0 2px 10px; background: none; border: none; font-size: 14px; color: var(--gray-600);
  cursor: pointer; border-bottom: 2px solid transparent; margin-bottom: -1px;
}
.lp-sort-tab.active { color: #E8962E; font-weight: 600; border-bottom-color: #F2A23C; }
.lp-result-count { margin-left: auto; font-size: 12px; color: var(--gray-500); }

/* ===== 课程卡片网格 ===== */
.lp-course-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; min-height: 60px; }
.lp-course-card {
  background: #fff; border: 1px solid #F0F0F2; border-radius: 12px; overflow: hidden;
  cursor: pointer; transition: box-shadow 0.2s, transform 0.2s;
}
.lp-course-card:hover { box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08); transform: translateY(-2px); }
.lp-course-cover { position: relative; height: 130px; display: flex; align-items: center; justify-content: center; }
.lp-course-cover-img { width: 100%; height: 100%; object-fit: cover; }
.lp-course-cover-icon { color: rgba(0, 0, 0, 0.35); }
.lp-recommend-ribbon {
  position: absolute; top: 8px; left: 8px; padding: 2px 8px; border-radius: 4px;
  background: rgba(242, 162, 60, 0.95); color: #fff; font-size: 11px; font-weight: 500;
}
.lp-quiz-ribbon {
  position: absolute; top: 8px; right: 8px; padding: 2px 8px; border-radius: 4px;
  background: rgba(67, 160, 71, 0.92); color: #fff; font-size: 11px;
}
.lp-course-body { padding: 12px 14px 14px; }
.lp-course-name {
  font-size: 14px; font-weight: 600; color: var(--gray-1000); margin-bottom: 8px;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.lp-course-meta { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.lp-course-level { font-size: 11px; padding: 1px 8px; border-radius: 4px; font-weight: 500; }
.lv-0 { background: #F0F0F2; color: #606266; }
.lv-1 { background: #E8F5E9; color: #388E3C; }
.lv-2 { background: #E3F2FD; color: #1976D2; }
.lv-3 { background: #FFF3E0; color: #E65100; }
.lv-4 { background: #FCE4EC; color: #C2185B; }
.lp-course-stars { display: flex; align-items: center; gap: 1px; font-size: 13px; }
.lp-star { color: #E0E0E5; }
.lp-star.on { color: #F2A23C; }
.lp-star-value { font-size: 12px; color: #E8962E; margin-left: 3px; }
.lp-course-platform { display: flex; align-items: center; gap: 8px; font-size: 11px; color: var(--gray-500); }
.lp-platform-tag { padding: 1px 6px; border-radius: 4px; background: #F0F2F5; color: #606266; }

.lp-no-more { text-align: center; font-size: 12px; color: #C0C4CC; padding: 20px 0 4px; margin: 0; }
.lp-focus-banner {
  display: flex; align-items: center; gap: 14px;
  padding: 16px 20px; margin-bottom: 18px;
  border-radius: 12px; background: linear-gradient(120deg, #FFF7EA, #FFFDF6); border: 1px solid #FFE9C2;
}
.lp-focus-icon { font-size: 32px; }
.lp-focus-label { font-size: 12px; color: #B8860B; margin-bottom: 2px; }
.lp-focus-name { font-size: 20px; font-weight: 700; color: var(--gray-1000); }
.lp-keyword-input { width: 260px; }
@media (max-width: 900px) {
  .lp-keyword-input { width: 100%; }
}
</style>
