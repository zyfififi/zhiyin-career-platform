<template>
  <div class="dashboard">
    <!-- ===== Row 1: 顶部统计卡片 ===== -->
    <div class="stat-cards">
      <div class="stat-card card" @click="router.push('/zhiyin/data-source/position')">
        <div class="stat-card-icon" style="background: #FFF0E8;">
          <el-icon color="#F56C2D" :size="28"><FolderOpened /></el-icon>
        </div>
        <div class="stat-card-body">
          <div class="stat-number">{{ formatNumber(dashboardStats.positionCount) }}</div>
          <div class="stat-label">岗位库 · 当前岗位总数量</div>
        </div>
      </div>
      <div class="stat-card card" @click="router.push('/zhiyin/data-source/skill')">
        <div class="stat-card-icon" style="background: #E8F5E9;">
          <el-icon color="#67C23A" :size="28"><Coin /></el-icon>
        </div>
        <div class="stat-card-body">
          <div class="stat-number">{{ formatNumber(dashboardStats.skillCount) }}</div>
          <div class="stat-label">技能库 · 当前技能数量</div>
        </div>
      </div>
      <div class="stat-card card" @click="router.push('/zhiyin/data-source/company')">
        <div class="stat-card-icon" style="background: #E3F2FD;">
          <el-icon color="#409EFF" :size="28"><OfficeBuilding /></el-icon>
        </div>
        <div class="stat-card-body">
          <div class="stat-number">{{ formatNumber(dashboardStats.companyCount) }}</div>
          <div class="stat-label">公司库 · 企业数量</div>
        </div>
      </div>
      <div class="stat-card card" @click="router.push('/zhiyin/data-source/collect')">
        <div class="stat-card-icon" style="background: #FFF0E8;">
          <el-icon color="#F56C2D" :size="28"><TrendCharts /></el-icon>
        </div>
        <div class="stat-card-body">
          <div class="stat-number">{{ formatNumber(dashboardStats.collectionTotal) }}</div>
          <div class="stat-label">数据采集总量・全部采集数据条目</div>
        </div>
      </div>
    </div>

    <!-- ===== Row 2: 左 TOP10 表格(自动滚动) + 右 词云 ===== -->
    <div class="row-2col">
      <div class="card col-left">
        <div class="card-header">
          <h3>岗位发现概览</h3>
          <span class="card-subtitle">最新发现岗位TOP10</span>
        </div>
        <div
          class="table-scroll-wrap"
        >
          <el-table
            ref="topTableRef"
            :data="scrollTopList"
            stripe
            size="small"
            style="width: 100%"
            :height="300"
            class="auto-scroll-table"
          >
            <el-table-column prop="rank" label="排名" width="60" align="center" />
            <el-table-column prop="name" label="岗位名称" min-width="150" />
            <el-table-column prop="industry" label="所属行业" width="110" />
            <el-table-column prop="discoverTime" label="发现时间" width="105" />
            <el-table-column prop="heat" label="热度" width="70" align="center">
              <template #default="{ row }">
                <el-tag type="warning" size="small">{{ row.heat }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
      <div class="card col-right">
        <div class="card-header">
          <h3>新岗位行业分布</h3>
          <span class="card-subtitle">文字云展示</span>
        </div>
        <div ref="wordCloudRef" style="width: 100%; height: 300px"></div>
      </div>
    </div>

    <!-- ===== Row 3: 左 既有岗位能力动态(岗位切换联动) + 右 技能变化幅度 TOP ===== -->
    <div class="row-2col">
      <div class="card col-left">
        <div class="card-header">
          <h3>既有岗位能力动态</h3>
          <div class="header-right">
            <span class="filter-label">当前分析岗位：</span>
            <el-select
              v-model="selectedPosition"
              size="small"
              filterable
              style="width: 170px"
              placeholder="搜索岗位"
            >
              <el-option
                v-for="item in skillChangeTop"
                :key="item.rank"
                :label="item.name"
                :value="'pos-' + item.rank"
              />
            </el-select>
          </div>
        </div>
        <!-- 图例标签 -->
        <div class="area-legend">
          <span
            v-for="(s, i) in currentAreaData.series"
            :key="s.name"
            class="area-legend-item"
          >
            <span class="area-legend-dot" :style="{ background: AREA_COLORS[i] }"></span>
            {{ s.name }}
          </span>
        </div>
        <div ref="areaChartRef" style="width: 100%; height: 320px"></div>
        <!-- AI变化洞察：横向排列的圆角信息卡片 -->
        <div class="ai-section">
          <div class="ai-section-header">
            <el-icon color="#F56C2D" :size="16"><MagicStick /></el-icon>
            <span>AI 变化洞察</span>
          </div>
          <div class="ai-cards">
            <div
              v-for="(m, i) in currentAreaData.milestones"
              :key="m.event"
              class="ai-card"
              :class="'ai-card-' + (i + 1)"
            >
              <span class="ai-card-time">{{ m.time }}</span>
              <span class="ai-card-text">{{ m.event }}</span>
            </div>
          </div>
        </div>
      </div>
      <div class="card col-right">
        <div class="card-header">
          <h3>技能变化幅度 TOP</h3>
        </div>
        <div
          class="table-scroll-wrap"
        >
          <el-table
            ref="skillTableRef"
            :data="scrollSkillList"
            stripe
            style="width: 100%"
            :height="440"
            class="auto-scroll-table"
            highlight-current-row
            :row-key="row => row._rk"
            :current-row-key="clickedRowKey"
            @row-click="onSkillRowClick"
          >
            <el-table-column prop="rank" label="排名" width="60" align="center" />
            <el-table-column prop="name" label="岗位名称" min-width="130" />
            <el-table-column prop="change" label="变化幅度" width="85" align="center">
              <template #default="{ row }">
                <span style="color: #F56C2D; font-weight: 600;">{{ row.change }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="skills" label="主要变化技能" min-width="150" />
          </el-table>
        </div>
      </div>
    </div>

    <!-- ===== Row 4: 左 岗位需求趋势 + 右 热门技能需求 ===== -->
    <div class="row-2col">
      <div class="card col-left">
        <div class="card-header">
          <h3>岗位需求趋势 2023-2026</h3>
        </div>
        <div class="trend-legend">
          <span
            v-for="(s, i) in positionTrendData.series"
            :key="s.name"
            class="legend-item"
            :class="{ dim: hiddenTrendSeries.includes(s.name) }"
            @click="toggleTrendSeries(s.name)"
          >
            <span class="legend-dot" :style="{ background: trendColors[i] }"></span>
            {{ s.name }}
          </span>
        </div>
        <div ref="trendChartRef" style="width: 100%; height: 230px"></div>
      </div>
      <div class="card col-right">
        <div class="card-header">
          <h3>热门技能需求</h3>
          <div class="header-right">
            <span class="filter-label">当前岗位：</span>
            <el-select v-model="selectedTrend" size="small" style="width:150px" placeholder="选择岗位">
              <el-option v-for="s in skillChangeTop" :key="s.name" :label="s.name" :value="s.name" />
            </el-select>
          </div>
        </div>
        <div ref="barChartRef" style="width: 100%; height: 290px"></div>
      </div>
    </div>

    <!-- ===== Row 5: 左 数据源管理概览(完整) + 右 学习资源库 ===== -->
    <div class="row-2col">
      <div class="card col-left">
        <div class="card-header">
          <h3>数据源管理概览</h3>
        </div>
        <!-- 左饼图 + 右图例 + 最右侧统计卡片 -->
        <div class="ds-body">
          <div class="ds-pie-wrap">
            <div ref="pieChartRef" style="width: 200px; height: 200px; margin: 0 auto;"></div>
          </div>
          <div class="ds-legend-list">
            <div v-for="cat in dataSourceCategoryList" :key="cat.name" class="ds-legend-item">
              <span class="ds-legend-dot" :style="{ background: cat.color }"></span>
              <span class="ds-legend-name">{{ cat.name }}</span>
              <span class="ds-legend-value">{{ cat.value }}%</span>
            </div>
          </div>
          <div class="ds-cards-area">
            <div class="ds-cards-grid">
              <div class="ds-card-top">
                <el-icon :size="16" color="#F56C2D"><FolderOpened /></el-icon>
                <span>数据源总数</span>
              </div>
              <div class="ds-card-top">
                <el-icon :size="16" color="#409EFF"><List /></el-icon>
                <span>数据采集任务</span>
              </div>
              <div class="ds-card-top">
                <el-icon :size="16" color="#67C23A"><Timer /></el-icon>
                <span>数据更新频率</span>
              </div>
              <div class="ds-card-bottom">
                <span class="ds-card-num">{{ formatNumber(dataSourceStats.sourceCount || 0) }}</span>
                <span class="ds-card-sub"><span>昨日 +{{ dataSourceStats.sourceYesterdayAdd || 0 }}</span><span>运行 +{{ dataSourceStats.sourceRunningAdd || 0 }}</span></span>
              </div>
              <div class="ds-card-bottom">
                <span class="ds-card-num">{{ formatNumber(dataSourceStats.taskCount || 0) }}</span>
                <span class="ds-card-sub"><span>进行中 {{ dataSourceStats.taskRunningCount || 0 }}</span><span>待处理 {{ dataSourceStats.taskPendingCount || 0 }}</span></span>
              </div>
              <div class="ds-card-bottom">
                <span class="ds-card-num">{{ dataSourceStats.storageUsed || '0TB' }}</span>
                <span class="ds-card-sub"><span>每日 {{ dataSourceStats.storageDailyAdd || '0TB' }}</span><span>较昨日 {{ dataSourceStats.storageGrowth || '0%' }}</span></span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="card col-right">
        <div class="card-header">
          <h3>学习资源库</h3>
        </div>
        <div class="resource-section">
          <div ref="resourceChartRef" style="width: 60%; height: 200px; flex-shrink: 0;"></div>
          <div class="resource-stats">
            <div class="resource-stat-item">
              <span class="resource-stat-icon" style="background:#FFF0E8;"><el-icon color="#F56C2D" :size="15"><VideoCamera /></el-icon></span>
              <span class="resource-stat-num">{{ learningResourceData[0]?.value ?? 0 }}</span>
              <span class="resource-stat-label">视频总数</span>
            </div>
            <div class="resource-stat-item">
              <span class="resource-stat-icon" style="background:#E8F5E9;"><el-icon color="#67C23A" :size="15"><Reading /></el-icon></span>
              <span class="resource-stat-num">{{ learningResourceData[1]?.value ?? 0 }}</span>
              <span class="resource-stat-label">课程总数</span>
            </div>
            <div class="resource-stat-item">
              <span class="resource-stat-icon" style="background:#E3F2FD;"><el-icon color="#409EFF" :size="15"><Document /></el-icon></span>
              <span class="resource-stat-num">{{ learningResourceData[2]?.value ?? 0 }}</span>
              <span class="resource-stat-label">资料总数</span>
            </div>
            <div class="resource-stat-item">
              <span class="resource-stat-icon" style="background:#F3E5F5;"><el-icon color="#9B59B6" :size="15"><List /></el-icon></span>
              <span class="resource-stat-num">{{ learningResourceData[3]?.value ?? 0 }}</span>
              <span class="resource-stat-label">案例总数</span>
            </div>
            <div class="resource-stat-item">
              <span class="resource-stat-icon" style="background:#FFF8E1;"><el-icon color="#E6A23C" :size="15"><EditPen /></el-icon></span>
              <span class="resource-stat-num">{{ learningResourceData[4]?.value ?? 0 }}</span>
              <span class="resource-stat-label">试题总数</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
// Element Plus 图标（原 main.js 未做全局注册，图标在模板中无法解析，需在此显式导入）
import {
  FolderOpened, Coin, OfficeBuilding, TrendCharts,
  MagicStick, List, Timer, VideoCamera, Reading, Document, EditPen,
} from '@element-plus/icons-vue'
import { zhiyinApi } from '@/apis/zhiyin_api'

defineOptions({ name: 'ZhiyinDashboard' })

const router = useRouter()
const dashboardStats = reactive({ positionCount: 0, skillCount: 0, companyCount: 0, newPositionToday: 0, collectionTotal: 0 })
const topNewPositions = reactive([])
const industryCloudData = reactive([])
const positionAreaDataMap = reactive({ 'pos-1': { series: [], milestones: [] } })
const skillChangeTop = reactive([])
const positionTrendData = reactive({ years: [], series: [] })
const dataSourceStats = reactive({})
const dataSourceCategoryList = reactive([])
const hotSkillsData = reactive({})
const learningResourceData = reactive([{ value: 0 }, { value: 0 }, { value: 0 }, { value: 0 }, { value: 0 }])
const skillDetailMap = reactive({})

// ---------- 无缝循环滚动用展示数据（复制一份原始列表，仅用于表格渲染，不改动原数据） ----------
// 两份内容完全相同，滚动到「单份高度」后跳回顶部，视觉上无跳变，形成无限循环翻滚。
const scrollTopList = computed(() =>
  topNewPositions.length ? [...topNewPositions, ...topNewPositions] : []
)
const scrollSkillList = computed(() => {
  if (!skillChangeTop.length) return []
  // 副本行使用唯一 _rk 作为 row-key：第一份 = rank，第二份 = rank + 1000，
  // 避免复制数据导致的重复 key，同时保留原“行点击/高亮联动左侧岗位图表”逻辑（点击用 rank，高亮兼容第一份）。
  return skillChangeTop
    .map(r => ({ ...r, _rk: r.rank }))
    .concat(skillChangeTop.map(r => ({ ...r, _rk: r.rank + 1000 })))
})

// 热门技能需求条形图配色（按岗位顺序轮转）
const BAR_PALETTE = ['#F56C2D', '#409EFF', '#67C23A', '#E6A23C', '#9B59B6', '#00B4D8', '#FF6B6B', '#2ECC71', '#FF9F43', '#7EB8A0']

async function loadDashboard() {
  try {
    const data = await zhiyinApi.getDashboard()
    Object.assign(dashboardStats, data.stats || {})
    topNewPositions.splice(0, topNewPositions.length, ...(data.topNewPositions || []))
    industryCloudData.splice(0, industryCloudData.length, ...(data.industryCloudData || []))
    Object.assign(positionAreaDataMap, data.positionAreaDataMap || {})
    skillChangeTop.splice(0, skillChangeTop.length, ...(data.skillChangeTop || []))
    Object.assign(positionTrendData, data.positionTrendData || {})
    Object.assign(dataSourceStats, data.dataSourceStats || {})
    dataSourceCategoryList.splice(0, dataSourceCategoryList.length, ...(data.dataSourceCategoryList || []))
    Object.assign(hotSkillsData, data.hotSkillsData || {})
    // 由热门技能需求数据构建 岗位→{color, skills} 映射，供右侧条形图渲染
    const hot = data.hotSkillsData || {}
    Object.keys(hot).forEach((nm, i) => {
      skillDetailMap[nm] = { color: BAR_PALETTE[i % BAR_PALETTE.length], skills: hot[nm] || [] }
    })
    // 后端不返回 learningResourceData 时，保留 reactive 默认占位（不要清空）
    if (Array.isArray(data.learningResourceData) && data.learningResourceData.length) {
      learningResourceData.splice(0, learningResourceData.length, ...data.learningResourceData)
    }
  } catch {
    // The shell remains usable when the API is unavailable.
  }
}
const formatNumber = (num) => num.toLocaleString('zh-CN')

// ========== 左右双向联动（10 岗位完全对齐） ==========
const selectedPosition = ref('pos-1')
const clickedRowKey = ref(null)

const currentAreaData = computed(() => {
  return positionAreaDataMap[selectedPosition.value] || positionAreaDataMap['pos-1']
})

// 监听岗位切换 → 仅刷新左侧图表 + 同步表格行高亮
// 注意：不再联动右侧【热门技能需求】。热门技能需求只由「双击趋势折线」或「右上角当前岗位下拉」触发，
// 其余任何模块操作（本模块切换/表格行点击等）都不允许改动它的数据。
watch(selectedPosition, (key) => {
  if (key) {
    const rank = parseInt(key.split('-')[1], 10)
    clickedRowKey.value = rank
  }
  nextTick(() => initAreaChart())
})
const onSkillRowClick = (row) => {
  const key = 'pos-' + row.rank
  // 始终更新 selectedPosition（触发 watch → 既有岗位能力动态 + 当前分析岗位下拉同步）
  selectedPosition.value = key
  // clickedRowKey：自动滚动走第一份时 _rk = rank；手动点击副本时为 rank+1000
  clickedRowKey.value = row._rk ?? row.rank
}

// ========== 热门技能需求：仅两个触发源 ==========
// ① 单击【岗位需求趋势】某条折线 → 刷新为该岗位技能数据，技能条颜色与被单击折线一一对应；
// ② 右上角「当前岗位」下拉切换 → 正常跟随切换更新。
const selectedTrend = ref('AI产品经理')
watch(selectedTrend, () => { nextTick(() => initBarChart()) })

// 图表容器 ref
const wordCloudRef = ref(null)
const areaChartRef = ref(null)
const trendChartRef = ref(null)
const pieChartRef = ref(null)
const barChartRef = ref(null)
const resourceChartRef = ref(null)

// 自动滚动表格 ref
const topTableRef = ref(null)
const skillTableRef = ref(null)

const chartInstances = []
const scrollTimers = {}

const createChart = (el) => {
  if (!el) return null
  // 同 DOM 上若已有 ECharts 实例，先 dispose 掉，否则旧实例的 zr 仍挂在 zrender 根节点上，
  // 会优先吃掉点击事件，导致新实例的 on('click', ...) 永远不触发；
  // 顺带避免 chartInstances 数组越积越多旧实例。
  const existing = echarts.getInstanceByDom(el)
  if (existing) existing.dispose()
  const chart = echarts.init(el)
  chartInstances.push(chart)
  return chart
}

// ---------- 趋势图例交互 ----------
const trendColors = ['#F56C2D', '#409EFF', '#67C23A', '#909399', '#E6A23C', '#9B59B6']
const hiddenTrendSeries = ref([])
const toggleTrendSeries = (name) => {
  const idx = hiddenTrendSeries.value.indexOf(name)
  if (idx > -1) {
    hiddenTrendSeries.value.splice(idx, 1)
  } else {
    hiddenTrendSeries.value.push(name)
  }
  initTrendChart()
}

// ---------- 自动滚动表格（无缝无限循环 · 悬停暂停） ----------
const scrollPaused = ref({ top: false, skill: false })
let scrollWrapperCache = {}
// 滚动速度：每次 1px，间隔 35ms ≈ 29px/s（适中，不遮挡内容）
const SCROLL_STEP = 1
const SCROLL_INTERVAL = 35

// Element Plus el-table 的真实滚动容器是内部 .el-scrollbar__wrap（body-wrapper 本身无 overflow，滚不动）
function getScrollWrap(el) {
  if (!el) return null
  return el.querySelector('.el-scrollbar__wrap') || el.querySelector('.el-table__body-wrapper')
}

function initTableScroll(key, tableRef) {
  // 轮询等待 el-table 内部 DOM 就绪
  const poll = (attempt = 0) => {
    if (attempt > 40) return // 最多等 6s
    const el = tableRef.value?.$el
    if (!el) { setTimeout(() => poll(attempt + 1), 150); return }
    const wrap = getScrollWrap(el)
    if (!wrap) { setTimeout(() => poll(attempt + 1), 150); return }
    startScroll(key, wrap)
  }
  poll()
}

function startScroll(key, wrap) {
  // skill 列表由 startSkillAutoSelect 接管（联动 + 滚动），跳过原 setInterval
  if (key === 'skill') {
    wrap.dataset.scrollReady = 'true'
    scrollWrapperCache[key] = wrap
    return
  }
  // 固定为程序化滚动并隐藏滚动条（overflow hidden 不影响 scrollTop 赋值）
  wrap.style.overflowY = 'hidden'
  wrap.style.overflowX = 'hidden'
  wrap.style.scrollbarWidth = 'none'
  wrap.style.setProperty('-ms-overflow-style', 'none')

  // 注入隐藏滚动条样式（WebKit 内核）
  let styleEl = document.getElementById('_scroll_hide_style')
  if (!styleEl) {
    styleEl = document.createElement('style')
    styleEl.id = '_scroll_hide_style'
    styleEl.textContent = `.auto-scroll-el-hide::-webkit-scrollbar { display:none; }`
    document.head.appendChild(styleEl)
  }
  wrap.classList.add('auto-scroll-el-hide')

  wrap.dataset.scrollReady = 'true'
  scrollWrapperCache[key] = wrap

  const timer = setInterval(() => {
    if (scrollPaused.value[key]) return
    const maxScroll = wrap.scrollHeight - wrap.clientHeight
    if (maxScroll <= 0) return
    // 无缝循环：内容已复制两份，滚动到「单份高度」后跳回顶部（两份内容相同，视觉无跳变）
    const copyHeight = Math.floor(wrap.scrollHeight / 2)
    const limit = Math.max(1, Math.min(copyHeight, maxScroll))
    wrap.scrollTop += SCROLL_STEP
    if (wrap.scrollTop >= limit) {
      wrap.scrollTop = 0
    }
  }, SCROLL_INTERVAL)
  scrollTimers[key] = timer
}

// ========== 1. 词云（暖橙商务风格·15个行业） ==========
// items 顺序与 industryCloudData 快照一一对应（按热度从高到低）
// 视觉：全部文字加粗(900) + 同色相加深；交互：词块可拖拽移动 + 水平拨动带动旋转（原生悬浮 tooltip 保留）
const initWordCloud = () => {
  const chart = createChart(wordCloudRef.value)
  if (!chart) return
  // 字号/坐标已按「文字完整居中于圆圈内部、四周留白不贴边」重新排布，
  // 圆圈直径由文字宽度决定（见 symbolSize），行业词云数据本身保持不变。
  const items = [
    { name: '人工智能', x: 28, y: 30, size: 24, weight: 900 },
    { name: '金融',    x: 70, y: 14, size: 20, weight: 700 },
    { name: '电商',    x: 12, y: 12, size: 18, weight: 700 },
    { name: '智能制造', x: 78, y: 52, size: 17, weight: 700 },
    { name: '新能源',  x: 20, y: 84, size: 17, weight: 700 },
    { name: '云计算',  x: 58, y: 20, size: 15, weight: 600 },
    { name: '医疗',    x: 86, y: 74, size: 14, weight: 600 },
    { name: '数据分析', x: 48, y: 52, size: 14, weight: 600 },
    { name: '教育',    x: 64, y: 86, size: 13, weight: 600 },
    { name: '自动驾驶', x: 8,  y: 60, size: 13, weight: 600 },
    { name: '半导体',  x: 90, y: 16, size: 12, weight: 500 },
    { name: '文娱传媒', x: 42, y: 16, size: 11, weight: 500 },
    { name: '零售',    x: 86, y: 30, size: 11, weight: 500 },
    { name: '生物医药', x: 8,  y: 88, size: 10, weight: 500 },
    { name: '数字营销', x: 64, y: 36, size: 10, weight: 500 },
  ]
  const colors = ['#F56C2D','#409EFF','#67C23A','#E6A23C','#9B59B6','#00B4D8','#FF6B6B','#FF9F43','#2ECC71','#7EB8A0','#E74C3C','#8E44AD','#F39C12','#16A085','#3498DB']
  // 文字加深色：保持原色相、整体压暗约 22%（仅文字颜色加深，圆圈颜色/透明度/大小不动）
  const darken = (c) => { try { return echarts.color.lift(c, -0.22) || c } catch { return c } }
  const darkColors = colors.map(darken)
  // 每个词块的实时状态（数据坐标 + 旋转角）；仅本地图表内维持，不触碰业务数据
  const wordState = items.map(it => ({ x: it.x, y: it.y, rot: 0 }))
  const wordName = (i) => (industryCloudData[i] && industryCloudData[i].name) || items[i].name
  // 由词块当前坐标构建散点数据：圆圈跟随词块移动；dataIndex 保留，悬浮热度/联动不受影响
  // 文字为散点原生 label（加粗 900 + 加深色 + 拖拽旋转角），保留 scatter 自带悬浮 tooltip
  const buildCloudData = () => items.map((pos, j) => ({
    value: [wordState[j].x, wordState[j].y, j],
    name: wordName(j),
    itemStyle: { color: colors[j], opacity: 0.1 },
    // 注意：ECharts 6 的 label 会继承 itemStyle.opacity(0.1)，导致文字几乎全透明；
    // 必须显式 opacity:1，否则词云文字看不见（已实测复现并修复）
    label: {
      show: true,
      formatter: wordName(j),
      fontSize: pos.size,
      fontWeight: 900,
      color: darkColors[j],
      opacity: 1,
      position: 'inside',
      rotate: wordState[j].rot || 0,
    },
  }))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item' },
    xAxis: { show: false, min: 0, max: 100 },
    yAxis: { show: false, min: 0, max: 100 },
    grid: { left: 10, right: 10, top: 10, bottom: 10 },
    series: [{
      type: 'scatter',
      coordinateSystem: 'cartesian2d',
      symbol: 'circle',
      // 圆圈直径 = 文字宽度 + 两侧各约 0.6 字号的留白：文字比圆圈小一圈，居中不贴边、不溢出
      // 注意：symbolSize 回调首参为数据值数组 [x, y, idx]，需用 d[2] 取索引（不能用 d.value[2]）
      symbolSize: (d) => {
        const idx = Array.isArray(d) ? d[2] : (d && d.value ? d.value[2] : 0)
        const pos = items[idx] || items[0]
        const textW = pos.name.length * pos.size
        const pad = Math.max(6, Math.round(pos.size * 0.6))
        return Math.max(40, textW + pad * 2)
      },
      data: buildCloudData(),
      labelLayout: { hideOverlap: false },
      emphasis: { scale: false },
      tooltip: { formatter: (p) => {
        const item = industryCloudData[p.data.value[2]]
        return `${p.data.name}<br/>热度: ${item ? item.value : '—'}`
      } }
    }]
  })

  // 词块拖拽拨动（基于 zrender 原生事件，不遮挡散点，完全保留原生悬浮 tooltip）
  let dragIdx = -1
  let dragLastX = 0
  const zr = chart.getZr()
  zr.on('mousedown', (e) => {
    const pos = [e.offsetX, e.offsetY]
    // 命中判定：像素距离 ≤ 该词块圆圈半径，取最近者
    let best = -1
    let bestD = Infinity
    items.forEach((it, i) => {
      const p = chart.convertToPixel({ xAxisIndex: 0, yAxisIndex: 0 }, [wordState[i].x, wordState[i].y])
      const d = Math.hypot(p[0] - pos[0], p[1] - pos[1])
      const textW = it.name.length * it.size
      const pad = Math.max(6, Math.round(it.size * 0.6))
      const r = Math.max(40, textW + pad * 2) / 2
      if (d <= r && d < bestD) { best = i; bestD = d }
    })
    if (best >= 0) { dragIdx = best; dragLastX = pos[0] }
  })
  zr.on('mousemove', (e) => {
    if (dragIdx < 0) return
    const pos = [e.offsetX, e.offsetY]
    // 圆圈跟随：像素 → 数据坐标，并 Clamp 在 0~100 网格内
    const d = chart.convertFromPixel({ xAxisIndex: 0, yAxisIndex: 0 }, pos)
    wordState[dragIdx].x = Math.min(100, Math.max(0, d[0]))
    wordState[dragIdx].y = Math.min(100, Math.max(0, d[1]))
    // 拨动旋转：按水平位移累计旋转角（0.7 度/px，手感适中）
    wordState[dragIdx].rot = (wordState[dragIdx].rot || 0) + (pos[0] - dragLastX) * 0.7
    dragLastX = pos[0]
    chart.setOption({ series: [{ data: buildCloudData() }] }, { lazyUpdate: true })
  })
  const stopDrag = () => { dragIdx = -1 }
  zr.on('mouseup', stopDrag)
  zr.on('globalout', stopDrag)
}

