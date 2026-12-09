<template>
  <div ref="rootRef" class="sk-root">
    <!-- 4 个年份大卡片横向并列，跨年连线层在最上（绝对定位） -->
    <div ref="trackRef" class="sk-track">
      <div
        v-for="(year, yi) in years"
        :key="year"
        :ref="el => setBoxRef(el, year)"
        class="sk-box"
      >
        <div class="sk-box-hd">
          <span class="sk-box-year">{{ year }}</span>
          <span class="sk-box-count">{{ countInYear(year) }} 项技能</span>
        </div>
        <div class="sk-box-body">
          <div
            v-for="n in itemsInYear(year)"
            :key="n.id"
            :ref="el => setNodeRef(el, n.id)"
            class="sk-node"
            :class="['skn-' + n.kind, n.isAdd && 'skn-add', n.isDelete && 'skn-delete']"
            :style="nodeStyle(n)"
            @pointerdown="onPointerDown($event, n)"
            @mouseenter="hoverId = n.id"
            @mouseleave="hoverId = null"
          >
            <span class="skn-name">{{ n.name }}</span>
            <span v-if="statusLabel(n.kind)" class="skn-tag" :class="'skt-' + n.kind">{{ statusLabel(n.kind) }}</span>
            <!-- modify 状态悬停说明 -->
            <div v-if="n.modifyHint && hoverId === n.id" class="skn-hint">{{ n.modifyHint }}</div>
          </div>
        </div>
      </div>
      <!-- 跨年连线 SVG（覆盖在所有卡片之上，节点之下） -->
      <svg ref="svgRef" class="sk-svg"></svg>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'

const props = defineProps({
  timeline:    { type: Array, default: () => [] },
  skills:      { type: Object, default: () => ({}) },
  links:       { type: Array, default: () => [] },
  addNodes:    { type: Object, default: () => ({}) },
  deleteNodes: { type: Object, default: () => ({}) }
})
const emit = defineEmits(['interact'])

const rootRef  = ref(null)
const trackRef = ref(null)
const svgRef   = ref(null)
const boxRefs  = reactive({})      // year -> HTMLElement (.sk-box)
const nodeRefs = reactive({})      // id   -> HTMLElement (.sk-node)
const hoverId  = ref(null)

function setBoxRef(el, y) { if (el) boxRefs[y] = el }
function setNodeRef(el, id) { if (el) nodeRefs[id] = el }

const years = computed(() => props.timeline?.length ? props.timeline : ['2023', '2024', '2025', '2026'])

// 拍平所有节点（基线年强制 keep；addNodes/deleteNodes 加角标标记）
const allNodes = computed(() => {
  const out = []
  const tl = props.timeline || []
  const baseYear = tl[0]
  for (const y of tl) {
    for (const it of (props.skills?.[y] || [])) {
      const isAdd = (props.addNodes?.[y] || []).includes(it.name)
      const isDel = (props.deleteNodes?.[y] || []).includes(it.name)
      let kind = it.status || 'keep'
      if (y === baseYear) kind = 'keep'   // 基线年不标
      if (isDel) kind = 'delete'
      out.push({
        id: `${y}::${it.name}`,
        year: y,
        name: it.name,
        kind,
        modifyHint: it.modifyHint || '',
        isAdd, isDelete: isDel
      })
    }
  }
  return out
})

function itemsInYear(y) { return allNodes.value.filter(n => n.year === y) }
function countInYear(y) { return itemsInYear(y).length }
function statusLabel(k) { return ({ new: '新增', keep: '保持', modify: '修改', delete: '删除' }[k] || '保持') }

// ===== 框内布局：每个 .sk-box-body 内网格摆放 =====
const layoutMap = reactive({})   // id -> {x, y} 相对画布（用于连线）

