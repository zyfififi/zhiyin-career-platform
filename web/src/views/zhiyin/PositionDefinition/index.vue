<template>
  <div class="position-definition">
    <!-- 顶部搜索条：搜索前居中大搜索框；搜索后缩到左上角小搜索框 -->
    <div class="search-shell" :class="{ 'is-compact': !!activePosition }">
      <div class="search-inner">
        <div class="search-title" v-if="!activePosition">岗位定义查询</div>
        <div class="search-subtitle" v-if="!activePosition">基于海量招聘数据，智能解析每一个新兴岗位的定位、技能与趋势</div>

        <div class="search-bar" :class="{ 'is-compact': !!activePosition }">
          <!-- 返回按钮：仅在搜索结果页（compact 模式）显示，点击回到首页大搜索框 -->
          <el-button
            v-if="activePosition"
            text
            class="hero-back"
            :size="activePosition ? 'default' : 'large'"
            @click="backToHero"
          >
            <el-icon><ArrowLeft /></el-icon>
            <span>返回</span>
          </el-button>
          <el-input
            v-model="searchText"
            :placeholder="activePosition ? '继续搜索岗位...' : '搜索岗位名称、技能或行业，例如：AI Agent工程师、RAG、机器人训练师'"
            clearable
            class="hero-input"
            :size="activePosition ? 'default' : 'large'"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon :size="activePosition ? 16 : 18" color="#F56C2D"><Search /></el-icon>
            </template>
          </el-input>
          <el-button
            type="primary"
            round
            :size="activePosition ? 'default' : 'large'"
            class="hero-btn"
            @click="handleSearch"
          >搜索</el-button>
        </div>

        <!-- 热门搜索：只在搜索前显示（top4 新岗位 + top4 既有岗位，每个带标记） -->
        <div v-if="!activePosition" class="hero-hot">
          <span class="hero-hot-label">推荐岗位：</span>
          <span
            v-for="p in recommendedPositions"
            :key="p.id"
            class="hero-hot-chip"
            :class="NEW_POSITION_IDS.has(p.id) ? 'chip-new' : 'chip-existing'"
            @click="quickSearch(p.name)"
          >
            <span class="chip-tag" :class="NEW_POSITION_IDS.has(p.id) ? 'tag-new' : 'tag-existing'">
              {{ NEW_POSITION_IDS.has(p.id) ? '新岗位' : '既有岗位' }}
            </span>
            {{ p.name }}
          </span>
        </div>
      </div>
    </div>

    <!-- 详情视图：搜索后展示（单卡：岗位名称一行 + 左右两列均匀分布） -->
    <div v-if="activePosition" class="position-detail">
      <div class="overview-card card">
        <h2 class="position-name">
          {{ activePosition.name }}
          <span class="content-tag" :class="isNew ? 'tag-new' : 'tag-existing'">{{ isNew ? '新岗位' : '既有岗位' }}</span>
        </h2>
        <div class="overview-body">
          <!-- 左：4 个元信息，上下均匀分布 -->
          <div class="overview-left">
            <div class="meta-item"><span class="info-dot" /><span class="info-label">岗位类型：</span><span class="info-val">技术开发类</span></div>
            <div class="meta-item"><span class="info-dot" /><span class="info-label">所属领域：</span><span class="info-val">人工智能</span></div>
            <div class="meta-item"><span class="info-dot" /><span class="info-label">更新频率：</span><span class="info-val">每周更新</span></div>
            <div class="meta-item"><span class="info-dot" /><span class="info-label">最新更新时间：</span><span class="info-val">{{ updateTime }}</span></div>
          </div>
          <!-- 右：3 个正文块，顶与岗位类型齐平，底与核心职责齐平 -->
          <div class="overview-right">
            <div class="content-block">
              <h4>岗位定位</h4>
              <p class="content-text">{{ activePosition.positioning || activePosition.brief || '—' }}</p>
            </div>
            <div class="content-block">
              <h4>岗位介绍</h4>
              <p class="content-text">{{ activePosition.introduction || activePosition.brief || '—' }}</p>
            </div>
            <div class="content-block">
              <h4>核心职责</h4>
              <ul class="duty-list">
                <li v-for="(item, idx) in (activePosition.responsibilitiesList || [])" :key="idx">{{ item }}</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- 核心技能画像：占满整行 -->
      <div class="skills-card card">
        <h3 class="skills-title">核心技能画像</h3>
        <div class="skills-row">
          <div class="skills-col">
            <div class="skills-col-title">
              <span class="skills-dot skills-dot-must" />
              <span>必备技能</span>
            </div>
            <div class="tag-cloud">
              <span v-for="s in (activePosition.coreSkills || [])" :key="s" class="skill-tag tag-must">{{ s }}</span>
            </div>
          </div>
          <div class="skills-col">
            <div class="skills-col-title">
              <span class="skills-dot skills-dot-plus" />
              <span>加分技能</span>
            </div>
            <div class="tag-cloud">
              <span v-for="s in (activePosition.plusSkills || [])" :key="s" class="skill-tag tag-plus">{{ s }}</span>
              <span v-if="!(activePosition.plusSkills || []).length" class="skill-empty">暂无加分技能数据</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 行业应用（卡牌翻转，占满一行，统一 3 个） -->
      <div v-if="shownScenarios.length" class="industries-card card">
        <h3 class="skills-title">行业应用场景 <span class="skills-sub">（点击卡片翻转查看落地路径）</span></h3>
        <div class="flip-grid" :style="{ '--cols': industryCount }">
          <IndustryFlipCard
            v-for="(sc, idx) in shownScenarios"
            :key="idx"
            :scenario="sc"
            :index="idx"
          />
        </div>
      </div>

      <!-- 薪资分析 -->
      <SalaryAnalysis
        :salary-trend="activePosition.salaryTrend || {}"
        :salary-ranges="activePosition.salaryRanges || []"
      />

      <!-- 岗位趋势分析 -->
      <TrendAnalysis
        :demand-trend="activePosition.demandTrend || {}"
        :trend-forecast="activePosition.trendForecast || {}"
      />

      <!-- 跳转入口：桑基图分析 -->
      <div class="cta-row">
        <el-button type="primary" round size="large" @click="goEvolution">
          <el-icon><DataAnalysis /></el-icon>
          <span>查看岗位演化路径</span>
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search, DataAnalysis, ArrowLeft } from '@element-plus/icons-vue'
import { storeToRefs } from 'pinia'
import { useAppStore } from '@/stores/zhiyin'
import { zhiyinApi } from '@/apis/zhiyin_api'
import IndustryFlipCard from '@/components/IndustryFlipCard.vue'
import SalaryAnalysis from '@/components/SalaryAnalysis.vue'
import TrendAnalysis from '@/components/TrendAnalysis.vue'

