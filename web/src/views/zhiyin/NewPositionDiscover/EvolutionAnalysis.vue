<template>
  <!-- ===== 参数缺失空态 ===== -->
  <div v-if="!hasData" class="evolution-analysis">
    <div class="breadcrumb">
      <span>岗位发现与定义</span>
      <el-icon><ArrowRight /></el-icon>
      <span class="current">岗位演化分析</span>
    </div>
    <div class="empty-state">
      <el-icon :size="48" color="#C0C4CC"><InfoFilled /></el-icon>
      <h3>请选择具体岗位</h3>
      <p>请从「岗位发现」页面选择具体岗位，查看对应的岗位演化分析图谱</p>
      <el-button type="primary" round @click="$router.push('/zhiyin/position-discovery')">前往岗位发现</el-button>
    </div>
  </div>

  <!-- ===== 正常内容 ===== -->
  <div v-else class="evolution-analysis">
    <!-- 面包屑 -->
    <div class="breadcrumb">
      <span>岗位发现与定义</span>
      <el-icon><ArrowRight /></el-icon>
      <span class="current">岗位演化分析</span>
    </div>

    <div class="ea-layout">
      <!-- ===== 左侧信息侧边栏 ===== -->
      <aside class="ea-sidebar card">
        <div class="sidebar-section">
          <span class="section-label">新岗位定义信息</span>
        </div>
        <div class="sidebar-section">
          <div class="sidebar-pos-name">{{ evolutionData.name }}</div>
        </div>
        <div class="sidebar-section">
          <h4>岗位简介</h4>
          <p class="sidebar-text">{{ evolutionData.brief }}</p>
        </div>
        <div class="sidebar-section">
          <h4>岗位职责</h4>
          <ul class="duty-list">
            <li v-for="(item, idx) in evolutionData.responsibilitiesList" :key="idx">{{ item }}</li>
          </ul>
        </div>
        <div class="sidebar-section">
          <h4>核心技能</h4>
          <div class="tag-group">
            <span v-for="skill in evolutionData.coreSkills" :key="skill" class="tag tag-core">{{ skill }}</span>
          </div>
        </div>
        <div class="sidebar-section">
          <h4>加分技能</h4>
          <div class="tag-group">
            <span v-for="skill in evolutionData.plusSkills" :key="skill" class="tag tag-plus">{{ skill }}</span>
          </div>
        </div>
        <div class="sidebar-section" style="border-bottom:none;margin-bottom:0;padding-bottom:0;">
          <h4>行业应用</h4>
          <div class="tag-group">
            <span v-for="ind in evolutionData.industries" :key="ind" class="tag tag-industry">{{ ind }}</span>
          </div>
        </div>
      </aside>

      <!-- ===== 右侧主区域 ===== -->
      <div class="ea-main">
        <div class="sankey-container card">
          <div class="ea-toolbar">
            <div class="tb-row">
              <div class="tb-left">
                <h2 class="ea-title">岗位演化路径分析</h2>
                <span class="ea-en-title">Evolution Path Analysis</span>
                <span class="ea-subtitle">从传统岗位到新兴岗位的能力融合演化路径</span>
              </div>
              <div class="tb-right">
                <el-date-picker v-model="timeRange" type="year" placeholder="选择年份" style="width:140px" />
                <el-button type="primary" round @click="showExport=true">导出演化报告</el-button>
              </div>
            </div>
            <div class="legend-bar">
              <span class="legend-item"><span class="legend-dot" style="background:#409EFF"></span>传统岗位</span>
              <span class="legend-item"><span class="legend-dot" style="background:#67C23A"></span>能力技能</span>
              <span class="legend-item"><span class="legend-dot" style="background:#9B59B6"></span>能力融合</span>
              <span class="legend-item"><span class="legend-dot" style="background:#F56C2D"></span>新兴岗位</span>
            </div>
          </div>

          <div class="col-headers">
            <!-- 根据实际节点 category 动态决定列数：动态计算场景只有 0/1/3 三列；seed 数据可能含 2 -->
            <template v-if="hasCategory2">
              <span class="ch-item" style="width:15%">传统岗位（能力来源）</span>
              <span class="ch-item" style="width:42%">核心能力 / 技能</span>
              <span class="ch-item" style="width:28%">能力融合</span>
              <span class="ch-item" style="width:15%">新岗位产生</span>
            </template>
            <template v-else>
              <span class="ch-item" style="width:22%">传统岗位（能力来源）</span>
              <span class="ch-item" style="width:56%">共享技能 / 能力</span>
              <span class="ch-item" style="width:22%">新岗位产生</span>
            </template>
          </div>

          <!-- 空数据友好提示：找不到任何相关前置岗位 -->
          <div v-if="sankeyNodes.length === 0" class="sankey-empty">
            <el-icon :size="40" color="#C0C4CC"><InfoFilled /></el-icon>
            <p>该岗位暂无关联的前置岗位数据</p>
            <span>请确认岗位是否已配置核心技能，或联系管理员补充 skill-clustering 数据</span>
          </div>
          <div v-else ref="sankeyRef" style="width:100%;height:520px"></div>
        </div>

        <!-- 底部统计卡片 -->
        <div class="bottom-stats">
          <div class="bs-card">
            <span class="bs-title">演化时长</span>
            <span class="bs-num">{{ evolutionData.stats.evolutionYears }} 年</span>
            <span class="bs-sub">{{ evolutionData.stats.startDate }} - {{ evolutionData.stats.endDate }}</span>
          </div>
          <div class="bs-card">
            <span class="bs-title">数据来源</span>
            <span class="bs-num">{{ evolutionData.stats.historyData.toLocaleString() }}</span>
            <span class="bs-sub">历史招聘数据</span>
          </div>
          <div class="bs-card">
            <span class="bs-title">能力融合节点</span>
            <span class="bs-num">{{ evolutionData.stats.abilityStages }} 个</span>
            <span class="bs-sub">关键能力点</span>
          </div>
          <div class="bs-card">
            <span class="bs-title">关联传统岗位</span>
            <span class="bs-num">{{ evolutionData.stats.keySkills }} 个</span>
            <span class="bs-sub">主要来源岗位</span>
          </div>
          <div class="bs-card">
            <span class="bs-title">演化置信度</span>
            <span class="bs-num">{{ evolutionData.stats.completeness }}</span>
            <span class="bs-sub">AI 分析置信度</span>
          </div>
        </div>
      </div>
    </div>

    <ExportDialog v-model:visible="showExport" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'