// ========== 2. 面积折线图（岗位联动 · 3 系列：新增/维持/下降技能数量） ==========
const AREA_COLORS = ['#F56C2D', '#E6A23C', '#7EB8A0']
const initAreaChart = () => {
  const chart = createChart(areaChartRef.value)
  if (!chart) return
  const data = currentAreaData.value
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    grid: { top: 10, right: 20, bottom: 30, left: 55 },
    xAxis: {
      type: 'category',
      data: data.categories,
      axisLine: { lineStyle: { color: '#EBEEF5' } },
      axisLabel: { fontSize: 11, color: '#909399', interval: 0 }
    },
    yAxis: {
      type: 'value',
      max: 100,
      name: '技能数量',
      nameTextStyle: { fontSize: 11, color: '#909399' },
      splitLine: { lineStyle: { color: '#F5F5F5', type: 'dashed' } }
    },
    series: data.series.map((s, i) => ({
      name: s.name,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      areaStyle: {
        opacity: 0.18,
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: AREA_COLORS[i] },
          { offset: 1, color: '#fff' }
        ])
      },
      lineStyle: { color: AREA_COLORS[i], width: 2.5 },
      itemStyle: { color: AREA_COLORS[i] },
      data: s.data
    }))
  })
}

// ========== 3. 折线趋势图（6 条折线·8 半年度节点·3升3降） ==========
const initTrendChart = () => {
  const chart = createChart(trendChartRef.value)
  if (!chart) return
  const filtered = positionTrendData.series.filter(s => !hiddenTrendSeries.value.includes(s.name))
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    grid: { top: 10, right: 20, bottom: 20, left: 55 },
    xAxis: {
      type: 'category',
      data: positionTrendData.years,
      axisLabel: { fontSize: 11, color: '#909399', interval: 0 },
      axisLine: { lineStyle: { color: '#EBEEF5' } }
    },
    yAxis: {
      type: 'value',
      name: '需求量',
      nameTextStyle: { fontSize: 11, color: '#909399' },
      splitLine: { lineStyle: { color: '#F5F5F5', type: 'dashed' } }
    },
    series: filtered.map((s) => {
      const origIdx = positionTrendData.series.indexOf(s)
      return {
        name: s.name,
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { width: 2.5, color: trendColors[origIdx] },
        itemStyle: { color: trendColors[origIdx] },
        data: s.data
      }
    })
  })
  // 单击折线 → 刷新右侧【热门技能需求】为该岗位技能数据
  // （技能条颜色与被单击折线一一对应，见 initBarChart 中 trendColors 查找）
  chart.off('click')
  chart.on('click', (params) => {
    if (params.seriesName && skillDetailMap[params.seriesName]) {
      selectedTrend.value = params.seriesName
    }
  })
}

