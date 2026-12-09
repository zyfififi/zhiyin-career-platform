<template>
  <div class="salary-card card">
    <div class="salary-header">
      <h3>薪资分析 <span class="salary-sub">（总市场薪酬水平）</span></h3>
    </div>

    <div class="salary-grid">
      <!-- 左：柱状图 -->
      <div class="salary-col">
        <div class="salary-col-hd">总体平均薪资趋势 <span class="salary-unit">（单位：万元）</span></div>
        <div ref="barRef" class="salary-chart"></div>
      </div>

      <!-- 右：饼图 + 图例（横排：饼图 左侧，图例 右侧） -->
      <div class="salary-col">
        <div class="salary-col-hd">
          薪资区间分布
          <span v-if="hasRanges" class="salary-total-inline">占比分布</span>
        </div>
        <div class="salary-ring-wrap">
          <div class="salary-ring-canvas">
            <div ref="ringRef" class="salary-chart-ring"></div>
          </div>
          <div class="ring-legend">
            <div
              v-for="(r, idx) in ranges"
              :key="idx"
              class="ring-legend-item"
              :class="{ active: hoveredIdx === idx }"
              @mouseenter="hoveredIdx = idx"
              @mouseleave="hoveredIdx = null"
            >
              <span class="ring-legend-dot" :style="{ background: COLORS[idx] }"></span>
              <span class="ring-legend-label">{{ r.label }}</span>
              <span class="ring-legend-pct">{{ r.percent }}%</span>
            </div>
            <div v-if="!hasRanges" class="ring-legend-empty">暂无薪资区间数据</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  // 兼容两种入参形态：
  //   1) { data: number[], periods: string[] } （DB 当前实际形态）
  //   2) { '2023H1': 18, '2023H2': 20, ... }  （历史散列形态）
  salaryTrend:  { type: Object, default: () => ({}) },
  // 兼容两种形态：
  //   1) [{ range: '15-25k', percent: 18 }, ...]（DB 当前实际形态）
  //   2) [{ min: 10000, max: 25000, count: 38, topCities: [...] }, ...]（历史形态）
  salaryRanges: { type: Array,  default: () => [] },
})

const barRef  = ref(null)
const ringRef = ref(null)
let barInstance  = null
let ringInstance = null
const hoveredIdx = ref(null)
let resizeObs = null

// 配色：粉 / 橙 / 蓝 明亮色系 — 6 档递增
const COLORS = ['#FFB6C9', '#FFA179', '#FFD194', '#F56C2D', '#6FB1FF', '#B289FF']

// === 薪资趋势：归一到 {period, value}[] ===
// 优先 data/periods 数组形态；否则遍历 Object.entries；最终按 H1/H2 排序
const trendPairs = computed(() => {
  const t = props.salaryTrend || {}
  if (Array.isArray(t.data) && Array.isArray(t.periods) && t.data.length === t.periods.length) {
    return t.periods.map((p, i) => ({ period: p, value: Number(t.data[i] ?? 0) }))
  }
  // 散列形态
  return Object.entries(t)
    .filter(([_, v]) => typeof v === 'number')
    .map(([period, value]) => ({ period, value: Number(value) }))
    .sort((a, b) => a.period.localeCompare(b.period))
})

// === 薪资区间：归一到 {label, percent, count?}[] ===
// 优先 {range, percent} 形态；否则从 {min, max, count} 派生 label 与 percent
const hasRanges = computed(() => props.salaryRanges.length > 0)

const ranges = computed(() => {
  const total = props.salaryRanges.reduce((s, r) => s + (r.count || 0), 0)
  return props.salaryRanges.map((r, i) => {
    if (r.range != null) {
      // {range, percent} 形态
      return {
        label: r.range,
        percent: Number(r.percent ?? 0),
        count: r.count ?? 0,
        color: COLORS[i % COLORS.length],
        topCities: r.topCities || [],
      }
    }
    // {min, max, count} 形态
    const label = fmtRange(r)
    const percent = total > 0 ? Math.round((r.count / total) * 1000) / 10 : 0
    return {
      label,
      percent,
      count: r.count || 0,
      color: COLORS[i % COLORS.length],
      topCities: r.topCities || [],
    }
  })
})

