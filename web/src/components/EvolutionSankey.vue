<template>
  <div ref="chartRef" class="evolution-sankey" :style="{ height }"></div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'

const emit = defineEmits(['interact'])

/**
 * 岗位演化桑基图：老岗位 → 共享技能 → 能力融合 → 新岗位（4 列）。
 * 莫兰迪色调、节点可拖拽、可缩放。
 */
const props = defineProps({
  data: { type: Object, default: null },
  height: { type: String, default: '720px' },
  // mode: 'position'（岗位演化：传统岗位→技能→能力融合→新岗位）
  //       'skill'  （技能演化：2023→2024→2025→2026 年份列）
  mode: { type: String, default: 'position' }
})

const chartRef = ref(null)
let instance = null

// 岗位演化配色：传统岗位(蓝) / 核心能力(绿) / 能力融合(紫) / 新兴岗位(橙)
const C = ['#409EFF', '#67C23A', '#9B59B6', '#F56C2D']
const C_BG = ['#FFFFFF', '#E8F5E9', '#F3E5F5', '#FFF8F5']
const C_BORDER = ['#409EFF', '#67C23A', '#9B59B6', '#F56C2D']
const LINK_OPACITY = 0.4

// 技能演化莫兰迪配色：按年份列 (2023 / 2024 / 2025 / 2026)
const MC = ['#8BA8B7', '#9CB8A0', '#A899B0', '#C4A08A']           // 节点填充
const MC_BG = ['#EDF2F6', '#EDF4EE', '#F0ECF2', '#F4EDE8']        // 标签背景
const MC_BORDER = ['#8BA8B7', '#9CB8A0', '#A899B0', '#C4A08A']    // 标签描边
// 技能状态配色（用于边框/文字）
const STATUS_STYLE = {
  new:     { borderColor: '#7DAF82', color: '#3A6B3E', label: '新增' },
  kept:    { borderColor: null, color: '#303133', label: '保持' },
  deleted: { borderColor: '#C4918A', color: '#8C5A53', label: '衰退' },
}
const SKILL_LINK_OPACITY = 0.65

function formatLabel(category, params) {
  // 技能演化模式：所有列都是技能名（去掉年份后缀），不显示特殊卡片
  if (props.mode === 'skill') {
    return `{name|${params.data?.realName || params.name.split('·')[0]}}`
  }
  if (category === 0) {
    // 竖排窄卡：第一行岗位名、第二行占比%、下面堆叠前 3 个相关技能
    const [name, pct] = params.name.split('\n')
    const skills = (props.data?.subSkillMap?.[name] || '').split(' / ').slice(0, 3)
    const skillBlock = skills.length ? '\n' + skills.map(s => `{skill|${s}}`).join('\n') : ''
    return `{name|${name}}\n{pct|${pct}}${skillBlock}`
  }
  if (category === 2) {
    const members = props.data?.sankeyData?.capabilitySkillsMap?.[params.name] || ''
    return `{name|${params.name}}\n{skills|${members}}`
  }
  if (category === 3) {
    const growth = props.data?.stats?.growth || '+200%'
    const start = props.data?.stats?.startDate || ''
    const end = props.data?.stats?.endDate || ''
    return `{icon|⚡}{title|${props.data?.name}}\n{tag1|新兴岗位} {tag2|快速增长}\n{time|${start}～${end}}\n{gl|需求增长率}\n{growth|${growth}}`
  }
  return `{b|${params.name}}`
}

/** 岗位演化模式：按 category 返回 rich 文本样式 */
function buildPositionRich(cat) {
  if (cat === 0) {
    return {
      name: { fontSize: 15, fontWeight: 700, color: '#303133', padding: [0, 0, 4, 0], align: 'center' },
      pct:  { fontSize: 19, fontWeight: 800, color: '#F56C2D', padding: [0, 0, 6, 0], align: 'center' },
      skill: { fontSize: 12, color: '#606266', fontWeight: 400, lineHeight: 20, align: 'center' }
    }
  }
  if (cat === 2) {
    return {
      name: { fontSize: 15, fontWeight: 700, color: '#7B1FA2', padding: [0, 0, 2, 0] },
      skills: { fontSize: 12, color: '#6A1B9A', fontWeight: 400, lineHeight: 20 }
    }
  }
  if (cat === 3) {
    return {
      icon: { fontSize: 28, color: '#F56C2D', padding: [0, 8, 0, 0], align: 'left', verticalAlign: 'middle' },
      title: { fontSize: 20, fontWeight: 800, color: '#303133', padding: [0, 0, 4, 0], align: 'left' },
      tag1: { fontSize: 12, color: '#F56C2D', backgroundColor: '#FFF0E8', padding: [3, 10], borderRadius: 10, align: 'center' },
      tag2: { fontSize: 12, color: '#67C23A', backgroundColor: '#E8F5E9', padding: [3, 10], borderRadius: 10, align: 'center' },
      time: { fontSize: 13, color: '#909399', padding: [10, 0, 0, 0], align: 'left' },
      gl:   { fontSize: 12, color: '#909399', padding: [4, 0, 0, 0], align: 'left' },
      growth: { fontSize: 36, fontWeight: 800, color: '#F56C2D', padding: [6, 0, 0, 0], align: 'left' }
    }
  }
  return { b: { fontSize: 16, color: '#2E7D32', fontWeight: 600, lineHeight: 20 } }
}