// ========== 4. 环形饼图（数据源分类：招聘网站/企业官网/行业报告/社区数据/政策数据） ==========
const initPieChart = () => {
  const chart = createChart(pieChartRef.value)
  if (!chart) return
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: '{b}: {d}%' },
    series: [{
      type: 'pie',
      radius: ['42%', '70%'],
      center: ['50%', '50%'],
      startAngle: 90,
      avoidLabelOverlap: false,
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 11 } },
      data: dataSourceCategoryList.map(cat => ({
        value: cat.value,
        name: cat.name,
        itemStyle: { color: cat.color }
      }))
    }]
  })
}

// ========== 5. 横向条形图（热门技能·联动折线图） ==========
const initBarChart = () => {
  const chart = createChart(barChartRef.value)
  if (!chart) return
  const detail = skillDetailMap[selectedTrend.value]
  if (!detail) return
  // 技能条主题色与【岗位需求趋势】折线颜色一一对应：
  // 当前岗位若存在对应趋势折线，使用该折线颜色（双击折线后即呈现其专属色）；
  // 无趋势折线的岗位（仅下拉可选）回退到轮转色。
  const lineIdx = positionTrendData.series.findIndex(s => s.name === selectedTrend.value)
  const color = lineIdx >= 0 ? trendColors[lineIdx] : detail.color
  const skills = detail.skills
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { top: 10, right: 30, bottom: 5, left: 110 },
    xAxis: {
      type: 'value', max: 100,
      axisLabel: { formatter: '{value}%', color: '#909399' },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: skills.map(d => d.name).reverse(),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: '#606266', fontSize: 12 }
    },
    series: [{
      type: 'bar',
      data: skills.map(d => ({
        value: d.value,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: color },
            { offset: 1, color: color + '99' }
          ]),
          borderRadius: [0, 6, 6, 0]
        }
      })).reverse(),
      barWidth: 16,
      label: {
        show: true, position: 'right',
        formatter: '{c}%', fontSize: 11, fontWeight: 500, color: '#606266'
      }
    }]
  })
}