import { InfoFilled, ArrowRight } from '@element-plus/icons-vue'
import ExportDialog from '@/components/ExportDialog.vue'
import { zhiyinApi } from '@/apis/zhiyin_api'

const route = useRoute()
const sankeyRef = ref(null)
const showExport = ref(false)
const timeRange = ref(new Date(2026, 0, 1))
let chartInstance = null

const COLORS = ['#409EFF', '#67C23A', '#9B59B6', '#F56C2D']

// ---- 核心：根据路由参数动态匹配岗位及演化数据 ----
const currentPosition = ref(null)
const evolutionData = ref(null)
async function loadEvolution() {
  const id = route.query.id
  const name = route.query.name
  try {
    const positions = await zhiyinApi.listPositions({ keyword: name, page: 1, page_size: 100 })
    const position = (positions.items || []).find(item => item.id === id || item.name === name)
    if (!position) { currentPosition.value = null; evolutionData.value = null; return }
    currentPosition.value = position
    evolutionData.value = await zhiyinApi.getPositionEvolution(position.id)
  } catch (error) {
    currentPosition.value = null
    evolutionData.value = null
  }
}

const hasData = computed(() => currentPosition.value !== null && evolutionData.value !== null)

const sankeyNodes = computed(() => hasData.value ? evolutionData.value.sankeyData.nodes : [])
const sankeyLinks = computed(() => hasData.value ? evolutionData.value.sankeyData.links.map(l => ({...l, lineWidth: Math.max(1, Math.round(Math.sqrt(l.value) * 1.5))})) : [])
const sourceSubSkills = computed(() => hasData.value ? evolutionData.value.sankeyData.subSkillMap : {})
// 是否有"能力融合"列（category 2）— 用于动态决定 col-headers 列数
const hasCategory2 = computed(() => sankeyNodes.value.some(n => n.category === 2))