defineOptions({ name: 'ZhiyinPositionDefinition' })

const router = useRouter()
const appStore = useAppStore()
// 热门搜索列表直接从 store 拿 — AppLayout 已并行预加载，进入页面应已就绪
const { positions: hotPositions } = storeToRefs(appStore)
const searchText = ref('')
const activePosition = ref(null)
const loading = ref(false)
const updateTime = computed(() => {
  const d = new Date()
  d.setDate(d.getDate() - 3)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
})

// 推荐区已改为 recommendedPositions（top4 新岗位 + top4 既有），不再用 topHotPositions

// 行业应用场景：统一展示 3 个（DB 即使有 5 个也只显示 3 个），卡片按序号取配图
const shownScenarios = computed(() => (activePosition.value?.industryScenarios || []).slice(0, 3))

// 7 个新加的岗位（按 business_id 标识），用于「新岗位 / 既有岗位」标签和推荐区
const NEW_POSITION_IDS = new Set([
  'ai-agent-architect',
  'enterprise-rag-architect',
  'llm-inference-engineer',
  'ai-safety-alignment-engineer',
  'digital-human-engineer',
  'vertical-llm-deployment-engineer',
  'ai-synthetic-data-engineer',
])
const isNew = computed(() => !!activePosition.value && NEW_POSITION_IDS.has(activePosition.value.id || activePosition.value.business_id))

// 推荐岗位：top 4 新岗位 + top 4 既有岗位（按 heat 倒序），带 isNew 标记
const recommendedPositions = computed(() => {
  const all = hotPositions.value || []
  const isNewPos = p => NEW_POSITION_IDS.has(p.id || p.business_id)
  const byHeat = (a, b) => (b.heat || 0) - (a.heat || 0)
  const newOnes = all.filter(isNewPos).sort(byHeat).slice(0, 4)
  const existing = all.filter(p => !isNewPos(p)).sort(byHeat).slice(0, 4)
  return [...newOnes, ...existing]
})
// 行业应用场景数（驱动卡牌翻转网格列数）
const industryCount = computed(() => shownScenarios.value.length)