function relayout() {
  const track = trackRef.value
  if (!track) return
  for (const y of years.value) {
    const box = boxRefs[y]
    if (!box) continue
    const body = box.querySelector('.sk-box-body')
    if (!body) continue
    const items = itemsInYear(y)
    const bw = body.clientWidth
    const bh = body.clientHeight
    const N = items.length
    if (N === 0) continue

    // 单列竖排：一行一个技能点
    const cols = 1
    const nodeW = 260
    const nodeH = 44
    const padX = 12, padY = 14
    const gapY = 12

    // 整体水平居中（单列固定居中）
    const x = Math.max(padX, (bw - nodeW) / 2)

    // 整体垂直均匀分布：网格在卡片中部上下铺开
    const rows = N
    const gridH = rows * nodeH + (rows - 1) * gapY
    const offsetY = Math.max(padY, (bh - gridH) / 2)

    items.forEach((n, idx) => {
      const y = offsetY + idx * (nodeH + gapY)
      // 钳制到 body 范围内（防止节点超出卡片）
      const xFinal = Math.min(Math.max(x, 4), Math.max(4, bw - nodeW - 4))
      const yFinal = Math.min(Math.max(y, 4), Math.max(4, bh - nodeH - 4))
      layoutMap[n.id] = { x: xFinal, y: yFinal, w: nodeW, h: nodeH, year: y }
    })
  }
  // 把节点坐标换算成「相对 track」的坐标，方便跨年连线
  syncCanvasCoords()
  drawLines()
}

// 让节点在重置/重布局时瞬移（不走 transition），保证线段与节点同步
function instantLayout() {
  const nodes = trackRef.value?.querySelectorAll('.sk-node')
  nodes?.forEach(n => { n.style.transition = 'none' })
  relayout()
  requestAnimationFrame(() => {
    nodes?.forEach(n => { n.style.transition = '' })
  })
}

// 让节点坐标保留「相对 .sk-box-body 的本地坐标」+ 同时记下「相对 track 的画布坐标」
const canvasPos = reactive({})   // id -> {x, y, w, h} (相对 track)
function syncCanvasCoords() {
  for (const n of allNodes.value) {
    const node = nodeRefs[n.id]
    const box = boxRefs[n.year]
    if (!node || !box) continue
    const nodeRect = node.getBoundingClientRect()
    const boxRect = box.getBoundingClientRect()
    canvasPos[n.id] = {
      x: nodeRect.left - boxRect.left + (layoutMap[n.id]?.x || 0),
      y: nodeRect.top  - boxRect.top  + (layoutMap[n.id]?.y || 0),
      w: nodeRect.width,
      h: nodeRect.height
    }
  }
  // 实际上画线需要的是「相对 .sk-track 的中心点」，下面用真实 DOM rect 算最稳
}

function nodeStyle(n) {
  const p = layoutMap[n.id]
  if (!p) return { left: '0px', top: '0px' }
  return {
    transform: `translate(${p.x}px, ${p.y}px)`,
    transition: draggingId.value === n.id ? 'none' : 'transform 0.18s ease'
  }
}

// ===== 跨年连线（莫兰迪多色、渐变、舒展大气，更宽更淡）=====
// 配色对照表：每条连线按 kind 用对应莫兰迪色系的渐变（源淡 → 目标淡）
const LINK_COLOR = {
  keep:   ['#D6DEE8', '#C2D0DE'],   // 灰蓝渐变（更淡）
  modify: ['#E2D3EA', '#CBB6DB']    // 雾紫渐变（更淡）
}

function drawLines() {
  const svg = svgRef.value
  const track = trackRef.value
  if (!svg || !track) return
  const tw = track.clientWidth
  const th = track.clientHeight
  svg.setAttribute('viewBox', `0 0 ${tw} ${th}`)
  svg.setAttribute('width', tw)
  svg.setAttribute('height', th)
  const defs = []
  const paths = []
  let gradIdx = 0
  for (const l of (props.links || [])) {
    const aEl = nodeRefs[l.source]
    const bEl = nodeRefs[l.target]
    if (!aEl || !bEl) continue
    const aRect = aEl.getBoundingClientRect()
    const bRect = bEl.getBoundingClientRect()
    const trackRect = track.getBoundingClientRect()
    const x1 = aRect.right - trackRect.left
    const y1 = aRect.top + aRect.height / 2 - trackRect.top
    const x2 = bRect.left  - trackRect.left
    const y2 = bRect.top  + bRect.height / 2 - trackRect.top
    const dx = Math.max(80, Math.abs(x2 - x1) * 0.55)
    const [c1, c2] = LINK_COLOR[l.kind] || LINK_COLOR.keep
    // 每条线一个 linearGradient（横向、源→目标方向）
    const gid = `lg-${gradIdx++}`
    defs.push(
      `<linearGradient id="${gid}" x1="0" y1="0" x2="1" y2="0">` +
        `<stop offset="0%" stop-color="${c1}" stop-opacity="0.55"/>` +
        `<stop offset="100%" stop-color="${c2}" stop-opacity="0.55"/>` +
      `</linearGradient>`
    )
    // 解析年份对；统一按 2.25x 加粗（首次 1.5x 后再 1.5x）
    const srcYear = l.source.split('::')[0]
    const tgtYear = l.target.split('::')[0]
    const isFirstPair = srcYear === '2023' && tgtYear === '2024'
    let width
    if (isFirstPair) {
      width = l.kind === 'modify' ? 20.25 : 18     // 2023-2024 最粗
    } else if (l.kind === 'modify') {
      width = 14.625
    } else {
      width = 12.375
    }
    // 起点略高于源中点，终点略低于目标中点 → 给一种「下降穿过」的视觉流动
    const lift1 = -10
    const lift2 = 10
    paths.push(
      `<path d="M${x1},${y1} C${x1 + dx},${y1 + lift1} ${x2 - dx},${y2 + lift2} ${x2},${y2}" ` +
      `stroke="url(#${gid})" stroke-width="${width}" fill="none" ` +
      `opacity="0.45" stroke-linecap="round" stroke-linejoin="round" />`
    )
  }
  svg.innerHTML = `<defs>${defs.join('')}</defs>${paths.join('')}`
}

