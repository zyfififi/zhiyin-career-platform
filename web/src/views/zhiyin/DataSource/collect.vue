<template>
  <div class="dc-page">
    <!-- ===== 采集源卡片横向栏 ===== -->
    <div class="dc-cards-row">
      <div class="dc-card dc-add-card" @click="showTask=true">
        <span class="dc-add-icon">+</span>
        <span class="dc-add-label">新建采集任务</span>
      </div>

      <div v-for="(src, i) in sources" :key="i" class="dc-card dc-source-card">
        <button v-if="!src.isAdd" class="dc-close-btn" @click.stop="removeSource(i)">✕</button>
        <div class="dc-src-icon" :style="{ background: src.bg }">
          <svg v-if="src.id==='zl'" width="18" height="18" viewBox="0 0 18 18" fill="none"><rect x="2" y="3" width="14" height="12" rx="2" fill="#fff" opacity="0.9"/><path d="M6 7L9 10L12 7" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <svg v-else-if="src.id==='lp'" width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="6" fill="#fff" opacity="0.9"/><text x="9" y="12" text-anchor="middle" font-size="8" font-weight="700" :fill="src.bg">猎</text></svg>
          <svg v-else-if="src.id==='gw'" width="18" height="18" viewBox="0 0 18 18" fill="none"><rect x="3" y="4" width="12" height="10" rx="1" fill="#fff" opacity="0.9"/><path d="M3 8H15" stroke="#14b8a6" stroke-width="1.2"/></svg>
          <svg v-else-if="src.id==='lg'" width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M3 5L9 2L15 5V13L9 16L3 13V5Z" fill="#fff" opacity="0.9" stroke="#fff" stroke-width="0.5"/><text x="9" y="11" text-anchor="middle" font-size="7" font-weight="700" :fill="src.bg">拉</text></svg>
          <svg v-else-if="src.id==='xs'" width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M5 3V15M13 3V15M3 5H15M3 13H15" stroke="#fff" stroke-width="1.2"/><circle cx="9" cy="9" r="2" fill="#fff"/></svg>
          <svg v-else-if="src.id==='gh'" width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="7" fill="#fff" opacity="0.9"/><text x="9" y="12" text-anchor="middle" font-size="7" font-weight="700" :fill="src.bg">G</text></svg>
          <svg v-else-if="src.id==='hy'" width="18" height="18" viewBox="0 0 18 18" fill="none"><rect x="3" y="3" width="12" height="12" rx="2" fill="#fff" opacity="0.9"/><path d="M5.5 9.5L8 12L12.5 6.5" stroke="#16a34a" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <svg v-else width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="9" cy="9" r="6" fill="#fff" opacity="0.9"/></svg>
        </div>
        <span class="dc-src-name">{{ src.name }}</span>
        <span class="dc-src-desc">{{ src.desc }}</span>
      </div>
    </div>

    <!-- ===== 左右双栏 ===== -->
    <div class="dc-dual">
      <!-- 左侧：数据架构总览 -->
      <div class="dc-left">
        <h3 class="dc-section-title">数据架构总览</h3>
        <div class="dc-arch" :class="{ 'is-playing': flowRunning, 'anim-done': flowDone }">
          <div class="dc-arch-flow" aria-hidden="true">
            <div class="dc-flow-rail"></div>
            <span
              v-for="segment in flowSegments"
              :key="segment.key"
              class="dc-flow-segment"
              :class="{ 'is-active': flowStage >= segment.stage }"
              :style="segment.style"
            ></span>
            <span
              v-for="particle in flowParticles"
              :key="particle.key"
              class="dc-flow-particle"
              :style="particle.style"
            >
              {{ particle.label }}
            </span>
          </div>

          <template v-for="(layer, li) in archLayers" :key="li">
            <div class="dc-arch-layer">
              <div class="dc-arch-tag" :class="{ 'is-active': isLayerActive(layer.name) }" :style="{ background: layer.tagBg, color: layer.tagColor, borderColor: layer.borderColor }">{{ layer.name }}</div>
              <div class="dc-arch-group" :class="{ 'is-active': isLayerActive(layer.name) }" :style="{ borderColor: layer.borderColor }">
                <div class="dc-arch-cards">
                  <span v-for="item in layer.items" :key="item" class="dc-arch-card" :class="{ 'is-active': isLayerActive(layer.name) }" :style="{ background: layer.cardBg, color: layer.cardColor }">
                    <template v-if="layer.icon">{{ layer.icon }}</template>{{ item }}
                  </span>
                </div>
              </div>
            </div>
            <div v-if="li &lt; archLayers.length - 1" class="dc-arch-arrow-row">
              <div></div>
              <div class="dc-arch-arrow" :class="{ 'is-active': isArrowActive(li) }">▲</div>
            </div>
          </template>
        </div>
      </div>

      <!-- 右侧：近期采集记录 -->
      <div class="dc-right">
        <h3 class="dc-section-title">近期采集记录</h3>
        <div class="dc-table-wrap" ref="tableWrapRef">
          <el-table :data="marqueeRecords" :height="tableHeight" :row-class-name="marqueeRowClass" style="width:100%" size="default">
            <el-table-column prop="time" label="采集时间" width="170" />
            <el-table-column label="数据源名称" min-width="150">
              <template #default="{row}"><span class="dc-source-td"><span class="dc-src-dot" :style="{ background: srcColor(row.source) }"></span>{{ row.source }}</span></template>
            </el-table-column>
            <el-table-column prop="type" label="采集类型" width="120" />
            <el-table-column label="任务状态" width="120">
              <template #default="{row}"><span class="dc-status" :class="row.status">{{ row.statusLabel }}</span></template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </div>

    <!-- ===== 新建任务弹窗 ===== -->
    <el-dialog v-model="showTask" title="新建采集任务" :width="480" :close-on-click-modal="false">
      <el-form :model="taskForm" label-width="80px">
        <el-form-item label="数据源"><el-select v-model="taskForm.source" placeholder="请选择数据源" style="width:100%"><el-option v-for="s in sourceOpts" :key="s" :label="s" :value="s" /></el-select></el-form-item>
        <el-form-item label="采集类型"><el-select v-model="taskForm.type" placeholder="请选择采集类型" style="width:100%"><el-option label="岗位数据" value="岗位数据" /><el-option label="技能数据" value="技能数据" /><el-option label="公司数据" value="公司数据" /></el-select></el-form-item>
        <el-form-item label="采集周期"><el-select v-model="taskForm.period" placeholder="请选择采集周期" style="width:100%"><el-option label="一次性" value="一次性" /><el-option label="每日" value="每日" /><el-option label="每周" value="每周" /></el-select></el-form-item>
      </el-form>
      <template #footer><el-button @click="showTask=false">取消</el-button><el-button type="primary" @click="submitTask">确定创建</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