function fmtRange(r) {
  const max = r.max == null ? '50K+' : (r.max >= 10000 ? `${r.max / 1000}K` : `${r.max}K`)
  const min = r.min >= 10000 ? `${r.min / 1000}K` : (r.min === 0 ? '10K以下' : `${r.min / 1000}K`)
  return min === '10K以下' ? '10K以下' : `${min}~${max}`
}

// ===== 柱状图 =====
function renderBar() {
  if (!barRef.value) return
  if (barInstance) { barInstance.dispose(); barInstance = null }
  barInstance = echarts.init(barRef.value)
  const data = trendPairs.value
  const values = data.map(d => d.value)
  const maxVal = Math.max(...values, 30)
  if (values.every(v => !v)) {
    barRef.value.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#C0C4CC;font-size:13px">暂无薪资趋势数据</div>'
    return
  }
  barInstance.setOption({
    grid: { top: 28, right: 12, bottom: 28, left: 42 },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(50, 50, 60, 0.92)',
      borderWidth: 0,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: p => `${p[0].name}<br/><b style="color:#F56C2D">${p[0].value} 万元</b>`,
    },
    xAxis: {
      type: 'category',
      data: data.map(d => d.period),
      axisLine: { lineStyle: { color: '#DCDFE6' } },
      axisTick: { show: false },
      axisLabel: { color: '#909399', fontSize: 11 },
    },
    yAxis: {
      type: 'value',
      max: Math.ceil(maxVal / 10) * 10 + 10,
      splitLine: { lineStyle: { color: '#F0F0F0', type: 'dashed' } },
      axisLabel: { color: '#909399', fontSize: 11 },
    },
    series: [{
      type: 'bar',
      data: values,
      barWidth: '52%',
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#FFB07A' },
          { offset: 1, color: '#F56C2D' },
        ]),
      },
      label: {
        show: true, position: 'top', color: '#F56C2D', fontSize: 11, fontWeight: 600,
        formatter: '{c}',
      },
    }],
  })
}

// ===== 饼图（实心，扇区内显示百分比） =====
function renderRing() {
  if (!ringRef.value) return
  if (ringInstance) { ringInstance.dispose(); ringInstance = null }
  if (!hasRanges.value) {
    ringRef.value.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#C0C4CC;font-size:13px">暂无数据</div>'
    return
  }
  ringInstance = echarts.init(ringRef.value)
  const data = ranges.value.map(r => ({
    name: r.label,
    value: r.percent,
    itemStyle: { color: r.color },
    percent: r.percent,
    topCities: r.topCities,
  }))
  ringInstance.setOption({
    tooltip: {
      trigger: 'item',
      backgroundColor: '#FFFFFF',
      borderColor: '#F0F0F0',
      borderWidth: 1,
      padding: [10, 14],
      extraCssText: 'box-shadow: 0 6px 20px rgba(15, 23, 42, 0.10); border-radius: 10px;',
      textStyle: { color: '#303133', fontSize: 13 },
      formatter: p => {
        const cities = (p.data.topCities || []).join('、')
        return `<div style="font-size:15px;font-weight:700;color:#303133;line-height:1.4">${p.name}</div>` +
               `<div style="font-size:13px;color:#F56C2D;font-weight:600;margin-top:4px">${cities || '—'}</div>` +
               `<div style="font-size:12px;color:#909399;margin-top:4px">占比 ${p.data.percent}%</div>`
      },
    },
    series: [{
      type: 'pie',
      radius: '88%',
      center: ['50%', '50%'],
      avoidLabelOverlap: true,
      label: {
        show: true,
        position: 'inside',
        formatter: p => p.data.percent < 6 ? '' : `${p.data.percent}%`,
        color: '#3D2C1F',
        fontSize: p => {
          if (p.data.percent >= 25) return 15
          if (p.data.percent >= 15) return 13
          if (p.data.percent >= 10) return 12
          return 11
        },
        fontWeight: 800,
        textShadowColor: 'rgba(255, 255, 255, 0.55)',
        textShadowBlur: 4,
      },
      labelLine: { show: false },
      itemStyle: {
        borderColor: '#FFFFFF',
        borderWidth: 2,
      },
      data,
      emphasis: {
        scale: true, scaleSize: 4,
        itemStyle: { shadowBlur: 12, shadowColor: 'rgba(0,0,0,0.12)' },
      },
    }],
  })
  bindRingHover()
}