// ========== 6. 柱状图（学习资源） ==========
const initResourceChart = () => {
  const chart = createChart(resourceChartRef.value)
  if (!chart) return
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    // top 由 10 → 32：为最高的「资料」柱顶数字预留完整显示空间（数据/样式主题不变）
    grid: { top: 32, right: 20, bottom: 26, left: 28 },
    xAxis: {
      type: 'category',
      data: learningResourceData.map(d => d?.name || ''),
      axisLabel: { fontSize: 12, color: '#606266', fontWeight: 500 }
    },
    yAxis: { type: 'value', show: false, min: 0 },
    series: [{
      type: 'bar',
      data: learningResourceData.map(d => ({
        value: d?.value ?? 0,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#F56C2D' },
            { offset: 1, color: '#FF9F43' }
          ]),
          borderRadius: [6, 6, 0, 0]
        }
      })),
      barWidth: 30,
      label: {
        show: true, position: 'top', distance: 8,
        formatter: '{c}', fontSize: 12, fontWeight: 600, color: '#303133'
      }
    }]
  })
}

onMounted(async () => {
  await loadDashboard()
  nextTick(() => {
    // 单个图表初始化失败只打印错误，不再中断其余图表的初始化
    // （避免再次出现一处报错导致整页图表全部不渲染）
    const safeInit = (fn) => {
      try { fn() } catch (e) { console.error('[Dashboard] chart init error:', e) }
    }
    safeInit(initWordCloud)
    safeInit(initAreaChart)
    safeInit(initTrendChart)
    safeInit(initPieChart)
    safeInit(initBarChart)
    safeInit(initResourceChart)
    // 自动滚动：top 列表走原 setInterval；skill 列表由 startSkillAutoSelect 接管
    // （原 skill 的 initTableScroll 不会启动 setInterval，行为等价于禁用旧逻辑）
    initTableScroll('top', topTableRef)
    // 启动「技能变化幅度 top」自动滚动 + 联动既有岗位能力动态（2.5s/项）
    startSkillAutoSelect()
  })
})

