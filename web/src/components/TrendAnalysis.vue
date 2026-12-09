<template>
  <div class="trend-card card">
    <h3 class="trend-title">岗位趋势分析</h3>
    <div class="trend-grid">
      <div class="trend-left">
        <div class="trend-hd">岗位需求趋势 <span class="trend-unit">（单位：需求量）</span></div>
        <div ref="chartRef" class="trend-chart"></div>
      </div>
      <div class="trend-right">
        <div class="trend-hd">
          <el-icon :size="16" color="#F56C2D"><DataLine /></el-icon>
          <span>趋势解读</span>
        </div>
        <ul class="trend-points">
          <li v-for="(h, i) in highlights" :key="i">
            <span class="trend-bullet" />
            <span class="trend-text">{{ h }}</span>
          </li>
        </ul>
        <div class="trend-alg">
          <span class="trend-alg-label">算法：</span>
          <span class="trend-alg-val">{{ algorithm }}</span>
        </div>
      </div>
    </div>
    <div class="trend-footer">数据来源：多源招聘数据 + AI 模型分析 · 仅供参考</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { DataLine } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

const props = defineProps({
  // 兼容两种形态：
  //   1) { '2023': 5620, ... }（散列）
  //   2) { data: number[], years: string[] }（数组）
  demandTrend:   { type: Object, default: () => ({}) },
  // 兼容两种形态：
  //   1) { year, demand, algorithm, highlights }
  //   2) { drivers, outlook, confidence, nextYearGrowth }
  trendForecast: { type: Object, default: () => ({}) },
})

const chartRef = ref(null)
let instance = null
let resizeObs = null

// 历史点：优先 {data, years} 数组形态，否则按 { '2023': 值, ... } 散列遍历
const historyPoints = computed(() => {
  const t = props.demandTrend || {}
  if (Array.isArray(t.data) && Array.isArray(t.years) && t.data.length === t.years.length) {
    return t.years.map((y, i) => ({ year: String(y), val: Number(t.data[i] ?? 0) }))
  }
  return Object.entries(t)
    .filter(([, v]) => typeof v === 'number' && Number.isFinite(v))
    .map(([year, val]) => ({ year, val: Number(val) }))
    .sort((a, b) => a.year.localeCompare(b.year))
})

// 预测点：优先 {year, demand}；否则用 {nextYearGrowth} 基于最后一年外推（如 2026 → 2027 预测）
const forecastPoint = computed(() => {
  const fc = props.trendForecast || {}
  if (fc.year != null && fc.demand != null) {
    return { year: `${fc.year}预测`, val: Number(fc.demand) }
  }
  const last = historyPoints.value[historyPoints.value.length - 1]
  if (last && typeof fc.nextYearGrowth === 'number') {
    const nextYear = String(Number(last.year) + 1)
    return { year: `${nextYear}预测`, val: Math.round(last.val * (1 + fc.nextYearGrowth)) }
  }
  return null
})

// 构造图表数据：历史点 + 1 个预测点（虚线连接）
const chartData = computed(() => {
  const hist = historyPoints.value.map(p => ({ ...p, type: '历史' }))
  if (forecastPoint.value) hist.push({ ...forecastPoint.value, type: '预测' })
  return hist
})

const algorithm = computed(() => props.trendForecast?.algorithm || '时间序列回归 + 行业信号加权')
const highlights = computed(() => {
  const fc = props.trendForecast || {}
  if (Array.isArray(fc.highlights) && fc.highlights.length) return fc.highlights
  // {drivers, outlook, confidence} 形态：由 drivers 生成解读
  const hs = (fc.drivers || []).slice(0, 3).map(d => `行业驱动力：${d}`)
  if (fc.outlook === 'rising') hs.push('未来一年需求预计保持上升')
  else if (fc.outlook === 'stable') hs.push('未来一年需求预计保持稳定')
  else if (fc.outlook === 'falling') hs.push('未来一年需求预计有所回落')
  return hs
})