// 搜索：先精确匹配热词，找不到则按 name 在全列表中模糊匹配第一个
async function handleSearch() {
  const keyword = searchText.value.trim()
  if (!keyword) return
  loading.value = true
  try {
    // 1. 优先从热门列表中匹配
    let target = hotPositions.value.find(p => p.name === keyword)
    if (!target) {
      target = hotPositions.value.find(p => p.name.includes(keyword))
    }
    // 2. 若还没匹配到，按 keyword 直接请求全量
    if (!target) {
      const data = await zhiyinApi.listPositions({ keyword, page: 1, page_size: 100 })
      target = (data.items || []).find(p => p.name === keyword)
        || (data.items || []).find(p => p.name.includes(keyword))
        || (data.items || [])[0]
    }
    if (!target) {
      activePosition.value = null
      return
    }
    // 3. 调用 definition 接口拿完整岗位定义（brief / responsibilitiesList / industryScenarios / coreSkills / plusSkills / industries）
    const detail = await zhiyinApi.getPositionDefinition(target.id)
    activePosition.value = { ...target, ...detail }
  } catch {
    activePosition.value = null
  } finally {
    loading.value = false
  }
}

function quickSearch(name) {
  searchText.value = name
  handleSearch()
}

// 返回首页大搜索视图
function backToHero() {
  activePosition.value = null
  searchText.value = ''
}

function goEvolution() {
  if (!activePosition.value) return
  router.push({
    path: '/zhiyin/evolution-viewer',
    query: { id: activePosition.value.id, name: activePosition.value.name, mode: 'position' }
  })
}

// 兜底：极端网络慢场景下 store 还没加载完时再触发一次（store 内部并发去重，不会重复请求）
onMounted(() => {
  if (!appStore.positionsLoaded) appStore.loadPositions()
})
</script>

<style scoped>
.position-definition { max-width: 1400px; margin: 0 auto; }

/* ================== 顶部搜索区 ==================
   搜索前：hero 大搜索框（居中大标题 + 大搜索框 + 热门词）
   搜索后：搜索框缩小贴左上角 */