// ===== 拖拽：节点在「本年份卡片内部」自由移动，钳制在 body 范围内 =====
const draggingId = ref(null)
let dragInfo = null   // {startX, startY, originX, originY, bodyRect, nodeW, nodeH}
let rafId = null
let nextX = 0, nextY = 0

function onPointerDown(e, n) {
  if (e.button !== undefined && e.button !== 0) return
  e.preventDefault()
  const node = nodeRefs[n.id]
  const box = boxRefs[n.year]
  if (!node || !box) return
  const body = box.querySelector('.sk-box-body')
  const nodeRect = node.getBoundingClientRect()
  const bodyRect = body.getBoundingClientRect()
  const origin = layoutMap[n.id] || { x: 0, y: 0 }
  dragInfo = {
    startX: e.clientX, startY: e.clientY,
    originX: origin.x, originY: origin.y,
    nodeW: nodeRect.width, nodeH: nodeRect.height,
    bodyW: bodyRect.width, bodyH: bodyRect.height
  }
  draggingId.value = n.id
  hoverId.value = null
  document.addEventListener('pointermove', onPointerMove)
  document.addEventListener('pointerup', onPointerUp, { once: true })
  document.addEventListener('pointercancel', onPointerUp, { once: true })
  emit('interact')
}

function onPointerMove(e) {
  if (!dragInfo || !draggingId.value) return
  const dx = e.clientX - dragInfo.startX
  const dy = e.clientY - dragInfo.startY
  const ox = dragInfo.originX + dx
  const oy = dragInfo.originY + dy
  // 钳制：节点必须完整停留在 body 内（外边距 4px 缓冲）
  const minX = 4
  const maxX = dragInfo.bodyW - dragInfo.nodeW - 4
  const minY = 4
  const maxY = dragInfo.bodyH - dragInfo.nodeH - 4
  nextX = Math.min(Math.max(ox, minX), Math.max(minX, maxX))
  nextY = Math.min(Math.max(oy, minY), Math.max(minY, maxY))
  if (rafId) return
  rafId = requestAnimationFrame(() => {
    const id = draggingId.value
    if (id) layoutMap[id] = { ...(layoutMap[id] || {}), x: nextX, y: nextY }
    drawLines()
    rafId = null
  })
}

function onPointerUp() {
  document.removeEventListener('pointermove', onPointerMove)
  if (rafId) { cancelAnimationFrame(rafId); rafId = null }
  if (dragInfo) {
    const id = draggingId.value
    if (id) layoutMap[id] = { ...(layoutMap[id] || {}), x: nextX, y: nextY }
  }
  draggingId.value = null
  dragInfo = null
  drawLines()
}

// ===== 工具 =====
function stableHash(s) {
  let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0
  return Math.abs(h)
}

// ===== 生命周期 =====
let resizeObs = null
onMounted(async () => {
  await nextTick()
  instantLayout()
  if (typeof ResizeObserver !== 'undefined' && trackRef.value) {
    resizeObs = new ResizeObserver(() => { instantLayout() })
    resizeObs.observe(trackRef.value)
  }
})
onUnmounted(() => {
  resizeObs?.disconnect()
  document.removeEventListener('pointermove', onPointerMove)
  if (rafId) cancelAnimationFrame(rafId)
})