// ---- 桑基图节点标签格式化 ----
function formatLabel(category, params) {
  const evo = evolutionData.value
  if (!evo) return params.name

  if (category === 0) {
    const [name, pct] = params.name.split('\n')
    const skills = sourceSubSkills.value[name] || ''
    return `{name|${name}}\n{pct|${pct}}\n{skills|${skills}}`
  }
  if (category === 3) {
    const pn = evo.name
    const growth = evo.stats?.growth || '+200%'
    const start = evo.stats?.startDate || ''
    const end = evo.stats?.endDate || ''
    return `{icon|⚡}{title|${pn}}\n{tag1|新兴岗位} {tag2|快速增长}\n{time|${start}～${end}}\n{gl|需求增长率}\n{growth|${growth}}`
  }
  return `{b|${params.name}}`
}

// ---- 初始化桑基图 ----
function initSankey() {
  if (!sankeyRef.value || !hasData.value) return
  if (chartInstance) { chartInstance.dispose(); chartInstance = null }

  chartInstance = echarts.init(sankeyRef.value)

  chartInstance.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: p => `${p.name.replace('\n', ' ')}` },
    series: [{
      type: 'sankey',
      left: 220, right: 130, top: 28, bottom: 60,
      nodeWidth: 22, nodeGap: 7, nodeAlign: 'left',
      lineStyle: { color: 'gradient', opacity: 0.35, curveness: 0.55 },
      emphasis: { lineStyle: { opacity: 0.6 } },
      data: sankeyNodes.value.map(n => ({
        ...n,
        itemStyle: { color: COLORS[n.category], borderRadius: 4, opacity: 0.85 },
        label: {
          show: true,
          position: n.category === 0 ? 'left' : 'right',
          formatter: (p) => formatLabel(n.category, p),
          padding: n.category === 0 ? [6, 14, 6, 14] : (n.category === 3 ? [12, 14] : [8, 14]),
          borderRadius: n.category === 0 ? 10 : (n.category === 3 ? 10 : 6),
          borderWidth: n.category === 0 || n.category === 3 ? 1.5 : 1,
          borderColor: COLORS[n.category],
          backgroundColor: n.category === 0 ? '#fff' : (n.category === 3 ? '#FFF8F5' : (n.category === 1 ? '#E8F5E9' : '#F3E5F5')),
          rich: n.category === 0 ? {
            name: { fontSize: 14, fontWeight: 700, color: '#303133', padding: [0, 0, 2, 0] },
            pct: { fontSize: 16, fontWeight: 700, color: '#F56C2D', padding: [0, 0, 4, 0] },
            skills: { fontSize: 11, color: '#606266', fontWeight: 400, lineHeight: 15, padding: [0, 0, 0, 0] }
          } : (n.category === 3 ? {
            icon: { fontSize: 20, color: '#F56C2D', padding: [0, 6, 0, 0], align: 'left', verticalAlign: 'middle' },
            title: { fontSize: 14, fontWeight: 700, color: '#303133', align: 'left' },
            tag1: { fontSize: 10, color: '#F56C2D', backgroundColor: '#FFF0E8', padding: [2, 8], borderRadius: 9, align: 'center' },
            tag2: { fontSize: 10, color: '#67C23A', backgroundColor: '#E8F5E9', padding: [2, 8], borderRadius: 9, align: 'center' },
            time: { fontSize: 11, color: '#909399', padding: [8, 0, 0, 0], align: 'left' },
            gl: { fontSize: 10, color: '#909399', padding: [4, 0, 0, 0], align: 'left' },
            growth: { fontSize: 26, fontWeight: 800, color: '#F56C2D', align: 'left' }
          } : {
            b: { fontSize: 14, color: '#2E7D32', fontWeight: 600, lineHeight: 18 }
          })
        }
      })),
      links: sankeyLinks.value
    }]
  })
}

// ---- 路由参数变化 → 重绘 ----
async function onParamsChange() {
  await loadEvolution()
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
  nextTick(() => {
    if (hasData.value) initSankey()
  })
}