function render() {
  if (!chartRef.value) return
  const data = chartData.value
  if (!data.length) {
    if (instance) { instance.dispose(); instance = null }
    chartRef.value.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#C0C4CC;font-size:13px">暂无趋势数据</div>'
    return
  }
  if (instance) { instance.dispose(); instance = null }
  instance = echarts.init(chartRef.value)
  const years = data.map(d => d.year)
  const values = data.map(d => d.val)
  const lastIdx = data.length - 1
  const splitIdx = data.length - 2   // 倒数第 2 个点：虚线从这里开始

  instance.setOption({
    grid: { top: 30, right: 30, bottom: 36, left: 50 },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(50, 50, 60, 0.92)',
      borderWidth: 0,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: p => {
        const item = data[p[0].dataIndex]
        const tag = item.type === '预测' ? ' <span style="color:#F56C2D">·预测</span>' : ''
        return `${item.year}${tag}<br/><b style="color:#F56C2D">${item.val.toLocaleString()}</b>`
      },
    },
    xAxis: {
      type: 'category',
      data: years,
      boundaryGap: false,
      axisLine: { lineStyle: { color: '#DCDFE6' } },
      axisTick: { show: false },
      axisLabel: { color: '#909399', fontSize: 11 },
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: '#F0F0F0', type: 'dashed' } },
      axisLabel: {
        color: '#909399', fontSize: 11,
        formatter: v => v >= 1000 ? `${Math.round(v / 1000)}k` : v,
      },
    },
    series: [
      {
        // 历史段：实线（只画到 splitIdx — 包含该点；splitIdx+1 开始为 null）
        type: 'line',
        data: values.map((v, i) => (i <= splitIdx ? v : null)),
        smooth: true,
        symbol: 'circle',
        symbolSize: i => (i === splitIdx ? 8 : 6),
        lineStyle: { color: '#F56C2D', width: 2.5, type: 'solid' },
        itemStyle: { color: '#F56C2D' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 108, 45, 0.30)' },
            { offset: 1, color: 'rgba(245, 108, 45, 0.02)' },
          ]),
        },
        label: {
          show: true, position: 'top', color: '#F56C2D', fontSize: 11, fontWeight: 600,
          formatter: p => p.value >= 1000 ? `${Math.round(p.value / 1000)}k` : p.value,
        },
      },
      // 预测段：从 splitIdx 起到 lastIdx，纯虚线
      {
        type: 'line',
        data: values.map((v, i) => (i >= splitIdx ? v : null)),
        smooth: false,
        symbol: 'circle',
        symbolSize: i => (i === lastIdx ? 10 : 8),
        lineStyle: { color: '#F56C2D', width: 2.5, type: 'dashed' },
        itemStyle: { color: '#F56C2D' },
        label: {
          show: true, position: 'top', color: '#F56C2D', fontSize: 11, fontWeight: 600,
          formatter: p => p.value >= 1000 ? `${Math.round(p.value / 1000)}k` : p.value,
        },
        z: 2,
      },
    ],
  })
}

onMounted(async () => {
  await nextTick()
  render()
  resizeObs = new ResizeObserver(() => instance?.resize())
  if (chartRef.value) resizeObs.observe(chartRef.value)
})
onUnmounted(() => { resizeObs?.disconnect(); instance?.dispose() })
watch(() => [props.demandTrend, props.trendForecast], () => nextTick(render), { deep: true })
</script>

<style scoped>
.trend-card { padding: 24px 28px; }
.trend-title { margin: 0 0 18px; font-size: 18px; font-weight: 700; color: #303133; }
.trend-grid { display: grid; grid-template-columns: 1.4fr 1fr; gap: 28px; align-items: center; min-height: 320px; }
.trend-hd { font-size: 14px; font-weight: 600; color: #303133; margin-bottom: 12px; display: flex; align-items: center; gap: 6px; }
.trend-unit { font-size: 12px; color: #909399; font-weight: 400; margin-left: 4px; }
.trend-chart { width: 100%; height: 320px; }
.trend-right { display: flex; flex-direction: column; gap: 12px; }

.trend-points { list-style: none; padding: 0; margin: 0 0 16px; display: flex; flex-direction: column; gap: 12px; }
.trend-points li { display: flex; gap: 10px; align-items: flex-start; font-size: 13px; color: #606266; line-height: 1.7; }
.trend-bullet {
  flex-shrink: 0; width: 6px; height: 6px; border-radius: 50%; background: #F56C2D; margin-top: 8px;
}
.trend-text { flex: 1; }

.trend-alg {
  margin-top: 12px; padding: 10px 14px; background: #FAFAFB; border-radius: 8px; border: 1px solid #F0F0F0;
  font-size: 12px; color: #909399;
}
.trend-alg-label { color: #909399; margin-right: 4px; }
.trend-alg-val { color: #606266; font-weight: 500; }

.trend-footer {
  margin-top: 12px; padding-top: 12px; border-top: 1px dashed #F0F0F0;
  font-size: 11px; color: #C0C4CC; text-align: center;
}
</style>