watch(() => [props.timeline, props.skills, props.links, props.addNodes, props.deleteNodes], async () => {
  await nextTick()
  instantLayout()
}, { deep: true })

defineExpose({ resize: () => instantLayout(), reset: () => instantLayout() })
</script>

<style scoped>
.sk-root {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 4px 8px 8px;
  box-sizing: border-box;
  overflow: hidden;
}
/* 4 个年份大卡片横向 track；SVG 覆盖层在最上方 */
.sk-track {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
  position: relative;
  padding: 0 4px;
  box-sizing: border-box;
}
.sk-box {
  flex: 1;
  min-width: 0;
  min-height: 480px;        /* 保证卡片有足够高度容纳多行技能点 */
  background: #FFFFFF;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
  border: 1px solid #EBEEF5;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.sk-box-hd {
  padding: 18px 16px 14px;
  border-bottom: 1px solid #F0F2F5;
  display: flex;
  align-items: baseline;
  gap: 12px;
}
.sk-box-year {
  font-size: 32px;
  font-weight: 800;
  color: #F56C2D;
  letter-spacing: 1px;
  line-height: 1;
}
.sk-box-count {
  font-size: 13px;
  color: #909399;
  font-weight: 500;
}
.sk-box-body {
  flex: 1;
  position: relative;
  padding: 8px;
  box-sizing: border-box;
  overflow: visible;         /* 允许节点完整显示，不裁剪 */
  min-height: 420px;        /* 最小高度保证节点分布 */
  background: linear-gradient(180deg, #FCFCFD 0%, #F7F8FA 100%);
}

/* 跨年连线（绝对定位在 track 上层） */
.sk-svg {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 2;
}

/* 技能节点 */
.sk-node {
  position: absolute;
  top: 0; left: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 16px;
  border-radius: 22px;
  font-size: 14px;
  font-weight: 600;
  background: #FFFFFF;
  border: 1px solid #EBEEF5;
  color: #303133;
  cursor: grab;
  user-select: none;
  white-space: nowrap;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08), 0 1px 2px rgba(15, 23, 42, 0.04);
  will-change: transform;
  z-index: 1;
}
.sk-node:hover { z-index: 4; box-shadow: 0 6px 14px rgba(15, 23, 42, 0.12), 0 2px 4px rgba(15, 23, 42, 0.06); }
.sk-node:active { cursor: grabbing; }

.skn-name { font-weight: 700; font-size: 14px; flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; letter-spacing: 0.2px; padding-right: 8px; }
.skn-tag  {
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 10px;
  font-weight: 700;
  flex-shrink: 0;
  white-space: nowrap;
}
.skt-new    { background: #FFE3D3; color: #F56C2D; }
.skt-keep   { background: #D9ECFF; color: #409EFF; }
.skt-modify { background: #E8DDF1; color: #9B59B6; }
.skt-delete { background: #FFE0DE; color: #F56C6C; }

/* 状态色（标准 UI 色，与岗位演化桑基图配色一致）*/
.skn-new    { border-color: rgba(245,108,45,0.45); background: #FFF8F2; }
.skn-keep   { border-color: rgba(64,158,255,0.45); background: #F2F8FF; }
.skn-modify { border-color: rgba(155,89,182,0.55); background: #F7F2FB; }
.skn-delete { border-color: rgba(245,108,96,0.55); background: #FFF5F5; opacity: 0.9; }

/* 增/删标签：节点左右各加一个角标光晕 */
.skn-add    { box-shadow: -6px 0 0 -2px rgba(212,154,111,0.18), 0 1px 2px rgba(15,23,42,0.06); }
.skn-delete { box-shadow: 6px 0 0 -2px rgba(196,150,138,0.20), 0 1px 2px rgba(15,23,42,0.06); }

/* modify 状态悬停说明 */
.skn-hint {
  position: absolute;
  left: 50%;
  top: calc(100% + 6px);
  transform: translateX(-50%);
  white-space: normal;
  width: 240px;
  padding: 8px 10px;
  background: rgba(50, 50, 60, 0.92);
  color: #fff;
  border-radius: 8px;
  font-size: 11px;
  font-weight: 500;
  line-height: 1.5;
  z-index: 9;
  box-shadow: 0 6px 16px rgba(0,0,0,0.18);
  pointer-events: none;
}
</style>