defineOptions({ name: 'ZhiyinDataSourceCollect' })
import { computed, onBeforeUnmount, onMounted, ref, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { zhiyinApi } from '@/apis/zhiyin_api'

const showTask = ref(false)
const taskForm = ref({ source: '', type: '', period: '' })
const submitting = ref(false)

// === 采集源卡片 ===
const sources = ref([])

// 数据源层标准 7 源：新建采集任务下拉栏固定使用，删除卡片不影响下拉
const COLLECT_SOURCES = [
  { id: 'zl', name: '智联招聘', desc: '可采集：岗位、技能、公司', bg: '#3b82f6' },
  { id: 'gw', name: '企业官网', desc: '可采集：公司官网、产品动态', bg: '#14b8a6' },
  { id: 'xs', name: '学术论文', desc: '可采集：论文、前沿研究方向', bg: '#1e40af' },
  { id: 'boss', name: 'boss直聘', desc: '可采集：岗位、技能、公司', bg: '#ef4444' },
  { id: 'nk', name: '牛客网', desc: '可采集：笔试题库、校招信息', bg: '#8b5cf6' },
  { id: 'ss', name: '实习僧', desc: '可采集：实习岗位、校招信息', bg: '#f97316' },
  { id: 'hy', name: '行业报告', desc: '可采集：报告、标准、政策', bg: '#22c55e' },
]

// 前端补充展示的采集源（后端 zhiyin_collection_sources 若未落库时兜底，按 id/name 去重）
const EXTRA_SOURCES = COLLECT_SOURCES.filter(s => s.id !== 'zl')

// 近期采集记录补充的模拟数据（与后端记录合并展示；时间统一 2026-08-28 ~ 09-03，来源为 7 源之一）
const MOCK_RECORDS = [
  { time: '2026年9月3日 18:20', source: '智联招聘', type: '岗位数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年9月3日 15:45', source: '牛客网', type: '技能数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年9月2日 20:32', source: '学术论文', type: '行业数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年9月2日 16:48', source: 'boss直聘', type: '岗位数据', status: 'loading', statusLabel: '采集中' },
  { time: '2026年9月1日 18:20', source: '实习僧', type: '岗位数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年9月1日 11:05', source: '企业官网', type: '公司数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年9月1日 09:15', source: '行业报告', type: '行业数据', status: 'pending', statusLabel: '等待执行' },
  { time: '2026年8月31日 19:40', source: '智联招聘', type: '技能数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月31日 14:22', source: '牛客网', type: '岗位数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月31日 10:07', source: '学术论文', type: '行业数据', status: 'loading', statusLabel: '采集中' },
  { time: '2026年8月30日 17:55', source: 'boss直聘', type: '公司数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月30日 13:30', source: '实习僧', type: '技能数据', status: 'pending', statusLabel: '等待执行' },
  { time: '2026年8月30日 09:18', source: '企业官网', type: '岗位数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月29日 21:18', source: '行业报告', type: '行业数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月29日 15:03', source: '智联招聘', type: '公司数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月29日 10:46', source: '牛客网', type: '技能数据', status: 'loading', statusLabel: '采集中' },
  { time: '2026年8月28日 18:52', source: '学术论文', type: '岗位数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月28日 14:11', source: 'boss直聘', type: '技能数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月28日 10:37', source: '实习僧', type: '岗位数据', status: 'pending', statusLabel: '等待执行' },
  { time: '2026年8月28日 09:26', source: '企业官网', type: '公司数据', status: 'success', statusLabel: '采集完成' },
  { time: '2026年8月28日 08:29', source: '行业报告', type: '行业数据', status: 'success', statusLabel: '采集完成' },
]

const FLOW_STAGE_MAP = {
  '数据源层': 0,
  '数据采集层': 1,
  '数据清洗转换层': 2,
  '数据存储层': 3,
  '上层业务应用层': 4,
}

const flowStage = ref(0)
const flowRunning = ref(false)
const flowDone = ref(false)
const flowTimers = []

const flowSegments = [
  { key: 'source-collect', stage: 1, style: { top: '79%' } },
  { key: 'collect-clean', stage: 2, style: { top: '57%' } },
  { key: 'clean-store', stage: 3, style: { top: '35%' } },
  { key: 'store-app', stage: 4, style: { top: '13%' } },
]

const flowParticles = [
  { key: 'p1', label: '岗位', style: { '--delay': '0ms', '--duration': '8000ms', '--start-left': '42%', '--drift-mid': '-10px', '--drift-end': '18px' } },
  { key: 'p2', label: '技能', style: { '--delay': '900ms', '--duration': '7100ms', '--start-left': '47%', '--drift-mid': '14px', '--drift-end': '-10px' } },
  { key: 'p3', label: '公司', style: { '--delay': '1700ms', '--duration': '6300ms', '--start-left': '52%', '--drift-mid': '-6px', '--drift-end': '12px' } },
  { key: 'p4', label: '论文', style: { '--delay': '2400ms', '--duration': '5600ms', '--start-left': '45%', '--drift-mid': '8px', '--drift-end': '-8px' } },
  { key: 'p5', label: '标准', style: { '--delay': '3100ms', '--duration': '4900ms', '--start-left': '50%', '--drift-mid': '-12px', '--drift-end': '10px' } },
  { key: 'p6', label: 'AI面试', style: { '--delay': '3800ms', '--duration': '4200ms', '--start-left': '48%', '--drift-mid': '9px', '--drift-end': '-12px' } },
]

// 旧来源 -> 7 源映射（后端历史记录里的来源名归一）
const OLD_SRC_MAP = { '拉勾网': '牛客网', 'GitHub招聘': '牛客网', '行业标准': '行业报告', '猎聘': 'boss直聘', 'BOSS直聘': 'boss直聘' }

function fmtTime(t) {
  if (!t) return '—'
  const s = String(t).replace('T', ' ').replace('Z', '').trim()
  const d = new Date(s)
  if (Number.isNaN(d.getTime())) return s.slice(0, 16) || '—'
  const pad = n => String(n).padStart(2, '0')
  return `${d.getFullYear()}年${pad(d.getMonth() + 1)}月${pad(d.getDate())}日 ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

// 时间排序键：兼容 ISO（2026-08-30T10:30:15Z）与中文（2026年9月3日 18:20）两种格式
function timeSortKey(t) {
  if (!t) return 0
  const s = String(t).replace('T', ' ').replace('Z', '').trim()
  const d = new Date(s)
  if (!Number.isNaN(d.getTime())) return d.getTime()
  const m = String(t).match(/(\d{4})年(\d{1,2})月(\d{1,2})日\s*(\d{1,2}):(\d{1,2})/)
  if (m) return new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]).getTime()
  return 0
}

async function loadData() {
  try {
    const data = await zhiyinApi.getCollectionRecords()
    const apiSources = (data.sources || []).map(s => ({
      id: s.id, name: s.name, desc: s.desc || '', bg: s.bg || '#3b82f6'
    }))
    EXTRA_SOURCES.forEach(e => { if (!apiSources.some(s => s.id === e.id || s.name === e.name)) apiSources.push({ ...e }) })
    sources.value = apiSources
    const apiRecords = (data.records || []).map(r => ({
      time: fmtTime(r.time), source: OLD_SRC_MAP[r.source] || r.source || '', type: r.type || '', status: r.status || '', statusLabel: r.statusLabel || ''
    }))
    allRecords.value = [...apiRecords, ...MOCK_RECORDS].sort((a, b) => timeSortKey(b.time) - timeSortKey(a.time))
  } catch { sources.value = EXTRA_SOURCES.map(e => ({ ...e })); allRecords.value = [...MOCK_RECORDS] }
}

// 新建任务下拉栏固定为数据源层 7 源，删除卡片不影响下拉
const sourceOpts = computed(() => COLLECT_SOURCES.map(s => s.name))

async function removeSource(i) {
  const src = sources.value[i]
  try {
    await ElMessageBox.confirm(`是否移除该采集源「${src.name}」？`, '确认移除', { confirmButtonText:'确定', cancelButtonText:'取消', type:'warning' })
    // 仅本地移除卡片展示；数据源层 7 源始终保留，不影响新建采集任务下拉与采集
    sources.value.splice(i, 1)
    ElMessage.success('已移除')
  } catch { /* cancelled */ }
}

// === 数据架构层 ===
const archLayers = [
  { name:'上层业务应用层', tagBg:'#e6f2ff', tagColor:'#1976D2', borderColor:'#b8d8ff', cardBg:'#F7FAFF', cardColor:'#1976D2', icon:'', items:['岗位发现与定义','岗位全景图谱','人岗匹配','智能AI面试','数据分析报表'] },
  { name:'数据存储层', tagBg:'#fff2e0', tagColor:'#F2A23C', borderColor:'#ffdbb3', cardBg:'#FFFBF5', cardColor:'#F2A23C', icon:'💾', items:['岗位库','技能库','公司库'] },
  { name:'数据清洗转换层', tagBg:'#f4e9fa', tagColor:'#7B1FA2', borderColor:'#dcc7e8', cardBg:'#FBF5FD', cardColor:'#7B1FA2', icon:'', items:['数据去重','数据清洗','格式转换','实体识别','数据标准化'] },
  { name:'数据采集层', tagBg:'#e6f8e6', tagColor:'#388E3C', borderColor:'#b8e6b8', cardBg:'#F5FBF5', cardColor:'#388E3C', icon:'', items:['网络爬虫','API接口','数据抓取','定时调度','增量采集'] },
  { name:'数据源层', tagBg:'#e6f2ff', tagColor:'#1976D2', borderColor:'#b8d8ff', cardBg:'#F7FAFF', cardColor:'#1976D2', icon:'', items:['智联招聘','企业官网','学术论文','boss直聘','牛客网','实习僧','行业报告'] },
]

function isLayerActive(name) {
  // 动画结束后保持亮色（flowDone），动画过程中按 flowStage 从下往上点亮
  return flowDone.value || (flowRunning.value && flowStage.value >= (FLOW_STAGE_MAP[name] ?? 0))
}

function isArrowActive(li) {
  const upperLayer = archLayers[li]
  if (!upperLayer) return false
  return flowDone.value || (flowRunning.value && flowStage.value >= (FLOW_STAGE_MAP[upperLayer.name] ?? 0))
}

function clearFlowTimers() {
  while (flowTimers.length) {
    clearTimeout(flowTimers.pop())
  }
}

function playFlowAnimation() {
  clearFlowTimers()
  flowStage.value = 0
  flowRunning.value = false
  flowDone.value = false
  // 从下往上依次点亮：数据源层 → 数据采集层 → 数据清洗转换层 → 数据存储层 → 上层业务应用层
  const steps = [
    { delay: 0, stage: 0 },
    { delay: 1200, stage: 1 },
    { delay: 2600, stage: 2 },
    { delay: 4000, stage: 3 },
    { delay: 5400, stage: 4 },
  ]
  nextTick(() => {
    flowRunning.value = true
    steps.forEach(step => {
      const timer = setTimeout(() => { flowStage.value = step.stage }, step.delay)
      flowTimers.push(timer)
    })
    // 五层全部点亮后（总时长约 8.2s）：小球已自然升至顶端消失，保持亮色，结束流动动画
    const doneTimer = setTimeout(() => {
      flowStage.value = 4
      flowDone.value = true
      flowRunning.value = false
    }, 8200)
    flowTimers.push(doneTimer)
  })
}

// === 采集记录 ===
const allRecords = ref([])
const tableHeight = ref(400)
const tableWrapRef = ref(null)

function srcColor(s) { const src = COLLECT_SOURCES.find(x => x.name === s); return src ? src.bg : '#ccc' }

// 右侧卡片与左侧【数据架构总览】等高：测量左侧高度，表格内部滚动（标题固定、不产生页面全局滚动）
function syncRecordPanelHeight() {
  const left = document.querySelector('.dc-left')
  const right = document.querySelector('.dc-right')
  const wrap = document.querySelector('.dc-table-wrap')
  if (left && right) right.style.height = `${left.offsetHeight}px`
  if (wrap) tableHeight.value = wrap.clientHeight
}

// 无缝循环滚动：数据复制一份，滚到第一份末尾即回到起点；斑马纹按原记录位置取奇偶，保证衔接处颜色一致
const marqueeRecords = computed(() => [...allRecords.value, ...allRecords.value])
function marqueeRowClass({ rowIndex }) {
  // 与 Element Plus 原 stripe 一致：奇数行着色；按原记录位置取奇偶，循环衔接处颜色一致
  const n = allRecords.value.length || 1
  return (rowIndex % n) % 2 === 1 ? 'marq-stripe' : ''
}

// 表体自动向上滚动（无需手动拖动），悬停时暂停
let autoScrollRaf = null
let autoScrollPaused = false
let autoScrollLast = 0
const AUTO_SCROLL_SPEED = 40 // px/s

function autoScrollTick(ts) {
  const scroller = tableWrapRef.value?.querySelector('.el-scrollbar__wrap')
  if (scroller && !autoScrollPaused) {
    const max = scroller.scrollHeight - scroller.clientHeight
    if (max > 0) {
      if (!autoScrollLast) autoScrollLast = ts
      const dt = (ts - autoScrollLast) / 1000
      autoScrollLast = ts
      const seam = scroller.scrollHeight / 2 // 第一份数据的末尾位置，此处内容与起点一致，可无缝重置
      if (scroller.scrollTop >= seam) {
        scroller.scrollTop = 0
      } else {
        scroller.scrollTop = Math.min(scroller.scrollTop + AUTO_SCROLL_SPEED * dt, seam)
      }
    }
  }
  autoScrollRaf = requestAnimationFrame(autoScrollTick)
}

function startAutoScroll() {
  stopAutoScroll()
  autoScrollLast = 0
  autoScrollRaf = requestAnimationFrame(autoScrollTick)
}

function stopAutoScroll() {
  if (autoScrollRaf) { cancelAnimationFrame(autoScrollRaf); autoScrollRaf = null }
}

const pauseScroll = () => { autoScrollPaused = true }
const resumeScroll = () => { autoScrollPaused = false }

async function submitTask() {
  if (submitting.value) return
  submitting.value = true
  try {
    const src = COLLECT_SOURCES.find(x => x.name === taskForm.value.source)
    if (!src) { ElMessage.error('请选择有效的数据源'); return }
    await zhiyinApi.createCollectionTask({ source_id: src.id, type: taskForm.value.type })
    ElMessage.success('采集任务已创建')
    showTask.value = false
    taskForm.value = { source:'', type:'', period:'' }
    await loadData()
  } catch(e) { ElMessage.error(e?.response?.data?.detail || '操作失败') }
  finally { submitting.value = false }
}

onMounted(async () => {
  await loadData()
  playFlowAnimation()
  await nextTick()
  syncRecordPanelHeight()
  startAutoScroll()
  if (tableWrapRef.value) {
    tableWrapRef.value.addEventListener('mouseenter', pauseScroll)
    tableWrapRef.value.addEventListener('mouseleave', resumeScroll)
  }
  window.addEventListener('resize', syncRecordPanelHeight)
})

onBeforeUnmount(() => {
  clearFlowTimers()
  stopAutoScroll()
  if (tableWrapRef.value) {
    tableWrapRef.value.removeEventListener('mouseenter', pauseScroll)
    tableWrapRef.value.removeEventListener('mouseleave', resumeScroll)
  }
  window.removeEventListener('resize', syncRecordPanelHeight)
})
</script>

<style scoped>
.dc-page { padding:8px 32px 32px; background:#fff; min-height:calc(100vh - 120px); }

/* ===== 采集源卡片栏 ===== */
.dc-cards-row { display:flex; gap:14px; margin-bottom:24px; margin-top:20px; overflow-x:auto; padding-bottom:4px; }
.dc-card { position:relative; width:150px; min-width:150px; height:110px; border-radius:12px; border:1px solid #F0F0F2; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:6px; cursor:pointer; background:#fff; transition:box-shadow 0.2s; }
.dc-card:hover { box-shadow:0 2px 10px rgba(0,0,0,0.06); }
.dc-add-card { border:2px dashed #F2A23C; background:#FFFAF0; gap:4px; }
.dc-add-icon { width:36px; height:36px; border-radius:50%; background:#F2A23C; color:#fff; font-size:20px; font-weight:300; display:flex; align-items:center; justify-content:center; }
.dc-add-label { font-size:12px; color:#F2A23C; font-weight:500; }
.dc-close-btn { position:absolute; top:4px; right:4px; width:18px; height:18px; border-radius:50%; border:none; background:#F56C6C; color:#fff; font-size:10px; cursor:pointer; display:flex; align-items:center; justify-content:center; padding:0; line-height:1; opacity:0; transition:opacity 0.2s; }
.dc-source-card:hover .dc-close-btn { opacity:1; }
.dc-src-icon { width:36px; height:36px; border-radius:8px; display:flex; align-items:center; justify-content:center; }
.dc-src-name { font-size:13px; font-weight:600; color:#1D1D1F; }
.dc-src-desc { font-size:10px; color:#8E8E93; text-align:center; line-height:1.3; }

/* ===== 左右双栏 ===== */
.dc-dual { display:flex; gap:24px; }
.dc-left { flex:1; min-width:0; background:#FAFAFC; border:1px solid #F0F0F2; border-radius:12px; padding:20px 24px; }
.dc-right { flex:1; min-width:0; display:flex; flex-direction:column; background:#FAFAFC; border:1px solid #F0F0F2; border-radius:12px; padding:20px 24px; }
.dc-section-title { font-size:15px; font-weight:600; color:#1D1D1F; margin:0 0 16px; flex-shrink:0; }

/* ===== 数据架构图 ===== */
.dc-arch {
  position:relative;
  display:flex;
  flex-direction:column;
}

.dc-arch-flow {
  position:absolute;
  left:156px;
  right:0;
  top:0;
  bottom:0;
  pointer-events:none;
  z-index:0;
}

.dc-flow-rail {
  position:absolute;
  left:50%;
  top:10px;
  bottom:10px;
  width:2px;
  transform:translateX(-50%);
  background:linear-gradient(180deg, rgba(24, 144, 255, 0.08), rgba(24, 144, 255, 0.35), rgba(242, 162, 60, 0.35), rgba(24, 144, 255, 0.08));
  box-shadow:0 0 18px rgba(24, 144, 255, 0.18);
}

.dc-flow-segment {
  position:absolute;
  left:50%;
  width:54px;
  height:18px;
  margin-left:-27px;
  border-radius:999px;
  background:linear-gradient(90deg, rgba(24,144,255,0), rgba(24,144,255,0.28), rgba(242,162,60,0.72), rgba(24,144,255,0.28), rgba(24,144,255,0));
  filter:blur(0.2px);
  opacity:0.18;
  transform:translateY(-50%) scaleX(0.65);
  transition:opacity 0.35s ease, transform 0.35s ease;
}

.dc-flow-segment.is-active {
  opacity:1;
  transform:translateY(-50%) scaleX(1);
  box-shadow:0 0 16px rgba(242, 162, 60, 0.55);
}

.dc-flow-particle {
  position:absolute;
  left:var(--start-left);
  top:84%;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  min-width:48px;
  height:24px;
  padding:0 10px;
  border-radius:999px;
  background:rgba(255,255,255,0.96);
  border:1px solid rgba(24, 144, 255, 0.22);
  color:#1976D2;
  font-size:11px;
  font-weight:600;
  letter-spacing:0;
  box-shadow:0 4px 14px rgba(25,118,210,0.12);
  opacity:0;
  animation:dc-flow-rise var(--duration) linear var(--delay) 1 forwards;
}

.dc-arch.is-playing .dc-flow-particle {
  animation-play-state:running;
}

.dc-arch:not(.is-playing) .dc-flow-particle {
  animation-play-state:paused;
}

.dc-arch-layer {
  position:relative;
  z-index:1;
  display:grid;
  grid-template-columns:132px minmax(0, 1fr);
  gap:24px;
  align-items:center;
}

.dc-arch-tag {
  font-size:12px;
  font-weight:600;
  padding:14px 18px;
  border-radius:8px;
  text-align:center;
  white-space:nowrap;
  box-sizing:border-box;
  border:1px solid transparent;
  transition:box-shadow 0.35s ease, transform 0.35s ease, border-color 0.35s ease, filter 0.6s ease, opacity 0.6s ease;
}

.dc-arch-group {
  border:2px dashed;
  border-radius:12px;
  padding:16px 24px;
  width:100%;
  box-sizing:border-box;
  transition:box-shadow 0.35s ease, transform 0.35s ease, border-color 0.35s ease, background 0.35s ease, filter 0.6s ease, opacity 0.6s ease;
}

.dc-arch-cards { display:flex; flex-wrap:wrap; gap:10px; justify-content:center; }
.dc-arch-card { font-size:12px; padding:6px 18px; border-radius:18px; white-space:nowrap; transition:box-shadow 0.35s ease, transform 0.35s ease, filter 0.6s ease, opacity 0.6s ease; }

.dc-arch-tag.is-active,
.dc-arch-group.is-active,
.dc-arch-card.is-active {
  box-shadow:0 0 0 1px rgba(24,144,255,0.08), 0 10px 24px rgba(24,144,255,0.08);
}

.dc-arch-group.is-active {
  transform:translateY(-1px);
}

.dc-arch-tag.is-active {
  transform:translateY(-1px);
}

.dc-arch-card.is-active {
  transform:translateY(-1px);
}

.dc-arch-arrow-row {
  position:relative;
  z-index:1;
  display:grid;
  grid-template-columns:132px minmax(0, 1fr);
  gap:24px;
  margin:2px 0 4px;
}

.dc-arch-arrow {
  justify-self:center;
  align-self:center;
  width:34px;
  height:34px;
  display:flex;
  align-items:center;
  justify-content:center;
  border-radius:50%;
  color:#C0C4CC;
  font-size:10px;
  line-height:1;
  background:rgba(255,255,255,0.84);
  border:1px solid rgba(192,196,204,0.36);
  transition:color 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease, transform 0.35s ease, background 0.35s ease, opacity 0.6s ease;
}

.dc-arch-arrow.is-active {
  color:#F2A23C;
  border-color:rgba(242,162,60,0.42);
  background:#fff7eb;
  box-shadow:0 0 0 1px rgba(242,162,60,0.12), 0 8px 20px rgba(242,162,60,0.12);
  transform:scale(1.05);
  opacity:1;
}

/* ===== 逐层点亮动画：初始全部置灰，小球上浮至某层时移除置灰恢复原色 ===== */
.dc-arch-tag:not(.is-active),
.dc-arch-group:not(.is-active),
.dc-arch-card:not(.is-active),
.dc-arch-arrow:not(.is-active) {
  filter:grayscale(1) brightness(0.86);
  opacity:0.4;
}

.dc-arch-tag.is-active,
.dc-arch-group.is-active,
.dc-arch-card.is-active {
  filter:grayscale(0) brightness(1);
  opacity:1;
}

/* 五层全部点亮结束后：漂浮小球与流动轨道消失，保留已点亮的彩色架构图 */
.dc-arch.anim-done .dc-flow-rail,
.dc-arch.anim-done .dc-flow-segment,
.dc-arch.anim-done .dc-flow-particle {
  display:none;
}

@keyframes dc-flow-rise {
  0% {
    opacity:0;
    top:85%;
    transform:translateX(calc(-50% + var(--drift-mid, 0px))) scale(0.78);
  }
  10% { opacity:1; }
  25% {
    top:67%;
    transform:translateX(calc(-50% + var(--drift-start, 0px))) scale(0.92);
  }
  50% {
    top:47%;
    transform:translateX(calc(-50% + var(--drift-mid, 0px))) scale(1);
  }
  75% {
    top:24%;
    transform:translateX(calc(-50% + var(--drift-end, 0px))) scale(1.04);
    opacity:1;
  }
  100% {
    top:7%;
    transform:translateX(calc(-50% + var(--drift-end, 0px))) scale(1.08);
    opacity:0;
  }
}

/* ===== 采集记录表格 ===== */
.dc-table-wrap { flex:1; min-height:0; overflow:hidden; }
/* 行间距均匀、略加高，消除内部大片空白 */
.dc-table-wrap :deep(.el-table__body tr td) {
  padding-top: 12px;
  padding-bottom: 12px;
}
/* 无缝循环：斑马纹按原记录位置奇偶着色（与原有 stripe 视觉一致），保证循环衔接处一致 */
.dc-table-wrap :deep(.el-table__body tr.marq-stripe td.el-table__cell) {
  background: var(--el-fill-color-lighter);
}
/* 自动滚动，无需手动拖动，隐藏滚动条 */
.dc-table-wrap :deep(.el-scrollbar__bar.is-vertical) { display:none; }
.dc-source-td { display:flex; align-items:center; gap:6px; }
.dc-src-dot { width:8px; height:8px; border-radius:50%; flex-shrink:0; }
.dc-status { display:inline-block; font-size:11px; font-weight:500; padding:2px 10px; border-radius:8px; }
.dc-status.success { background:#E8F5E9; color:#67C23A; }
.dc-status.loading { background:#E8F4FD; color:#409EFF; }
.dc-status.pending { background:#FFF0E0; color:#F2A23C; }
</style>