/** 推断节点状态：new=无入边 / deleted=无出边 / kept=有入有出 */
function computeSkillStatus(nodes, links) {
  const hasIncoming = new Set(links.map(l => l.target))
  const hasOutgoing = new Set(links.map(l => l.source))
  const out = new Map()
  for (const n of nodes) {
    const in_ = hasIncoming.has(n.name)
    const out_ = hasOutgoing.has(n.name)
    out.set(n.name, !in_ ? 'new' : !out_ ? 'deleted' : 'kept')
  }
  return out
}

function render() {
  const cache = props.data
  if (!chartRef.value || !cache?.sankeyData?.nodes?.length) return
  if (instance) { instance.dispose(); instance = null }

  instance = echarts.init(chartRef.value)
  const isSkill = props.mode === 'skill'
  const nodeByName = new Map(cache.sankeyData.nodes.map(n => [n.name, n]))
  const statusMap = isSkill ? computeSkillStatus(cache.sankeyData.nodes, cache.sankeyData.links) : null

  // 选择配色方案
  const nc = isSkill ? MC : C
  const nbg = isSkill ? MC_BG : C_BG
  const nborder = isSkill ? MC_BORDER : C_BORDER
  const linkOpacity = isSkill ? SKILL_LINK_OPACITY : LINK_OPACITY

  // 技能演化模式放大 value，使色带更宽
  const valueScale = isSkill ? 3 : 1
  const linkStyles = cache.sankeyData.links.map(l => {
    const srcCat = nodeByName.get(l.source)?.category ?? 0
    const tgtCat = nodeByName.get(l.target)?.category ?? 0
    const v = (l.value || 1) * valueScale
    return {
      source: l.source, target: l.target, value: v,
      lineWidth: Math.max(1.5, Math.round(Math.sqrt(l.value) * 1.6)),
      color: {
        type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
        colorStops: [
          { offset: 0, color: nc[srcCat] },
          { offset: 1, color: nc[tgtCat] }
        ],
        global: false
      },
      opacity: linkOpacity,
      curveness: 0.5
    }
  })

  // 技能演化模式：推断 tooltip 展示状态
  const skillTooltip = isSkill ? {
    trigger: 'item',
    backgroundColor: 'rgba(255,255,255,0.96)',
    borderColor: '#E4E7ED',
    borderWidth: 1,
    padding: [10, 14],
    formatter: p => {
      if (p.dataType === 'edge') {
        const src = p.data.source.split('·')[0]
        const tgt = p.data.target.split('·')[0]
        return `<span style="color:#303133;font-weight:600">${src}</span> → <span style="color:#303133;font-weight:600">${tgt}</span>`
      }
      const name = p.data?.realName || p.name.split('·')[0]
      const year = p.name.split('·')[1] || ''
      const st = statusMap?.get(p.name) || 'kept'
      const stInfo = STATUS_STYLE[st]
      return `<div style="font-size:14px;font-weight:600;color:${stInfo.color};margin-bottom:4px;">${name}</div>
        <div style="font-size:13px;color:#606266;">年份：<span style="font-weight:500;color:#303133;">${year}</span></div>
        <div style="font-size:13px;color:#606266;">状态：<span style="font-weight:500;color:${stInfo.color};">${stInfo.label}</span></div>`
    }
  } : null

  instance.setOption({
    backgroundColor: 'transparent',
    tooltip: skillTooltip || { trigger: 'item', formatter: p => `${p.name.replace('\n', ' ')}` },
    series: [{
      type: 'sankey',
      left: isSkill ? 12 : 220, right: isSkill ? 12 : 20,
      top: isSkill ? 8 : 20, bottom: isSkill ? 8 : 20,
      nodeWidth: isSkill ? 24 : 28,
      nodeGap: isSkill ? 14 : 18,
      nodeAlign: 'left',
      nodeDraggable: true,
      draggable: true,
      roam: true,
      focusNodeAdjacency: 'allEdges',
      lineStyle: { color: 'gradient', opacity: linkOpacity, curveness: 0.5 },
      emphasis: { lineStyle: { opacity: 0.7 }, focus: 'adjacency' },
      animationDuration: 500,
      animationDurationUpdate: 100,
      animationEasing: 'cubicOut',
      animationEasingUpdate: 'linear',
      data: cache.sankeyData.nodes.map(n => {
        // 技能演化模式
        if (isSkill) {
          const st = statusMap?.get(n.name) || 'kept'
          const stInfo = STATUS_STYLE[st]
          const cat = n.category ?? 0
          const borderColor = stInfo.borderColor || nborder[cat]
          const textColor = stInfo.color
          return {
            ...n,
            itemStyle: { color: nc[cat], borderRadius: 3, opacity: st === 'deleted' ? 0.5 : 0.8 },
            label: {
              show: true,
              position: 'right',
              formatter: p => formatLabel(n.category, p),
              padding: [4, 8],
              borderRadius: 5,
              borderWidth: 1,
              borderColor,
              backgroundColor: nbg[cat],
              rich: {
                name: { fontSize: 13, fontWeight: st === 'deleted' ? 400 : 600, color: textColor, align: 'center',
                  textDecoration: st === 'deleted' ? 'line-through' : 'none' }
              }
            }
          }
        }
        // 岗位演化模式（保持原逻辑）
        const rich = buildPositionRich(n.category)
        return {
          ...n,
          itemStyle: n.category === 3
            ? { color: 'transparent', borderColor: 'transparent', borderWidth: 0, opacity: 0 }
            : { color: C[n.category], borderRadius: 4, opacity: 0.85 },
          label: {
            show: true,
            position: n.category === 3 ? 'left' : (n.category === 0 ? 'left' : 'right'),
            formatter: p => formatLabel(n.category, p),
            padding: n.category === 3 ? [16, 18, 16, 18] : (n.category === 0 ? [12, 10, 12, 10] : [8, 16]),
            borderRadius: n.category === 3 ? 12 : (n.category === 0 ? 10 : 6),
            borderWidth: n.category === 3 ? 2 : (n.category === 0 ? 1.5 : 1),
            borderColor: C_BORDER[n.category],
            backgroundColor: C_BG[n.category],
            rich
          }
        }
      }),
      links: linkStyles
    }]
  })
}