// 技能 top 列表：每 2.5 秒向下滚动一项 + 选中框联动右侧既有岗位能力动态
const SKILL_AUTO_INTERVAL = 2500
let skillAutoTimer = null
// 当前选中的 rank（1..10），与 clickedRowKey 解耦（clickedRowKey = 第一份 _rk = rank）
let currentSkillRank = 0
function startSkillAutoSelect() {
  stopSkillAutoSelect()
  if (!skillChangeTop.length) return
  // 初始选中第一行（rank=1）
  if (currentSkillRank === 0 && skillChangeTop[0]) {
    onSkillRowClick({ ...skillChangeTop[0], _rk: skillChangeTop[0].rank })
    currentSkillRank = 1
  }
  // 平滑滚动容器初始化（沿用 startScroll 的兼容查找 + 隐藏原生滚动条）
  const table = skillTableRef.value
  if (table?.$el) {
    const wrap = getScrollWrap(table.$el)
    if (wrap) {
      wrap.style.overflowY = 'hidden'
      wrap.style.overflowX = 'hidden'
      wrap.style.scrollbarWidth = 'none'
      wrap.style.setProperty('-ms-overflow-style', 'none')
      wrap.classList.add('auto-scroll-el-hide')
      scrollWrapperCache['skill'] = wrap
      // 平滑滚动：每次 1px，间隔 35ms ≈ 29px/s；内容已复制两份，
      // 滚到「单份高度」后跳回顶部（两份内容相同，视觉无跳变，形成无限循环）
      scrollTimers['skill'] = setInterval(() => {
        if (scrollPaused.value['skill']) return
        const maxScroll = wrap.scrollHeight - wrap.clientHeight
        if (maxScroll <= 0) return
        const copyHeight = Math.floor(wrap.scrollHeight / 2)
        const limit = Math.max(1, Math.min(copyHeight, maxScroll))
        wrap.scrollTop += SCROLL_STEP
        if (wrap.scrollTop >= limit) {
          wrap.scrollTop = 0
        }
      }, SCROLL_INTERVAL)
    }
  }
  // 自动高亮联动：每 2.5s 切到下一项，驱动左侧既有岗位能力动态 + 表格高亮
  skillAutoTimer = setInterval(() => {
    if (!skillChangeTop.length) return
    // 下一项 rank：1..N 循环
    currentSkillRank = (currentSkillRank % skillChangeTop.length) + 1
    const nextRow = skillChangeTop[currentSkillRank - 1]
    if (!nextRow) return
    // 触发选中框联动（左侧下拉 / 既有岗位能力动态 / 高亮都跟着变）
    onSkillRowClick(nextRow)
  }, SKILL_AUTO_INTERVAL)
}
function stopSkillAutoSelect() {
  if (skillAutoTimer) clearInterval(skillAutoTimer)
  skillAutoTimer = null
  if (scrollTimers['skill']) {
    clearInterval(scrollTimers['skill'])
    scrollTimers['skill'] = null
  }
}