function bindRingHover() {
  if (!ringInstance) return
  ringInstance.on('mouseover', { seriesIndex: 0 }, e => {
    hoveredIdx.value = ranges.value.findIndex(r => r.label === e.name)
  })
  ringInstance.on('mouseout', { seriesIndex: 0 }, () => { hoveredIdx.value = null })
}

onMounted(async () => {
  await nextTick()
  renderBar()
  renderRing()
  resizeObs = new ResizeObserver(() => { barInstance?.resize(); ringInstance?.resize() })
  if (barRef.value)  resizeObs.observe(barRef.value)
  if (ringRef.value) resizeObs.observe(ringRef.value)
})
onUnmounted(() => {
  resizeObs?.disconnect()
  barInstance?.dispose()
  ringInstance?.dispose()
})
watch(() => [props.salaryTrend, props.salaryRanges], () => {
  nextTick(() => { renderBar(); renderRing() })
}, { deep: true })
</script>

<style scoped>
.salary-card { padding: 24px 28px; }
.salary-header { margin-bottom: 16px; }
.salary-header h3 { margin: 0; font-size: 18px; font-weight: 700; color: #303133; }
.salary-sub { font-size: 13px; color: #909399; font-weight: 400; margin-left: 6px; }

/* 两列等高对齐：左柱图、右环+图例 */
.salary-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; min-height: 360px; }
.salary-col { display: flex; flex-direction: column; min-width: 0; }
.salary-col-hd { font-size: 14px; font-weight: 600; color: #303133; margin-bottom: 12px; }
.salary-unit { font-size: 12px; color: #909399; font-weight: 400; margin-left: 4px; }
.salary-total-inline {
  margin-left: 8px;
  font-size: 12px;
  font-weight: 400;
  color: #909399;
}
.salary-chart { width: 100%; height: 320px; }

/* 右侧布局：环 + 图例 横排，图例窄列 */
.salary-ring-wrap { display: grid; grid-template-columns: 1fr 160px; gap: 12px; align-items: stretch; }
.salary-ring-canvas { position: relative; min-width: 0; height: 320px; }
.salary-chart-ring { width: 100%; height: 320px; }

/* 中心数字 */
.ring-center {
  position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
  text-align: center; pointer-events: none;
}
.ring-center-label { font-size: 11px; color: #909399; }
.ring-center-val { font-size: 16px; font-weight: 700; color: #303133; margin-top: 2px; }

/* 饼图中心数字 — 已不再使用（移到标题下） */

/* 图例：竖排，紧凑 */
.ring-legend { display: flex; flex-direction: column; gap: 4px; padding: 4px 0; min-width: 0; }
.ring-legend-item {
  display: flex; align-items: center; gap: 6px; font-size: 11px; color: #606266;
  padding: 5px 6px; border-radius: 6px; cursor: pointer;
  transition: background 0.15s ease;
}
.ring-legend-item:hover, .ring-legend-item.active { background: #FFF8F2; }
.ring-legend-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.ring-legend-label { font-weight: 500; color: #303133; flex-shrink: 0; }
.ring-legend-pct { color: #F56C2D; font-weight: 600; margin-left: auto; }
.ring-legend-count { color: #909399; font-size: 10px; min-width: 38px; text-align: right; }
.ring-legend-empty { color: #C0C4CC; font-size: 12px; padding: 12px 6px; text-align: center; }
</style>