watch(() => props.data, () => { nextTick(render) }, { deep: true })
// 容器尺寸变化时（如左侧栏展开/收起）需要重绘，否则右侧会留白
function resize() { if (instance) instance.resize() }
// 还原：重新渲染一遍，恢复初始布局（清掉拖拽/缩放的偏移）
function restore() { render() }
defineExpose({ resize, restore })

onMounted(() => {
  nextTick(() => {
    render()
    // 进入图表交互（鼠标进入 / 拖拽 / 滚轮缩放）时通知父组件，父组件决定让位动效
    const el = chartRef.value
    if (el && !el.__evoInteractBound) {
      el.__evoInteractBound = true
      let fired = false
      const fire = () => { if (!fired) { fired = true; emit('interact') } }
      el.addEventListener('mouseenter', fire)
      el.addEventListener('mousedown', fire)
      el.addEventListener('wheel', fire, { passive: true })
    }
  })
})

// 数据源变化时（进入 viewer 新页面），重置「触发一次」标记，让位动效可再次触发
watch(() => props.data, () => {
  if (chartRef.value?.__evoInteractBound) {
    delete chartRef.value.__evoInteractBound
  }
  // 同步在元素上保存 fired 闭包不易——简单做法：重新绑定一次
  nextTick(() => {
    const el = chartRef.value
    if (el && el.__evoInteractBound) {
      el.__evoInteractBound = false
      let fired = false
      const fire = () => { if (!fired) { fired = true; emit('interact') } }
      el.addEventListener('mouseenter', fire)
      el.addEventListener('mousedown', fire)
      el.addEventListener('wheel', fire, { passive: true })
      el.__evoInteractBound = true
    }
  })
})
onUnmounted(() => { if (instance) { instance.dispose(); instance = null } })
</script>

<style scoped>
.evolution-sankey { width: 100%; }
</style>