onMounted(async () => {
  await loadEvolution()
  nextTick(() => initSankey())
})

// 监听 name 和 id 变化
watch(() => route.query, onParamsChange, { deep: true })

onUnmounted(() => {
  if (chartInstance) { chartInstance.dispose(); chartInstance = null }
})
</script>

<style scoped>
.evolution-analysis {
  max-width: 1400px;
  margin: 0 auto;
}
.breadcrumb {
  display: flex; align-items: center; gap: 6px;
  font-size: 13px; color: #909399; margin-bottom: 16px;
}
.breadcrumb .current { color: #F56C2D; font-weight: 500; }
.ea-layout { display: flex; gap: 16px; align-items: flex-start; }

.ea-sidebar { width: 260px; flex-shrink: 0; padding: 20px; position: sticky; top: 80px; }
.sidebar-section { margin-bottom: 14px; padding-bottom: 12px; border-bottom: 1px solid #F5F5F5; }
.section-label { font-size: 11px; color: #F56C2D; background: #FFF0E8; padding: 2px 10px; border-radius: 8px; font-weight: 500; display: inline-block; }
.sidebar-pos-name { font-size: 24px; font-weight: 700; color: #F56C2D; margin-top: 8px; }
.sidebar-section h4 { font-size: 12px; font-weight: 600; color: #606266; margin: 0 0 6px 0; }
.sidebar-text { font-size: 12px; color: #909399; line-height: 1.6; margin: 0; }
.duty-list { margin: 0; padding-left: 14px; font-size: 12px; color: #909399; line-height: 1.8; }
.duty-list li { list-style: disc; }
.tag-group { display: flex; flex-wrap: wrap; gap: 5px; }
.tag { font-size: 11px; padding: 2px 10px; border-radius: 10px; white-space: nowrap; font-weight: 500; }
.tag-core { background: #FFF0E8; color: #F56C2D; }
.tag-plus { background: #E8F5E9; color: #67C23A; }
.tag-industry { background: #E3F2FD; color: #409EFF; }

.ea-main { flex: 1; min-width: 0; }
.ea-toolbar { padding: 16px 20px 0; }
.tb-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.tb-left { display: flex; flex-direction: column; gap: 1px; }
.ea-title { font-size: 18px; font-weight: 700; color: #303133; margin: 0; }
.ea-en-title { font-size: 11px; color: #909399; font-weight: 400; letter-spacing: 0.3px; }
.ea-subtitle { font-size: 12px; color: #909399; margin-top: 2px; }
.tb-right { display: flex; align-items: center; gap: 10px; }
.legend-bar { display: flex; gap: 24px; padding: 10px 0 14px; border-bottom: 1px solid #F0F0F0; margin-bottom: 10px; }
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 12px; color: #606266; }
.legend-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.col-headers { display: flex; margin-bottom: 6px; padding: 0 16px; }
.ch-item { font-size: 11px; color: #909399; font-weight: 500; text-align: center; letter-spacing: 0.5px; }
.sankey-container { padding: 0 0 12px; margin-bottom: 14px; }
.sankey-container > div:last-child { width: 100% !important; height: 520px !important; }
.sankey-empty {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 80px 20px; gap: 8px; min-height: 360px;
}
.sankey-empty p { font-size: 14px; color: #606266; margin: 0; font-weight: 500; }
.sankey-empty span { font-size: 12px; color: #909399; }
.bottom-stats { display: flex; gap: 12px; }
.bs-card { flex: 1; background: #fff; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); padding: 14px 10px; display: flex; flex-direction: column; align-items: center; gap: 3px; }
.bs-title { font-size: 12px; font-weight: 600; color: #606266; }
.bs-num { font-size: 18px; font-weight: 700; color: #F56C2D; }
.bs-sub { font-size: 11px; color: #909399; text-align: center; }
.card { background: #fff; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }

.empty-state {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 80px 20px; text-align: center;
}
.empty-state h3 { font-size: 18px; color: #303133; margin: 16px 0 8px; }
.empty-state p { font-size: 14px; color: #909399; margin: 0 0 24px; }
</style>