// 数据到达后启动自动滚动（首次加载 / 后续 reloadDashboard 都会触发）
watch(() => skillChangeTop.length, (n, old) => {
  if (n > 0) {
    // 数据集切换时从头开始循环
    if (n !== old) currentSkillRank = 0
    startSkillAutoSelect()
  }
})

onUnmounted(() => {
  chartInstances.forEach(c => c.dispose())
  Object.values(scrollTimers).forEach(t => clearInterval(t))
  stopSkillAutoSelect()
})
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
}

/* ===== 顶部统计卡片 ===== */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}
.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
}
.stat-card-icon {
  width: 56px; height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-card-body { flex: 1; }
.stat-number {
  font-size: 28px; font-weight: 700;
  color: #303133; line-height: 1.2;
}
.stat-label {
  font-size: 13px; color: #909399; margin-top: 4px;
}

/* ===== 两列布局 ===== */
.row-2col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

/* ===== 卡片头 ===== */
.card-header {
  display: flex; justify-content: space-between;
  align-items: center; margin-bottom: 4px;
}
.card-header h3 {
  font-size: 16px; font-weight: 600;
  color: #303133; margin: 0;
}
.card-subtitle { font-size: 12px; color: #909399; }
.header-right { display: flex; align-items: center; gap: 8px; }
.filter-label {
  font-size: 12px; color: #909399; white-space: nowrap;
}

/* ===== 面积图图例标签 ===== */
.area-legend {
  display: flex; gap: 20px; margin-bottom: 0; padding-left: 2px;
}
.area-legend-item {
  display: flex; align-items: center; gap: 6px;
  font-size: 12px; color: #606266; white-space: nowrap;
}
.area-legend-dot {
  width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0;
}

/* ===== 卡片 ===== */
.card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 20px;
}
.col-left, .col-right { display: flex; flex-direction: column; }

/* ===== 表格自动滚动 ===== */
.table-scroll-wrap { flex: 1; overflow: hidden; }
.auto-scroll-table :deep(.el-table__row td) {
  padding: 12px 0 !important;
}
.auto-scroll-table :deep(.el-table__row .cell) {
  font-size: 12px;
}
/* 选中行高亮：橙色细边框 + 浅橙背景 + 排名字号强调，与"被选中"的感觉对齐 */
.auto-scroll-table :deep(.el-table__body tr.current-row > td) {
  background: linear-gradient(90deg, #FFF1E6 0%, #FFE3CC 100%) !important;
}
.auto-scroll-table :deep(.el-table__body tr.current-row > td:first-child) {
  box-shadow: inset 3px 0 0 0 #F56C2D;
}
.auto-scroll-table :deep(.el-table__body tr.current-row td .cell) {
  color: #F56C2D;
  font-weight: 700;
}

/* ===== AI变化洞察 ===== */
.ai-section {
  margin-top: 0;
}
.ai-section-header {
  display: flex; align-items: center; gap: 6px;
  font-size: 13px; font-weight: 600; color: #303133;
  margin-bottom: 4px;
}
.ai-cards {
  display: flex; gap: 6px; flex-wrap: wrap;
}
.ai-card {
  flex: 1; min-width: 140px;
  display: flex; flex-direction: column; gap: 2px;
  padding: 8px 12px; border-radius: 10px;
  font-size: 12px;
}
.ai-card-time {
  font-weight: 600; font-size: 13px;
}
.ai-card-text {
  color: #606266; line-height: 1.5;
}
.ai-card-1 { background: #FFF0E8; }
.ai-card-1 .ai-card-time { color: #F56C2D; }
.ai-card-2 { background: #E8F5E9; }
.ai-card-2 .ai-card-time { color: #67C23A; }
.ai-card-3 { background: #E3F2FD; }
.ai-card-3 .ai-card-time { color: #409EFF; }
.ai-card-4 { background: #F3E5F5; }
.ai-card-4 .ai-card-time { color: #9B59B6; }

/* ===== 趋势图例 ===== */
.trend-legend {
  display: flex; flex-wrap: wrap; gap: 12px;
  margin-bottom: 10px; padding-left: 4px;
}
.legend-item {
  display: flex; align-items: center; gap: 4px;
  font-size: 12px; color: #606266;
  cursor: pointer; user-select: none; transition: opacity 0.2s;
}
.legend-item.dim { opacity: 0.35; text-decoration: line-through; }
.legend-dot {
  width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0;
}

/* ===== 数据源管理概览（饼图 + 图例 + 统计卡片） ===== */
.ds-body {
  display: flex; align-items: center; gap: 17px;
}
.ds-pie-wrap {
  width: 200px; flex-shrink: 0;
}
.ds-legend-list {
  display: flex; flex-direction: column; gap: 8px;
  flex-shrink: 0; min-width: 85px;
}
.ds-legend-item {
  display: flex; align-items: center; gap: 6px;
}
.ds-legend-dot {
  width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0;
}
.ds-legend-name { font-size: 12px; color: #606266; }
.ds-legend-value {
  font-size: 12px; font-weight: 600; color: #303133;
  margin-left: auto;
}
.ds-cards-area { flex: 1; min-width: 0; }
.ds-cards-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.ds-card-top, .ds-card-bottom {
  display: flex; flex-direction: column; gap: 4px;
  padding: 10px 8px; border-radius: 8px; font-size: 12px;
}
.ds-card-top {
  background: #FFF8F0; align-items: center;
  font-weight: 600; color: #303133;
  flex-direction: row; gap: 6px;
}
.ds-card-top:nth-child(2) { background: #F0F7FF; }
.ds-card-top:nth-child(3) { background: #F0FFF4; }
.ds-card-bottom {
  background: #FAFBFC; align-items: center;
  flex-direction: column; gap: 4px; justify-content: center;
}
.ds-card-num { font-size: 22px; font-weight: 800; color: #303133; line-height: 1.2; }
.ds-card-sub {
  display: flex; flex-direction: column; align-items: center;
  gap: 2px; font-size: 11px; color: #909399; white-space: nowrap;
}

/* ===== 学习资源库 ===== */
.resource-section {
  display: flex; align-items: center; gap: 12px;
  min-height: 200px;
}
.resource-stats {
  display: flex; flex-direction: column; gap: 7px; flex: 1;
}
.resource-stat-item {
  display: flex; align-items: center; gap: 6px;
}
.resource-stat-icon {
  width: 28px; height: 28px; border-radius: 7px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.resource-stat-num {
  font-size: 17px; font-weight: 700; color: #F56C2D;
  min-width: 36px; text-align: right;
}
.resource-stat-label { font-size: 12px; color: #909399; }
</style>