.search-shell {
  background: linear-gradient(180deg, #FFF8F2 0%, #FFFFFF 100%);
  border-radius: 16px;
  padding: 80px 24px 60px;       /* 上 80，下 60 — 与"加宽 0.5 倍"基线一致 */
  text-align: center;
  margin-top: 20px;
  border: 1px solid rgba(245, 108, 45, 0.08);
  transition: padding 0.4s ease, background 0.4s ease, border-color 0.4s ease;
}
.search-shell.is-compact {
  background: #FFFFFF;
  border-color: transparent;
  padding: 14px 0 14px;            /* 缩到左上角后只保留顶部高度 */
  text-align: left;
  margin-top: 8px;
}
.search-inner { max-width: 1400px; margin: 0 auto; }
.search-title { font-size: 32px; font-weight: 700; color: #303133; margin-bottom: 12px; letter-spacing: 1px; }
.search-subtitle { font-size: 14px; color: #8B5A3C; margin-bottom: 36px; }

.search-bar { display: flex; align-items: center; gap: 12px; max-width: 720px; margin: 0 auto; transition: max-width 0.4s ease; }
.search-shell.is-compact .search-bar { max-width: 560px; margin: 0; }
.hero-back { font-size: 13px; color: #606266; padding: 0 4px; flex-shrink: 0; gap: 4px; }
.hero-back:hover { color: #F56C2D; }
.hero-input { flex: 1; }
.hero-input :deep(.el-input__wrapper) {
  background: #FFFFFF;
  border-radius: 24px;
  padding: 4px 16px;
  box-shadow: 0 2px 12px rgba(245, 108, 45, 0.10);
  border: 1px solid rgba(245, 108, 45, 0.18);
  transition: all 0.2s;
}
.hero-input :deep(.el-input__wrapper):hover,
.hero-input :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 4px 20px rgba(245, 108, 45, 0.18);
  border-color: rgba(245, 108, 45, 0.32);
}
.hero-input :deep(.el-input__inner) { font-size: 15px; height: 44px; }
.search-shell.is-compact .hero-input :deep(.el-input__inner) { font-size: 14px; height: 32px; }
.hero-btn { height: 44px; padding: 0 28px; font-size: 15px; }
.search-shell.is-compact .hero-btn { height: 32px; padding: 0 18px; font-size: 13px; }

.hero-hot { margin-top: 28px; display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 10px; }
.hero-hot-label { font-size: 13px; color: #909399; }
.hero-hot-chip {
  font-size: 13px;
  padding: 6px 16px;
  border-radius: 16px;
  background: #FFFFFF;
  color: #F56C2D;
  border: 1px solid rgba(245, 108, 45, 0.22);
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.hero-hot-chip:hover {
  background: #FFE0CC;
  border-color: rgba(245, 108, 45, 0.40);
  transform: translateY(-1px);
}
.hero-hot-chip .chip-tag { font-size: 11px; padding: 1px 6px; border-radius: 4px; }
.hero-hot-chip.chip-new { border-color: rgba(245, 108, 45, 0.40); background: #FFF8F2; }
.hero-hot-chip.chip-existing { border-color: rgba(144, 147, 153, 0.28); color: #606266; background: #FAFAFB; }
.hero-hot-chip.chip-existing:hover { background: #F0F1F2; border-color: rgba(144, 147, 153, 0.45); }

/* ================== 详情视图 ================== */
.position-detail { margin-top: 16px; padding-bottom: 40px; }

.card {
  background: #FFFFFF;
  border-radius: 14px;
  border: 1px solid #F0F0F0;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  padding: 24px;
}

/* 顶部概述单卡：岗位名称 + 元信息 + 正文 */
.overview-card { padding: 24px 28px; }
.overview-card .position-name {
  font-size: 24px; font-weight: 700; color: #303133; margin: 0 0 16px;
  display: flex; align-items: center; gap: 12px;
  white-space: nowrap;            /* 岗位名称一行展示 */
  overflow: hidden; text-overflow: ellipsis;
}
.overview-card .content-tag { font-size: 12px; font-weight: 500; padding: 3px 10px; border-radius: 8px; border: 1px solid; flex-shrink: 0; }
.overview-card .tag-new { color: #F56C2D; background: #FFE0CC; border-color: rgba(245, 108, 45, 0.18); }
.overview-card .tag-existing { color: #909399; background: #F0F1F2; border-color: rgba(144, 147, 153, 0.22); }
.overview-body {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 40px;
  /* 给左右两列一个最小高度，确保 space-between 有足够空间均匀分布 */
  min-height: 320px;
}
.overview-left, .overview-right {
  display: flex;
  flex-direction: column;
  justify-content: space-between;   /* 上下均匀分布 */
}
/* 左列 4 个元信息 */
.overview-left .meta-item { display: flex; align-items: center; font-size: 13px; color: #606266; gap: 8px; }
.overview-left .info-dot { width: 6px; height: 6px; border-radius: 50%; background: #F56C2D; flex-shrink: 0; }
.overview-left .info-label { color: #909399; flex-shrink: 0; }
.overview-left .info-val { color: #303133; font-weight: 500; }
/* 右列 3 个正文块（margin 去掉，由 space-between 控制间距） */
.overview-right .content-block { margin-bottom: 0; }
.overview-right .content-block h4 { font-size: 15px; font-weight: 600; color: #303133; margin: 0 0 8px 0; }
.overview-right .content-text { font-size: 14px; color: #606266; line-height: 1.8; margin: 0; }
.overview-right .duty-list { margin: 0; padding-left: 20px; font-size: 14px; color: #606266; line-height: 1.9; }
.overview-right .duty-list li { list-style: disc; margin-bottom: 4px; }

/* 标签通用（hero chip 也复用） */
.content-tag { font-size: 12px; font-weight: 500; padding: 3px 10px; border-radius: 8px; border: 1px solid; }
.tag-new { color: #F56C2D; background: #FFE0CC; border-color: rgba(245, 108, 45, 0.18); }
.tag-existing { color: #909399; background: #F0F1F2; border-color: rgba(144, 147, 153, 0.22); }

/* 技能画像 */
.skills-card { padding: 24px; margin-bottom: 16px; }
.skills-title { font-size: 18px; font-weight: 700; color: #303133; margin: 0 0 18px; }
.skills-row { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; }
.skills-col-title { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #303133; font-weight: 600; margin-bottom: 12px; }
.skills-dot { width: 8px; height: 8px; border-radius: 50%; }
.skills-dot-must { background: #F56C2D; }
.skills-dot-plus { background: #F56C6C; }
.tag-cloud { display: flex; flex-wrap: wrap; gap: 8px; }
.skill-tag {
  font-size: 13px; padding: 6px 14px; border-radius: 14px;
  white-space: nowrap; font-weight: 500;
}
.tag-must { background: #E3F2FD; color: #409EFF; border: 1px solid rgba(64, 158, 255, 0.20); }
.tag-plus { background: #FFE0DE; color: #F56C6C; border: 1px solid rgba(245, 108, 96, 0.20); }
.skill-empty { font-size: 13px; color: #909399; }

/* 行业应用 — 卡牌翻转网格（3~5 列自适应大小） */
.industries-card { padding: 24px; margin-bottom: 16px; }
.skills-sub { font-size: 13px; color: #909399; font-weight: 400; margin-left: 6px; }
.flip-grid {
  display: grid;
  grid-template-columns: repeat(var(--cols, 4), 1fr);
  gap: 16px;
}
.flip-grid[style*="--cols: 3"] { gap: 20px; }      /* 3 个：稍微大一些 */
.flip-grid[style*="--cols: 4"] { gap: 16px; }      /* 4 个：标准 */
.flip-grid[style*="--cols: 5"] { gap: 12px; }      /* 5 个：紧凑 */

/* CTA */
.cta-row { display: flex; justify-content: center; padding-top: 8px; }
</style>
