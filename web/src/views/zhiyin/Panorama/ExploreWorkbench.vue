<template>
  <section ref="workbenchRef" class="panorama-workbench" :class="`mode-${activeMode}`">
    <header class="workbench-header">
      <div class="title-block">
        <div class="title-row">
          <h1>岗位知识图谱</h1>
          <span class="data-status"><i></i>{{ meta.apiEnabled ? '云端实时数据' : '云端数据未连接' }}</span>
        </div>
        <div class="dataset-meta">
          <span>{{ formatNumber(graphStats.entityTotal) }} 实体</span>
          <span>{{ formatNumber(graphStats.relationTotal) }} 关系</span>
          <span>{{ graphStats.sourceTotal }} 个数据源</span>
          <span>更新于 {{ graphStats.updateTime }}</span>
        </div>
      </div>

      <div class="header-actions">
        <span class="visible-count">当前 {{ graphData.nodes.length }} 个实体 · {{ graphData.edges.length }} 条关系</span>
      </div>
    </header>

    <div class="workbench-body">
      <div class="explore-topbar" :class="{ collapsed: !searchDockOpen }">
        <div v-if="searchDockOpen" class="explore-search-row">
          <el-autocomplete
            v-model="searchText"
            :fetch-suggestions="querySearch"
            :trigger-on-focus="false"
            value-key="name"
            clearable
            class="explore-top-search"
            placeholder="搜索岗位、等级、技能、技术栈或行业"
            @select="handleSearchSelect"
            @keyup.enter="handleSearchEnter"
          >
            <template #prefix><el-icon><Search /></el-icon></template>
            <template #default="{ item }">
              <div class="search-option">
                <span class="search-dot" :style="{ background: entityConfig(item.type).color }"></span>
                <div><strong>{{ item.name }}</strong><small>{{ entityConfig(item.type).label }}</small></div>
              </div>
            </template>
          </el-autocomplete>
          <span class="topbar-divider"></span>
          <span class="display-label">显示数量</span>
  <el-input-number v-model="nodeLimit" :min="25" :max="500" :step="5" size="small" controls-position="right" class="node-limit-control" @change="handleNodeLimitChange" />
          <span class="visible-count">当前 {{ graphData.nodes.length }} 个实体 · {{ graphData.edges.length }} 条关系</span>
          <el-tooltip content="恢复默认全景" placement="bottom">
            <el-button :icon="RefreshLeft" circle size="small" aria-label="恢复默认全景" @click="resetGraph" />
          </el-tooltip>
        </div>
        <el-tooltip v-else content="打开实体搜索" placement="right">
          <button type="button" class="search-fab" aria-label="打开实体搜索" @click="openSearchDock"><el-icon><Search /></el-icon></button>
        </el-tooltip>
      </div>
      <main ref="stageRef" class="graph-stage" :class="{ 'layout-chapter': layoutMode === 'chapter', 'layout-knowledge': layoutMode === 'knowledge', 'dimension-3d': viewDimension === '3d' }" @mousemove="handleGraphPointerMove" @mouseleave="scheduleLegendReveal">
        <div v-if="viewDimension === '2d'" class="orbit-guides" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
        <div v-show="viewDimension === '2d'" ref="canvasRef" class="graph-canvas"></div>
        <ExploreGraph3D
          v-if="viewDimension === '3d'"
          ref="graph3dRef"
          :nodes="graphData.nodes"
          :edges="renderedEdges"
          :selected-id="selectedNodeId"
          :entity-types="ENTITY_TYPES"
          :relation-types="RELATION_TYPES"
          @select-node="handleNodeClick"
          @clear="clearSelection"
          @zoom-change="zoomPercent = $event"
        />

        <div class="stage-actions" aria-label="探索控制">
          <el-tooltip content="后退" placement="bottom"><el-button :icon="Back" circle size="small" :disabled="historyIndex <= 0" @click="moveHistory(-1)" /></el-tooltip>
          <el-tooltip content="前进" placement="bottom"><el-button :icon="Right" circle size="small" :disabled="historyIndex >= historyEntries.length - 1" @click="moveHistory(1)" /></el-tooltip>
          <span></span>
          <el-tooltip content="恢复默认全景" placement="bottom"><el-button :icon="RefreshLeft" circle size="small" @click="resetGraph" /></el-tooltip>
          <el-tooltip :content="isFullscreen ? '退出全屏' : '全屏查看'" placement="bottom"><el-button :icon="isFullscreen ? CloseBold : FullScreen" circle size="small" @click="toggleFullscreen" /></el-tooltip>
        </div>

        <div class="dimension-switcher" aria-label="图谱维度">
          <button type="button" :class="{ active: viewDimension === '2d' }" @click="changeViewDimension('2d')">2D</button>
          <button type="button" :class="{ active: viewDimension === '3d' }" @click="changeViewDimension('3d')">3D</button>
        </div>

        <div v-if="viewDimension === '2d'" class="layout-switcher" aria-label="图谱布局">
          <div class="layout-title">布局</div>
          <button type="button" :class="{ active: layoutMode === 'orbit' }" title="环形全景" @click="changeLayoutMode('orbit')"><el-icon><Share /></el-icon><span>环图</span></button>
          <button type="button" :class="{ active: layoutMode === 'knowledge' }" title="随机关系图谱" @click="changeLayoutMode('knowledge')"><el-icon><Connection /></el-icon><span>图谱</span></button>
          <button type="button" :class="{ active: layoutMode === 'chapter' }" title="分区视图" @click="changeLayoutMode('chapter')"><el-icon><Guide /></el-icon><span>分区</span></button>
        </div>

        <div v-if="loading" class="graph-state-layer"><el-icon class="is-loading"><Loading /></el-icon><strong>正在生成关系视图</strong></div>
        <div v-else-if="errorMessage" class="graph-state-layer error-state"><el-icon><WarningFilled /></el-icon><strong>图谱加载失败</strong><span>{{ errorMessage }}</span><el-button size="small" type="primary" @click="reloadCloudGraph">重新加载</el-button></div>
        <div v-else-if="graphData.nodes.length === 0" class="graph-state-layer"><el-icon><Search /></el-icon><strong>没有符合条件的实体</strong><el-button size="small" @click="resetFilters">重置筛选</el-button></div>

        <nav v-if="explorationPath.length" class="graph-breadcrumb" aria-label="探索路径">
          <button v-if="canReturnContext" type="button" class="breadcrumb-back" @click="returnToPreviousContext"><el-icon><Back /></el-icon>返回上一级</button>
          <span>探索路径</span>
          <template v-for="(item, index) in explorationPath" :key="`${item.id}-${item.historyIndex}`"><button type="button" @click="jumpHistory(item.historyIndex)">{{ item.name }}</button><el-icon v-if="index < explorationPath.length - 1"><ArrowRight /></el-icon></template>
        </nav>
        <transition name="legend-slide">
          <div v-show="legendVisible" class="graph-legend">
            <button v-for="[key, config] in entityTypeEntries" :key="key" type="button" :class="{ muted: !entityFilters.includes(key) }" @click="toggleEntityType(key)"><span :class="`legend-shape shape-${nodeVisual(key).legendShape}`" :style="{ background: config.color }"></span>{{ config.label }}</button>
            <span class="legend-divider"></span>
            <span class="legend-hint">单击探索一跳关系 · 点击空白恢复全景 · 拖动画布浏览</span>
          </div>
        </transition>
        <div class="canvas-tools">
          <el-tooltip content="缩小" placement="top"><el-button :icon="Minus" circle size="small" @click="changeZoom(-0.15)" /></el-tooltip><span>{{ zoomPercent }}%</span>
          <el-tooltip content="放大" placement="top"><el-button :icon="Plus" circle size="small" @click="changeZoom(0.15)" /></el-tooltip><span class="tool-separator"></span>
          <el-tooltip content="适应画布" placement="top"><el-button :icon="Aim" circle size="small" @click="fitGraph" /></el-tooltip><el-tooltip :content="viewDimension === '3d' ? '重置视角' : '重新布局'" placement="top"><el-button :icon="Refresh" circle size="small" @click="refreshGraphLayout" /></el-tooltip>
        </div>
      </main>
    </div>
  </section>
</template>

<script setup>
import { computed, defineAsyncComponent, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { CanvasEvent, EdgeEvent, Graph, NodeEvent } from '@antv/g6'
import { forceCenter, forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY } from 'd3'
import { Aim, ArrowRight, Back, CloseBold, Connection, FullScreen, Guide, Loading, Minus, Plus, Refresh, RefreshLeft, Right, Search, Share, WarningFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { ENTITY_TYPES, EXPLORE_ENTITY_TYPES, RELATION_TYPES } from './panoramaData'
import { getDirectRelations, getFullDataset, loadPanoramaDataset, searchGraphNodes } from './panoramaService'

const ExploreGraph3D = defineAsyncComponent(() => import('./ExploreGraph3D.vue'))

const PANORAMA_STATS = {
  entityTotal: 0,
  relationTotal: 0,
  sourceTotal: 1,
  updateTime: '暂无'
}

const meta = reactive({ apiEnabled: false })

function normalizeNode(node, index = 0) {
  return {
    ...node,
    heat: node.importance || 80,
    rank: index + 1,
    source: node.source || '云端 MySQL 职引图谱',
    updatedAt: node.updatedAt || null,
    definition: `${ENTITY_TYPES[node.type]?.label || '实体'}“${node.name}”的岗位知识图谱信息。`
  }
}

function normalizeEdge(edge) {
  return {
    ...edge,
    weight: edge.weight == null ? 6 : Math.max(1, Number(edge.weight) * 10),
    sourceName: edge.sourceName || '云端 MySQL 职引图谱',
    updatedAt: edge.updatedAt || null
  }
}

let exploreNodes = []
let exploreEdges = []
let graphSource = 'mysql'
let graphStatsSource = { entityTotal: 0, relationTotal: 0, sourceTotal: 1, updateTime: '暂无' }

function compareSelectionNodes(a, b) {
  return (b.heat || b.importance || 0) - (a.heat || a.importance || 0)
    || (a.rank || Number.MAX_SAFE_INTEGER) - (b.rank || Number.MAX_SAFE_INTEGER)
    || a.id.localeCompare(b.id)
}

function selectBalancedNodes(nodes, limit, typeOrder) {
  const buckets = new Map(typeOrder.map((type) => [
    type,
    nodes.filter((node) => node.type === type).slice().sort(compareSelectionNodes)
  ]))
  const selected = []
  let index = 0

  while (selected.length < limit) {
    let added = false
    typeOrder.forEach((type) => {
      const node = buckets.get(type)?.[index]
      if (!node || selected.length >= limit) return
      selected.push(node)
      added = true
    })
    if (!added) break
    index += 1
  }

  return selected
}

function filterGraph(options = {}, centerId = '') {
  const entityTypes = new Set(options.entityTypes || EXPLORE_ENTITY_TYPES)
  const relationTypes = new Set(options.relationTypes || Object.keys(RELATION_TYPES))
  let nodes = exploreNodes.filter((node) => entityTypes.has(node.type))

  if (centerId) {
    const directEdges = exploreEdges.filter((edge) => edge.source === centerId || edge.target === centerId)
    const directIds = new Set(directEdges.flatMap((edge) => [edge.source, edge.target]))
    nodes = nodes.filter((node) => directIds.has(node.id))
  }

  const totalMatched = nodes.length
  const typeOrder = EXPLORE_ENTITY_TYPES.filter((type) => entityTypes.has(type))
  nodes = selectBalancedNodes(nodes, options.nodeLimit || 300, typeOrder)
  const nodeIds = new Set(nodes.map((node) => node.id))
  const edges = exploreEdges.filter((edge) =>
    nodeIds.has(edge.source)
    && nodeIds.has(edge.target)
    && relationTypes.has(edge.type)
    && (edge.confidence == null || edge.confidence >= (options.minConfidence || 0))
  )

  return {
    nodes: nodes.map((node) => ({ ...node })),
    edges: edges.map((edge) => ({ ...edge })),
    totalMatched,
    truncated: nodes.length < totalMatched,
    source: graphSource,
    stats: graphStatsSource
  }
}

function getInitialGraph(options) {
  return Promise.resolve({ ...filterGraph(options), edges: [] })
}
function searchEntities(query, options = {}) {
  return Promise.resolve(searchGraphNodes(query, options.entityTypes).slice(0, options.limit || 12).map(normalizeNode))
}

async function loadPanoramaData() {
  await loadPanoramaDataset()
  const dataset = getFullDataset()
  exploreNodes = dataset.nodes.map(normalizeNode)
  exploreEdges = dataset.edges.map(normalizeEdge)
  graphSource = dataset.source || 'mysql'
  graphStatsSource = dataset.stats || graphStatsSource
  meta.apiEnabled = graphSource === 'mysql'
}

async function reloadCloudGraph() {
  errorMessage.value = ''
  try {
    await loadPanoramaData()
    await loadGraph()
  } catch (error) {
    meta.apiEnabled = false
    errorMessage.value = error?.message || '请检查云端 MySQL 与全景图谱接口连接。'
    Object.assign(graphData, { nodes: [], edges: [] })
  }
}

const ORBIT_RINGS = [
  { id: 'position', types: ['position'], radius: 222, offset: -Math.PI / 2 },
  { id: 'level', types: ['level'], radius: 402, offset: -Math.PI / 2 },
  { id: 'capability', types: ['skill', 'tech_stack'], radius: 586, offset: -Math.PI / 2 },
  { id: 'industry', types: ['industry'], radius: 760, offset: -Math.PI / 2 }
]

const NODE_RING_INDEX = new Map(ORBIT_RINGS.flatMap((ring, index) => ring.types.map((type) => [type, index])))

const NODE_VISUALS = {
  industry: { shape: 'circle', size: [96, 96], legendShape: 'circle' },
  position: { shape: 'circle', size: [126, 126], legendShape: 'circle' },
  level: { shape: 'circle', size: [108, 108], legendShape: 'circle' },
  skill: { shape: 'circle', size: [90, 90], legendShape: 'circle' },
  tech_stack: { shape: 'circle', size: [126, 126], legendShape: 'circle' }
}

const DEFAULT_NODE_VISUAL = { shape: 'circle', size: [72, 72], radius: 36, legendShape: 'circle' }

const props = defineProps({ initialMode: { type: String, default: 'overview' } })
const workbenchRef = ref(null)
const stageRef = ref(null)
const canvasRef = ref(null)
const graph3dRef = ref(null)
const activeMode = ref(props.initialMode)
const layoutMode = ref('orbit')
const viewDimension = ref('2d')
const searchText = ref('')
const searchDockOpen = ref(true)
const legendVisible = ref(false)
const loading = ref(false)
const errorMessage = ref('')
const prefersReducedMotion = ref(Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches))
const inspectorOpen = ref(window.innerWidth > 980)
const isFullscreen = ref(false)
const nodeLimit = ref(30)
const minConfidence = ref(75)
const noiseReduction = ref(false)
const entityFilters = ref([...EXPLORE_ENTITY_TYPES])
const relationFilters = ref(Object.keys(RELATION_TYPES))
const graphData = reactive({ nodes: [], edges: [] })
const graphResult = reactive({ totalMatched: 0, truncated: false, source: 'mock' })
const graphStats = reactive({ ...PANORAMA_STATS })
const selectedNodeId = ref('')
const selectedEdgeId = ref('')
const zoomPercent = ref(85)
const expandedIds = reactive(new Set())
const branchPositionIds = reactive(new Set())
const historyEntries = ref([])
const historyIndex = ref(-1)
const contextReturnIndex = ref(-1)
let graph = null
let resizeObserver = null
let resizeTimer = null
let lastCanvasSize = ''
let layoutPositions = new Map()
let highlightedNodeIds = new Set()
let highlightedEdgeIds = new Set()
let graphStateQueue = Promise.resolve()
let interactionVersion = 0
let graphLoadSequence = 0
let shouldAnimate2DEntrance = true
let dragCollisionState = null
let dragCollisionFrame = 0
let legendIdleTimer = 0
let knowledgeLayoutSeed = Math.floor(Math.random() * 0xFFFFFFFF)

const STRUCTURAL_RELATIONS = new Set(['contains_level', 'stack_contains', 'skill_prerequisite', 'related_position', 'industry_position'])
const COLLISION_PADDING = 5
const COLLISION_STEP = 10
const COLLISION_MAX_STEPS = 36

const entityTypeEntries = computed(() => Object.entries(ENTITY_TYPES).filter(([key]) => EXPLORE_ENTITY_TYPES.includes(key)))
const renderedEdges = computed(() => {
  if (!noiseReduction.value) return graphData.edges
  const visibleIds = new Set()

  graphData.edges.forEach((edge) => {
    if (STRUCTURAL_RELATIONS.has(edge.type)) visibleIds.add(edge.id)
  })

  if (selectedNodeId.value) {
    graphData.edges
      .filter((edge) => edge.source === selectedNodeId.value || edge.target === selectedNodeId.value)
      .forEach((edge) => visibleIds.add(edge.id))
  }

  return graphData.edges.filter((edge) => visibleIds.has(edge.id))
})
const indexedHistoryEntries = computed(() => historyEntries.value.map((entry, index) => ({ ...entry, historyIndex: index })))
const explorationPath = computed(() => historyEntries.value[historyIndex.value]?.isDefault
  ? []
  : indexedHistoryEntries.value.filter((entry) => !entry.isDefault && !entry.isEdge && entry.historyIndex <= historyIndex.value).slice(-4))
const canReturnContext = computed(() => contextReturnIndex.value >= 0 && contextReturnIndex.value < historyEntries.value.length)

function entityConfig(type) { return ENTITY_TYPES[type] || ENTITY_TYPES.position }
function relationConfig(type) { return RELATION_TYPES[type] || RELATION_TYPES.contains_level }
function nodeVisual(type) { return NODE_VISUALS[type] || DEFAULT_NODE_VISUAL }
function nodeRingIndex(id) { return NODE_RING_INDEX.get(graphData.nodes.find((node) => node.id === id)?.type) ?? -1 }
function formatNumber(value) { return Number(value || 0).toLocaleString('zh-CN') }
function filterPayload(extra = {}) { return { mode: activeMode.value, nodeLimit: nodeLimit.value, entityTypes: entityFilters.value, relationTypes: relationFilters.value, minConfidence: minConfidence.value, ...extra } }
function graphViewportSize() {
  const element = stageRef.value || canvasRef.value
  return {
    width: Math.max(320, Math.round(element?.clientWidth || 960)),
    height: Math.max(360, Math.round(element?.clientHeight || 560))
  }
}

function clearHighlightChain() {
  highlightedNodeIds = new Set()
  highlightedEdgeIds = new Set()
}

function currentNodePosition(id = '') {
  const cached = id ? layoutPositions.get(id) : null
  if (cached) return { ...cached }
  try {
    const position = id ? graph?.getElementPosition(id) : null
    if (position && Number.isFinite(position[0]) && Number.isFinite(position[1])) {
      return { x: position[0], y: position[1] }
    }
  } catch {
    // Fall through to the center when the graph is between render cycles.
  }
  const { width, height } = graphViewportSize()
  return { x: width / 2, y: height / 2 }
}

function nodeCollisionRadius(node) {
  const visual = nodeVisual(node.type)
  return Math.max(42, Math.max(...visual.size) / 2 + 12)
}

function nodeCollisionBox(node) {
  const visual = nodeVisual(node.type)
  const [width = 48, height = width] = visual.size
  return {
    halfWidth: width / 2 + COLLISION_PADDING,
    halfHeight: height / 2 + COLLISION_PADDING
  }
}

function renderedNodePosition(id) {
  try {
    const position = graph?.getElementPosition(id)
    if (position && Number.isFinite(position[0]) && Number.isFinite(position[1])) {
      return { x: position[0], y: position[1] }
    }
  } catch {
    // Use the cached layout while G6 is between drag frames.
  }
  return layoutPositions.get(id) ? { ...layoutPositions.get(id) } : null
}

function captureNodePositions() {
  return new Map(graphData.nodes.map((node) => [node.id, renderedNodePosition(node.id)]).filter(([, position]) => position))
}

function nodeOverlap(sourceId, targetId, positions) {
  const sourceNode = graphData.nodes.find((node) => node.id === sourceId)
  const targetNode = graphData.nodes.find((node) => node.id === targetId)
  const source = positions.get(sourceId)
  const target = positions.get(targetId)
  if (!sourceNode || !targetNode || !source || !target) return null
  const sourceBox = nodeCollisionBox(sourceNode)
  const targetBox = nodeCollisionBox(targetNode)
  const dx = target.x - source.x
  const dy = target.y - source.y
  const spanX = sourceBox.halfWidth + targetBox.halfWidth
  const spanY = sourceBox.halfHeight + targetBox.halfHeight
  const overlapX = spanX - Math.abs(dx)
  const overlapY = spanY - Math.abs(dy)
  if (overlapX <= 0 || overlapY <= 0) return null
  return { dx, dy, spanX, spanY, overlapX, overlapY }
}

function collisionNodeIds() {
  if (!selectedNodeId.value && !selectedEdgeId.value) return new Set(graphData.nodes.map((node) => node.id))
  return new Set([...highlightedNodeIds].filter((id) => graphData.nodes.some((node) => node.id === id)))
}

function pushCollidingNodes(sourceId, rootId, direction, positions, participants, changed, ancestors = new Set(), depth = 0) {
  if (depth > participants.size) return
  const nextAncestors = new Set(ancestors).add(sourceId)
  participants.forEach((targetId) => {
    if (targetId === sourceId || targetId === rootId || nextAncestors.has(targetId)) return
    const overlap = nodeOverlap(sourceId, targetId, positions)
    if (!overlap) return

    const normalizedX = Math.abs(direction.x) / Math.max(overlap.spanX, 1)
    const normalizedY = Math.abs(direction.y) / Math.max(overlap.spanY, 1)
    const useHorizontal = normalizedX || normalizedY
      ? normalizedX >= normalizedY
      : overlap.overlapX / overlap.spanX <= overlap.overlapY / overlap.spanY
    const target = positions.get(targetId)
    const displacement = useHorizontal
      ? { x: (Math.sign(direction.x) || Math.sign(overlap.dx) || 1) * (overlap.overlapX + 0.5), y: 0 }
      : { x: 0, y: (Math.sign(direction.y) || Math.sign(overlap.dy) || 1) * (overlap.overlapY + 0.5) }

    positions.set(targetId, { x: target.x + displacement.x, y: target.y + displacement.y })
    changed.add(targetId)
    pushCollidingNodes(targetId, rootId, displacement, positions, participants, changed, nextAncestors, depth + 1)
  })
}

function resolveDraggedMotion(id, start, target) {
  const positions = captureNodePositions()
  const participants = collisionNodeIds()
  const changed = new Set()
  positions.set(id, { ...start })
  const movement = { x: target.x - start.x, y: target.y - start.y }
  const distance = Math.hypot(movement.x, movement.y)
  const steps = Math.min(COLLISION_MAX_STEPS, Math.max(1, Math.ceil(distance / COLLISION_STEP)))

  for (let step = 1; step <= steps; step += 1) {
    const ratio = step / steps
    positions.set(id, { x: start.x + movement.x * ratio, y: start.y + movement.y * ratio })
    pushCollidingNodes(id, id, movement, positions, participants, changed)
  }
  positions.set(id, { ...target })
  return { positions, changed }
}

function applyDraggedCollision() {
  dragCollisionFrame = 0
  const state = dragCollisionState
  if (!state || state.targetGraph !== graph || viewDimension.value !== '2d') {
    dragCollisionState = null
    return
  }
  const target = renderedNodePosition(state.id)
  if (!target) return
  const { positions, changed } = resolveDraggedMotion(state.id, state.previous, target)
  const updates = {}
  changed.forEach((id) => {
    const position = positions.get(id)
    if (!position) return
    layoutPositions.set(id, { ...position })
    updates[id] = [position.x, position.y]
  })
  layoutPositions.set(state.id, { ...target })
  if (Object.keys(updates).length) graph.translateElementTo(updates, false)
  state.previous = { ...target }
  if (state.ending) dragCollisionState = null
}

function scheduleDraggedCollision(id, ending = false) {
  if (!graph || viewDimension.value !== '2d') return
  if (!dragCollisionState || dragCollisionState.id !== id || dragCollisionState.targetGraph !== graph) {
    const position = renderedNodePosition(id)
    if (!position) return
    dragCollisionState = { id, previous: position, ending, targetGraph: graph }
  } else if (ending) dragCollisionState.ending = true
  if (!dragCollisionFrame) dragCollisionFrame = window.requestAnimationFrame(applyDraggedCollision)
}

function beginDraggedCollision(id) {
  const position = renderedNodePosition(id)
  if (!graph || !position) return
  dragCollisionState = { id, previous: position, ending: false, targetGraph: graph }
}

function cancelDraggedCollision() {
  window.cancelAnimationFrame(dragCollisionFrame)
  dragCollisionFrame = 0
  dragCollisionState = null
}

function separateAllNodeOverlaps() {
  const positions = captureNodePositions()
  const ids = graphData.nodes.map((node) => node.id).filter((id) => positions.has(id))
  let changed = false
  for (let iteration = 0; iteration < 24; iteration += 1) {
    let moved = false
    for (let sourceIndex = 0; sourceIndex < ids.length; sourceIndex += 1) {
      for (let targetIndex = sourceIndex + 1; targetIndex < ids.length; targetIndex += 1) {
        const sourceId = ids[sourceIndex]
        const targetId = ids[targetIndex]
        const overlap = nodeOverlap(sourceId, targetId, positions)
        if (!overlap) continue
        const useHorizontal = overlap.overlapX / overlap.spanX <= overlap.overlapY / overlap.spanY
        const source = positions.get(sourceId)
        const target = positions.get(targetId)
        const sign = useHorizontal
          ? (Math.sign(overlap.dx) || (sourceId.localeCompare(targetId) < 0 ? 1 : -1))
          : (Math.sign(overlap.dy) || (sourceId.localeCompare(targetId) < 0 ? 1 : -1))
        const shift = (useHorizontal ? overlap.overlapX : overlap.overlapY) / 2 + 0.3
        if (useHorizontal) {
          source.x -= sign * shift
          target.x += sign * shift
        } else {
          source.y -= sign * shift
          target.y += sign * shift
        }
        moved = true
        changed = true
      }
    }
    if (!moved) break
  }
  if (changed) positions.forEach((position, id) => layoutPositions.set(id, { ...position }))
  return changed
}

function relaxAdditionalNodePositions(nodes) {
  if (nodes.length < 1) return
  const originalPositions = new Map(nodes.map((node) => [node.id, { ...layoutPositions.get(node.id) }]))

  // Keep existing positions fixed and resolve only the newly introduced branch.
  for (let iteration = 0; iteration < 3; iteration += 1) {
    nodes.forEach((node) => {
      const position = layoutPositions.get(node.id)
      if (!position) return
      let pushX = 0
      let pushY = 0
      let collisions = 0
      layoutPositions.forEach((other, otherId) => {
        if (otherId === node.id) return
        const otherNode = graphData.nodes.find((item) => item.id === otherId)
        if (!otherNode) return
        const minimumDistance = nodeCollisionRadius(node) + nodeCollisionRadius(otherNode)
        const deltaX = position.x - other.x
        const deltaY = position.y - other.y
        const distance = Math.hypot(deltaX, deltaY)
        if (distance >= minimumDistance) return
        const safeDistance = Math.max(distance, 1)
        const overlap = minimumDistance - safeDistance
        pushX += deltaX / safeDistance * overlap
        pushY += deltaY / safeDistance * overlap
        collisions += 1
      })
      if (!collisions) return
      const magnitude = Math.hypot(pushX, pushY) || 1
      const step = Math.min(16, magnitude / collisions * 0.42)
      const next = {
        x: position.x + pushX / magnitude * step,
        y: position.y + pushY / magnitude * step
      }
      const origin = originalPositions.get(node.id)
      const shift = Math.hypot(next.x - origin.x, next.y - origin.y)
      if (shift > 32) {
        const ratio = 32 / shift
        next.x = origin.x + (next.x - origin.x) * ratio
        next.y = origin.y + (next.y - origin.y) * ratio
      }
      layoutPositions.set(node.id, next)
    })
  }
}

function placeAdditionalNodes(nodes, sourceId = '') {
  if (!nodes.length) return
  const origin = currentNodePosition(sourceId)
  const occupied = [...layoutPositions.values()].map((point) => ({ ...point }))
  nodes.forEach((node, index) => {
    const baseAngle = -Math.PI / 2 + index * Math.PI * 2 / Math.max(1, nodes.length)
    let nextPosition = null
    for (let ring = 0; ring < 5 && !nextPosition; ring += 1) {
      const radius = 175 + ring * 92
      for (let step = 0; step < 12; step += 1) {
        const angle = baseAngle + step * Math.PI / 6
        const candidate = {
          x: origin.x + Math.cos(angle) * radius,
          y: origin.y + Math.sin(angle) * radius
        }
        if (occupied.every((point) => Math.hypot(point.x - candidate.x, point.y - candidate.y) >= 92)) {
          nextPosition = candidate
          break
        }
      }
    }
    nextPosition ||= {
      x: origin.x + 210 + (index % 4) * 126,
      y: origin.y + (Math.floor(index / 4) - 1) * 108
    }
    layoutPositions.set(node.id, nextPosition)
    occupied.push(nextPosition)
  })
  relaxAdditionalNodePositions(nodes)
}

function graphAnimationOptions(enabled = true) {
  return !enabled || prefersReducedMotion.value ? false : { duration: 360, easing: 'ease-out' }
}

function enqueueGraphStateUpdate(targetGraph, states, version = interactionVersion) {
  graphStateQueue = graphStateQueue
    .catch(() => undefined)
    .then(() => targetGraph === graph && version === interactionVersion ? targetGraph.setElementState(states, false) : undefined)
  return graphStateQueue
}

function beginGraphInteraction() {
  interactionVersion += 1
  return interactionVersion
}

function buildChapterPositions() {
  const positions = new Map()
  const comboPadding = { top: 54, right: 34, bottom: 34, left: 34 }
  const regionGap = { x: 200, y: 180 }
  const slots = {
    position: { column: 0, row: 0 },
    level: { column: 1, row: 0 },
    skill: { column: 0, row: 1 },
    tech_stack: { column: 1, row: 1 },
    industry: { column: 2, row: 0 }
  }
  const clusters = new Map()

  EXPLORE_ENTITY_TYPES.forEach((type) => {
    const nodes = graphData.nodes.filter((node) => node.type === type).slice().sort(compareGraphNodes)
    if (!nodes.length) return
    const [nodeWidth, nodeHeight] = nodeVisual(type).size
    const columns = Math.min(7, Math.max(1, Math.ceil(Math.sqrt(nodes.length * 1.4))))
    const rows = Math.ceil(nodes.length / columns)
    const spacingX = Math.max(108, nodeWidth + 28)
    const spacingY = Math.max(96, nodeHeight + 24)
    const contentWidth = nodeWidth + Math.max(0, columns - 1) * spacingX
    const contentHeight = nodeHeight + Math.max(0, rows - 1) * spacingY
    clusters.set(type, {
      nodes,
      columns,
      spacingX,
      spacingY,
      contentWidth,
      contentHeight,
      outerWidth: contentWidth + comboPadding.left + comboPadding.right,
      outerHeight: contentHeight + comboPadding.top + comboPadding.bottom,
      ...slots[type]
    })
  })

  const columnWidths = [0, 1, 2].map((column) => Math.max(0, ...[...clusters.values()].filter((cluster) => cluster.column === column).map((cluster) => cluster.outerWidth)))
  const rowHeights = [0, 1].map((row) => Math.max(0, ...[...clusters.values()].filter((cluster) => cluster.row === row).map((cluster) => cluster.outerHeight)))
  const columnOrigins = columnWidths.reduce((origins, width, index) => {
    if (!index) return [180]
    const previousWidth = columnWidths[index - 1]
    origins.push(origins[index - 1] + previousWidth + (previousWidth && width ? regionGap.x : 0))
    return origins
  }, [])
  const rowOrigins = [170, 170 + rowHeights[0] + (rowHeights[0] && rowHeights[1] ? regionGap.y : 0)]

  clusters.forEach((cluster) => {
    const contentX = columnOrigins[cluster.column] + (columnWidths[cluster.column] - cluster.outerWidth) / 2 + comboPadding.left
    const contentY = rowOrigins[cluster.row] + (rowHeights[cluster.row] - cluster.outerHeight) / 2 + comboPadding.top
    cluster.nodes.forEach((node, index) => {
      const row = Math.floor(index / cluster.columns)
      const column = index % cluster.columns
      const rowCount = Math.min(cluster.columns, cluster.nodes.length - row * cluster.columns)
      const centeredOffset = (cluster.columns - rowCount) * cluster.spacingX / 2
      positions.set(node.id, {
        x: contentX + centeredOffset + column * cluster.spacingX,
        y: contentY + row * cluster.spacingY
      })
    })
  })

  return positions
}

function compareGraphNodes(a, b) {
  return b.heat - a.heat || a.rank - b.rank || a.id.localeCompare(b.id)
}

function normalizeAngle(angle) {
  const fullTurn = Math.PI * 2
  return ((angle % fullTurn) + fullTurn) % fullTurn
}

function linkedInnerAngle(nodeId, positions, centerX, centerY) {
  let vectorX = 0
  let vectorY = 0
  let linkedCount = 0

  graphData.edges.forEach((edge) => {
    const neighbourId = edge.source === nodeId ? edge.target : edge.target === nodeId ? edge.source : ''
    const neighbour = neighbourId ? positions.get(neighbourId) : null
    if (!neighbour) return
    const angle = Math.atan2(neighbour.y - centerY, neighbour.x - centerX)
    vectorX += Math.cos(angle)
    vectorY += Math.sin(angle)
    linkedCount += 1
  })

  return linkedCount ? Math.atan2(vectorY, vectorX) : null
}

function buildOrbitPositions() {
  const { width, height } = graphViewportSize()
  const centerX = Math.round(width * .52)
  const centerY = Math.round(height * .53)
  const positions = new Map()
  let previousRadius = 0

  ORBIT_RINGS.forEach((ring, ringIndex) => {
    const nodes = graphData.nodes
      .filter((node) => ring.types.includes(node.type))
      .slice()
      .sort(compareGraphNodes)
    if (!nodes.length) return

    const maxNodeWidth = Math.max(...nodes.map((node) => nodeVisual(node.type).size[0]))
    const circumferenceRadius = nodes.length * (maxNodeWidth + 54) / (Math.PI * 2)
    const radius = Math.max(ring.radius, circumferenceRadius, previousRadius ? previousRadius + 164 : 0)
    previousRadius = radius
    const step = Math.PI * 2 / nodes.length
    const phase = ring.offset + (ringIndex % 2 ? step / 2 : 0)
    const rankedNodes = nodes
      .map((node, index) => ({
        node,
        preferred: linkedInnerAngle(node.id, positions, centerX, centerY),
        fallback: phase + index * step
      }))
      .sort((a, b) => normalizeAngle(a.preferred ?? a.fallback) - normalizeAngle(b.preferred ?? b.fallback))

    rankedNodes.forEach(({ node }, index) => {
      const angle = phase + index * step
      positions.set(node.id, {
        x: centerX + Math.cos(angle) * radius,
        y: centerY + Math.sin(angle) * radius
      })
    })
  })

  const unassigned = graphData.nodes.filter((node) => !positions.has(node.id)).slice().sort(compareGraphNodes)
  const fallbackRadius = 880
  unassigned.forEach((node, index) => {
    const angle = -Math.PI / 2 + index * Math.PI * 2 / Math.max(1, unassigned.length)
    positions.set(node.id, {
      x: centerX + Math.cos(angle) * fallbackRadius,
      y: centerY + Math.sin(angle) * fallbackRadius
    })
  })

  return positions
}

function seededRandom(seed) {
  let state = seed >>> 0
  return () => {
    state += 0x6D2B79F5
    let value = state
    value = Math.imul(value ^ value >>> 15, value | 1)
    value ^= value + Math.imul(value ^ value >>> 7, value | 61)
    return ((value ^ value >>> 14) >>> 0) / 4294967296
  }
}

function buildKnowledgePositions() {
  const { width, height } = graphViewportSize()
  const random = seededRandom(knowledgeLayoutSeed)
  const centerX = width / 2
  const centerY = height / 2
  const spreadX = Math.max(width * .92, Math.sqrt(graphData.nodes.length) * 180)
  const spreadY = Math.max(height * .82, Math.sqrt(graphData.nodes.length) * 122)
  const simulationNodes = graphData.nodes.map((node) => ({
    id: node.id,
    node,
    x: centerX + (random() - .5) * spreadX,
    y: centerY + (random() - .5) * spreadY
  }))
  const nodeIds = new Set(simulationNodes.map((node) => node.id))
  const simulationLinks = renderedEdges.value
    .filter((edge) => nodeIds.has(edge.source) && nodeIds.has(edge.target))
    .map((edge) => ({ source: edge.source, target: edge.target, type: edge.type }))
  const simulation = forceSimulation(simulationNodes)
    .randomSource(random)
    .force('link', forceLink(simulationLinks)
      .id((node) => node.id)
      .distance((link) => link.type === 'related_position' ? 190 : 150)
      .strength((link) => link.type === 'related_position' ? .11 : .24))
    .force('charge', forceManyBody().strength(-510).distanceMin(80).distanceMax(820))
    .force('collision', forceCollide((node) => nodeCollisionRadius(node.node) + 18).strength(1).iterations(4))
    .force('center', forceCenter(centerX, centerY))
    .force('x', forceX(centerX).strength(.014))
    .force('y', forceY(centerY).strength(.018))
    .stop()

  for (let tick = 0; tick < 280; tick += 1) simulation.tick()

  const positions = new Map()
  simulationNodes.forEach((node) => positions.set(node.id, { x: node.x, y: node.y }))

  return positions
}

function buildPanoramaPositions() {
  if (layoutMode.value === 'orbit') return buildOrbitPositions()
  if (layoutMode.value === 'knowledge') return buildKnowledgePositions()
  return buildChapterPositions()
}

function graphViewportPadding() {
  if (layoutMode.value === 'orbit') return [72, 96, 72, 96]
  if (layoutMode.value === 'knowledge') return [88, 110, 88, 110]
  return [118, 118, 118, 118]
}

function buildComboData() {
  if (layoutMode.value !== 'chapter') return []
  return EXPLORE_ENTITY_TYPES
    .filter((type) => graphData.nodes.some((node) => node.type === type))
    .map((type) => {
      const config = entityConfig(type)
      return {
        id: `type-${type}`,
        data: { kind: 'entity-type', type, title: config.label, color: config.color, count: graphData.nodes.filter((node) => node.type === type).length }
      }
    })
}

function toG6Data() {
  return {
    nodes: graphData.nodes.map((node) => ({
      id: node.id,
      combo: layoutMode.value === 'chapter' ? `type-${node.type}` : undefined,
      data: { ...node },
      style: layoutPositions.get(node.id)
    })),
    edges: renderedEdges.value.map((edge) => ({ id: edge.id, source: edge.source, target: edge.target, data: { ...edge } })),
    combos: buildComboData()
  }
}

function createGraph() {
  if (!canvasRef.value || graph) return
  const { width, height } = graphViewportSize()
  graph = new Graph({
    container: canvasRef.value, width, height, padding: graphViewportPadding(), background: 'transparent', data: toG6Data(),
    node: {
      type: (datum) => nodeVisual(datum.data.type).shape,
      style: (datum) => {
        const config = entityConfig(datum.data.type)
        const visual = nodeVisual(datum.data.type)
        return {
          size: visual.size,
          radius: visual.radius,
          fill: config.color,
          stroke: '#FFFFFF',
          lineWidth: 2,
          shadowColor: 'rgba(30, 64, 175, 0.12)',
          shadowBlur: 5,
          shadowOffsetY: 1,
          labelText: datum.data.name,
          labelFill: '#FFFFFF',
          labelFontSize: datum.data.type === 'level' || datum.data.type === 'skill' ? 10.5 : 11.5,
          labelFontWeight: 600,
          labelPlacement: 'center',
          labelMaxWidth: visual.size[0] - (datum.data.type === 'skill' ? 10 : 16),
          labelWordWrap: true,
          labelMaxLines: 8,
          cursor: 'pointer'
        }
      },
      state: {
        selected: { opacity: 1, lineWidth: 4, stroke: '#172033', shadowColor: '#F56C2D', shadowBlur: 16 },
        active: { opacity: 1, lineWidth: 3, stroke: '#FFFFFF', shadowBlur: 12 },
        inactive: { opacity: .08 }
      }
    },
    combo: {
      type: (datum) => datum.data?.kind === 'orbit-chapter' ? 'circle' : 'rect',
      style: (datum) => {
        const data = datum.data || {}
        const isOrbit = data.kind === 'orbit-chapter'
        const isChapter = data.kind === 'chapter'
        if (isOrbit) {
          return {
            fill: data.color,
            fillOpacity: .018,
            stroke: `${data.color}38`,
            lineWidth: 1,
            lineDash: [5, 9],
            padding: 44,
            labelText: `${data.title}  ${data.count}`,
            labelFill: data.color,
            labelFontSize: 11,
            labelFontWeight: 700,
            labelPlacement: 'top',
            labelBackground: true,
            labelBackgroundFill: '#F6FAF9',
            labelBackgroundOpacity: .96,
            labelBackgroundPadding: [3, 7, 3, 7],
            pointerEvents: 'none',
            labelPointerEvents: 'none',
            draggable: false,
            droppable: false,
            cursor: 'default'
          }
        }
        return {
          fill: isChapter ? '#FFFFFF' : `${data.color}0D`,
          fillOpacity: isChapter ? .72 : .92,
          stroke: isChapter ? '#CBD5E1' : `${data.color}55`,
          lineWidth: isChapter ? 1.2 : 1,
          lineDash: isChapter ? [8, 6] : undefined,
          radius: isChapter ? 12 : 8,
          padding: isChapter ? [72, 46, 42, 46] : [54, 34, 34, 34],
          labelText: `${data.title}  ${data.count}`,
          labelFill: isChapter ? '#172033' : data.color,
          labelFontSize: isChapter ? 15 : 12,
          labelFontWeight: 700,
          labelPlacement: 'top-left',
          labelOffsetX: isChapter ? 10 : 7,
          labelOffsetY: isChapter ? 12 : 8,
          labelBackground: true,
          labelBackgroundFill: '#FFFFFF',
          labelBackgroundOpacity: .96,
          labelBackgroundPadding: isChapter ? [5, 8, 5, 8] : [3, 6, 3, 6],
          pointerEvents: 'none',
          labelPointerEvents: 'none',
          draggable: false,
          droppable: false,
          cursor: 'default'
        }
      }
    },
    edge: {
      type: (datum) => layoutMode.value === 'orbit' && nodeRingIndex(datum.source) !== nodeRingIndex(datum.target) ? 'line' : 'quadratic',
      style: (datum) => {
        const config = relationConfig(datum.data.type)
        const curveDirection = String(datum.id).split('').reduce((sum, char) => sum + char.charCodeAt(0), 0) % 2 ? 1 : -1
        return {
          stroke: config.color,
          lineWidth: Math.max(1.2, datum.data.weight / 10),
          opacity: layoutMode.value === 'knowledge' ? (noiseReduction.value ? .7 : .58) : noiseReduction.value ? .68 : .5,
          curveOffset: 18 * curveDirection,
          lineDash: datum.data.type === 'similar_to' ? [5, 4] : undefined,
          endArrow: true,
          endArrowSize: 3,
          labelText: datum.data.label,
          labelFill: 'rgba(71, 85, 105, 0.34)',
          labelFontSize: 10,
          labelBackground: true,
          labelBackgroundFill: '#F7FAFC',
          labelBackgroundOpacity: .72,
          labelBackgroundPadding: [1, 3, 1, 3],
          cursor: 'pointer'
        }
      },
      state: {
        selected: { lineWidth: 3.2, opacity: 1, endArrow: true, endArrowSize: 6, labelFill: '#344054', labelFontSize: 10, labelBackgroundOpacity: .98 },
        active: { lineWidth: 2.35, opacity: 1, endArrow: true, endArrowSize: 5, labelFill: '#344054', labelFontSize: 9.5, labelBackgroundOpacity: .98 },
        inactive: { opacity: .008, labelOpacity: 0 }
      }
    },
    behaviors: [
      'drag-canvas',
      'zoom-canvas',
      { type: 'drag-element', animation: false, hideEdge: 'none' }
    ],
    animation: false
  })
  graph.on(NodeEvent.CLICK, (event) => handleNodeClick(event.target.id))
  graph.on(NodeEvent.DRAG_START, (event) => beginDraggedCollision(event.target.id))
  graph.on(NodeEvent.DRAG, (event) => scheduleDraggedCollision(event.target.id))
  graph.on(NodeEvent.DRAG_END, (event) => scheduleDraggedCollision(event.target.id, true))
  graph.on(EdgeEvent.CLICK, (event) => selectEdge(event.target.id))
  graph.on(CanvasEvent.CLICK, () => clearSelection())
  graph.on('aftertransform', updateZoom)
}

async function renderGraph(reflow = false, resetViewport = false, animateViewport = false, version = interactionVersion) {
  await nextTick()
  if (version !== interactionVersion || viewDimension.value !== '2d') return false
  if (reflow || !layoutPositions.size) layoutPositions = buildPanoramaPositions()
  if (version !== interactionVersion) return false
  if (!graph) createGraph()
  const targetGraph = graph
  if (!targetGraph || version !== interactionVersion) return false
  targetGraph.setData(toG6Data())
  if (reflow) {
    await targetGraph.render()
  } else await targetGraph.draw()
  if (targetGraph !== graph || version !== interactionVersion) return false
  if (resetViewport) {
    await targetGraph.fitView({ when: 'always' }, graphAnimationOptions(animateViewport))
    if (targetGraph !== graph || version !== interactionVersion) return false
    const preferredZoom = preferredGraphZoom()
    await targetGraph.zoomTo(preferredZoom, false, targetGraph.getCanvasCenter())
    if (targetGraph !== graph || version !== interactionVersion) return false
  }
  updateZoom()
  if (selectedNodeId.value) await setSelectedState(selectedNodeId.value, true, version)
  return targetGraph === graph && version === interactionVersion
}

async function loadGraph(version = beginGraphInteraction()) {
  const loadSequence = ++graphLoadSequence
  loading.value = true
  errorMessage.value = ''
  selectedNodeId.value = ''
  selectedEdgeId.value = ''
  clearHighlightChain()
  try {
    const result = await getInitialGraph(filterPayload())
    if (version !== interactionVersion) return false
    Object.assign(graphData, { nodes: result.nodes, edges: result.edges })
    Object.assign(graphResult, { totalMatched: result.totalMatched, truncated: result.truncated, source: result.source })
    if (result.stats) Object.assign(graphStats, result.stats)
    expandedIds.clear()
    branchPositionIds.clear()
    contextReturnIndex.value = -1
    const animateEntrance = viewDimension.value === '2d' && shouldAnimate2DEntrance
    if (viewDimension.value === '2d') {
      if (!await renderGraph(true, true, animateEntrance, version)) return false
      shouldAnimate2DEntrance = false
    } else {
      await nextTick()
      if (version !== interactionVersion) return false
    }
    initializeHistory()
    return true
  }
  catch (error) {
    if (version !== interactionVersion) return false
    errorMessage.value = error?.response?.data?.message || error.message || '请检查全景图谱接口与网络连接。'
    Object.assign(graphData, { nodes: [], edges: [] })
    return false
  }
  finally {
    if (loadSequence === graphLoadSequence) loading.value = false
  }
}
function resetFilters() { entityFilters.value = [...EXPLORE_ENTITY_TYPES]; relationFilters.value = Object.keys(RELATION_TYPES); minConfidence.value = 75; nodeLimit.value = 30; loadGraph() }
function toggleEntityType(type) { const index = entityFilters.value.indexOf(type); if (index >= 0) entityFilters.value.splice(index, 1); else entityFilters.value.push(type); if (!entityFilters.value.length) entityFilters.value.push(type); loadGraph() }
function openSearchDock() { searchDockOpen.value = true }
function handleNodeLimitChange(value) {
  nodeLimit.value = Math.min(500, Math.max(25, Number(value) || 30))
  loadGraph()
}
async function querySearch(query, callback) { try { callback(await searchEntities(query, { limit: 12, entityTypes: entityFilters.value })) } catch { callback([]) } }
async function handleSearchSelect(item) {
  const searchVersion = beginGraphInteraction()
  searchText.value = item.name
  if (graphData.nodes.some((node) => node.id === item.id)) {
    await focusNode(item.id, true, searchVersion)
    if (searchVersion !== interactionVersion) return
    searchDockOpen.value = false
    return
  }
  syncCurrentHistoryState()
  const node = normalizeNode(item, graphData.nodes.length)
  graphData.nodes.push(node)
  const shouldReflow = viewDimension.value === '2d' && layoutMode.value === 'knowledge'
  if (!shouldReflow) placeAdditionalNodes([node])
  await renderGraph(shouldReflow, false, false, searchVersion)
  if (searchVersion !== interactionVersion) return
  await focusNode(node.id, false, searchVersion)
  if (searchVersion !== interactionVersion) return
  pushHistory(node)
  syncCurrentHistoryState()
  searchDockOpen.value = false
  ElMessage.success(`已定位 ${node.name}`)
}
async function handleSearchEnter() { const results = await searchEntities(searchText.value, { limit: 1, entityTypes: entityFilters.value }); if (results[0]) await handleSearchSelect(results[0]); else ElMessage.warning('未找到匹配实体') }
async function handleNodeClick(id) {
  await selectNode(id)
}

async function revealDirectRelations(id, version = interactionVersion) {
  const relationGraph = getDirectRelations(id, {
    entityTypes: entityFilters.value,
    relationTypes: relationFilters.value
  })
  const existingNodeIds = new Set(graphData.nodes.map((node) => node.id))
  const newNodes = relationGraph.nodes
    .filter((node) => !existingNodeIds.has(node.id))
    .map((node, index) => normalizeNode(node, graphData.nodes.length + index))
  graphData.nodes.push(...newNodes)
  graphData.edges = relationGraph.edges.map(normalizeEdge)
  placeAdditionalNodes(newNodes, id)
  expandedIds.clear()
  expandedIds.add(id)
  branchPositionIds.clear()
  contextReturnIndex.value = -1
  if (viewDimension.value === '2d') await renderGraph(false, false, false, version)
  return graphData.edges.length > 0
}
async function returnToPreviousContext() {
  if (!canReturnContext.value) return
  await jumpHistory(contextReturnIndex.value)
}
async function clearGraphStates(version = interactionVersion) {
  if (!graph) return
  const targetGraph = graph
  const ids = [...graphData.nodes.map((node) => node.id), ...renderedEdges.value.map((edge) => edge.id)]
  await enqueueGraphStateUpdate(targetGraph, Object.fromEntries(ids.map((id) => [id, []])), version)
}
async function setSelectedState(id, extendHighlight = false, version = interactionVersion) {
  if (!graph || !id) return
  const node = graphData.nodes.find((item) => item.id === id)
  const edge = renderedEdges.value.find((item) => item.id === id)
  if (!node && !edge) return clearGraphStates()

  if (node) {
    const targetGraph = graph
    const incidentEdges = renderedEdges.value.filter((item) => item.source === id || item.target === id)
    if (!extendHighlight) clearHighlightChain()
    incidentEdges.forEach((item) => {
      highlightedEdgeIds.add(item.id)
      highlightedNodeIds.add(item.source)
      highlightedNodeIds.add(item.target)
    })
    highlightedNodeIds.add(id)
    const states = {}
    graphData.nodes.forEach((item) => { states[item.id] = item.id === id ? ['selected'] : highlightedNodeIds.has(item.id) ? ['active'] : ['inactive'] })
    renderedEdges.value.forEach((item) => { states[item.id] = highlightedEdgeIds.has(item.id) ? ['active'] : ['inactive'] })
    await enqueueGraphStateUpdate(targetGraph, states, version)
    return
  }

  clearHighlightChain()
  const targetGraph = graph
  const endpointIds = new Set([edge.source, edge.target])
  endpointIds.forEach((nodeId) => highlightedNodeIds.add(nodeId))
  highlightedEdgeIds.add(edge.id)
  const states = {}
  graphData.nodes.forEach((item) => { states[item.id] = endpointIds.has(item.id) ? ['active'] : ['inactive'] })
  renderedEdges.value.forEach((item) => { states[item.id] = item.id === id ? ['selected'] : ['inactive'] })
  await enqueueGraphStateUpdate(targetGraph, states, version)
}
async function selectNode(id, addHistory = true, version = beginGraphInteraction()) {
  const node = graphData.nodes.find((item) => item.id === id)
  if (!node) return false
  if (addHistory) syncCurrentHistoryState()
  await revealDirectRelations(id, version)
  if (version !== interactionVersion) return false
  clearHighlightChain()
  selectedNodeId.value = id
  selectedEdgeId.value = ''
  inspectorOpen.value = true
  if (viewDimension.value === '2d') {
    await setSelectedState(id, false, version)
  } else {
    // 3D 场景可能在一跳关系注入后先完成重建，再收到 selectedId；
    // 等待 props 刷新后显式重算活动边，避免初次点击只高亮节点。
    await graph3dRef.value?.refreshSelection?.(id)
  }
  if (version !== interactionVersion) return false
  if (addHistory) pushHistory(node)
  return true
}
async function selectEdge(id, addHistory = true) {
  const edge = graphData.edges.find((item) => item.id === id)
  if (!edge) return
  const version = beginGraphInteraction()
  if (addHistory) syncCurrentHistoryState()
  clearHighlightChain()
  selectedNodeId.value = ''
  selectedEdgeId.value = id
  inspectorOpen.value = true
  await setSelectedState(id, false, version)
  if (version !== interactionVersion) return
  if (addHistory) pushEdgeHistory(edge)
}
async function clearSelection(addHistory = true) {
  const version = beginGraphInteraction()
  if (addHistory) syncCurrentHistoryState()
  const viewport = captureGraphViewport()
  const currentPositions = captureNodePositions()
  const result = await getInitialGraph(filterPayload())
  if (version !== interactionVersion) return
  searchText.value = ''
  selectedNodeId.value = ''
  selectedEdgeId.value = ''
  clearHighlightChain()
  Object.assign(graphData, { nodes: result.nodes, edges: [] })
  Object.assign(graphResult, { totalMatched: result.totalMatched, truncated: result.truncated, source: result.source })
  if (result.stats) Object.assign(graphStats, result.stats)
  const fallbackPositions = buildPanoramaPositions()
  layoutPositions = new Map(graphData.nodes.map((node) => [
    node.id,
    currentPositions.get(node.id) || fallbackPositions.get(node.id)
  ]).filter(([, position]) => position))
  expandedIds.clear()
  branchPositionIds.clear()
  contextReturnIndex.value = -1
  if (viewDimension.value === '2d') {
    cancelDraggedCollision()
    separateAllNodeOverlaps()
    graph?.destroy()
    graph = null
    graphStateQueue = Promise.resolve()
    if (!await renderGraph(false, false, false, version)) return
    if (version !== interactionVersion) return
    await restoreGraphViewport(viewport, version)
  }
  else await nextTick()
  if (version !== interactionVersion) return
  if (addHistory) pushDefaultHistory()
}
function captureGraphViewport() {
  if (viewDimension.value !== '2d' || !graph) return null
  try {
    const viewportCenter = graph.getCanvasCenter()
    const center = graph.getCanvasByViewport(viewportCenter)
    return { zoom: graph.getZoom(), center: [center[0], center[1]] }
  } catch {
    return null
  }
}
async function restoreGraphViewport(viewport, version = interactionVersion) {
  if (!graph || !viewport || version !== interactionVersion) return false
  const targetGraph = graph
  try {
    const viewportCenter = targetGraph.getCanvasCenter()
    await targetGraph.zoomTo(viewport.zoom, false, viewportCenter)
    if (targetGraph !== graph || version !== interactionVersion) return false
    const currentCenter = targetGraph.getViewportByCanvas(viewport.center)
    await targetGraph.translateBy([
      viewportCenter[0] - currentCenter[0],
      viewportCenter[1] - currentCenter[1]
    ], false)
    if (targetGraph !== graph || version !== interactionVersion) return false
    updateZoom()
    return true
  } catch {
    if (targetGraph === graph && version === interactionVersion) await fitGraph()
    return targetGraph === graph && version === interactionVersion
  }
}
function captureHistoryState(meta = {}) {
  return {
    id: meta.id || '',
    name: meta.name || '默认全景',
    type: meta.type || '',
    isDefault: Boolean(meta.isDefault),
    isEdge: Boolean(meta.isEdge),
    selectedNodeId: selectedNodeId.value,
    selectedEdgeId: selectedEdgeId.value,
    highlightedNodeIds: [...highlightedNodeIds],
    highlightedEdgeIds: [...highlightedEdgeIds],
    nodes: graphData.nodes.map((node) => ({ ...node })),
    edges: graphData.edges.map((edge) => ({ ...edge })),
    expandedIds: [...expandedIds],
    branchPositionIds: [...branchPositionIds],
    contextReturnIndex: contextReturnIndex.value,
    positions: [...layoutPositions.entries()].map(([id, position]) => [id, { ...position }]),
    viewport: captureGraphViewport(),
    searchText: Object.prototype.hasOwnProperty.call(meta, 'searchText') ? meta.searchText : searchText.value
  }
}
function replaceHistoryEntry(index, entry) {
  historyEntries.value = historyEntries.value.map((item, itemIndex) => itemIndex === index ? entry : item)
}
function syncCurrentHistoryState() {
  const current = historyEntries.value[historyIndex.value]
  if (!current) return
  replaceHistoryEntry(historyIndex.value, captureHistoryState(current))
}
function initializeHistory() {
  historyEntries.value = [captureHistoryState({ name: '默认全景', isDefault: true })]
  historyIndex.value = 0
}
function appendHistoryEntry(entry) {
  const current = historyEntries.value[historyIndex.value]
  if (current && current.selectedNodeId === entry.selectedNodeId && current.selectedEdgeId === entry.selectedEdgeId && current.isDefault === entry.isDefault) {
    replaceHistoryEntry(historyIndex.value, entry)
    return
  }
  let entries = [...historyEntries.value.slice(0, historyIndex.value + 1), entry]
  if (entries.length > 21) entries = entries[0]?.isDefault ? [entries[0], ...entries.slice(-20)] : entries.slice(-21)
  historyEntries.value = entries
  historyIndex.value = entries.length - 1
}
function pushHistory(node) {
  appendHistoryEntry(captureHistoryState({ id: node.id, name: node.name, type: node.type }))
}
function pushEdgeHistory(edge) {
  appendHistoryEntry(captureHistoryState({ id: edge.id, name: relationConfig(edge.type).label, isEdge: true }))
}
function pushDefaultHistory() {
  appendHistoryEntry(captureHistoryState({ name: '默认全景', isDefault: true }))
}
async function restoreHistoryEntry(entry, version = interactionVersion) {
  if (!entry) return
  if (entry.nodes && entry.edges) {
    Object.assign(graphData, {
      nodes: entry.nodes.map((node) => ({ ...node })),
      edges: entry.edges.map((edge) => ({ ...edge }))
    })
  }
  expandedIds.clear()
  for (const id of entry.expandedIds || []) expandedIds.add(id)
  branchPositionIds.clear()
  for (const id of entry.branchPositionIds || []) branchPositionIds.add(id)
  contextReturnIndex.value = Number.isInteger(entry.contextReturnIndex) ? entry.contextReturnIndex : -1
  searchText.value = entry.searchText || ''
  selectedNodeId.value = entry.selectedNodeId || ''
  selectedEdgeId.value = entry.selectedEdgeId || ''
  highlightedNodeIds = new Set(entry.highlightedNodeIds || [])
  highlightedEdgeIds = new Set(entry.highlightedEdgeIds || [])
  if (entry.positions?.length) layoutPositions = new Map(entry.positions.map(([id, position]) => [id, { ...position }]))

  if (viewDimension.value === '3d') {
    await nextTick()
    if (version !== interactionVersion) return false
    if (selectedNodeId.value) await graph3dRef.value?.refreshSelection?.(selectedNodeId.value)
    if (version !== interactionVersion) return false
    if (selectedNodeId.value) graph3dRef.value?.focusNode(selectedNodeId.value)
    else graph3dRef.value?.fitView()
    return true
  }

  graph?.destroy()
  graph = null
  graphStateQueue = Promise.resolve()
  if (!await renderGraph(false, false, false, version)) return false
  if (version !== interactionVersion) return false
  if (selectedEdgeId.value) await setSelectedState(selectedEdgeId.value, false, version)
  else if (selectedNodeId.value) await setSelectedState(selectedNodeId.value, false, version)
  if (version !== interactionVersion) return false
  await restoreGraphViewport(entry.viewport, version)
  return version === interactionVersion
}
async function jumpHistory(index) {
  if (index < 0 || index >= historyEntries.value.length || index === historyIndex.value) return
  const version = beginGraphInteraction()
  syncCurrentHistoryState()
  historyIndex.value = index
  await restoreHistoryEntry(historyEntries.value[index], version)
}
async function moveHistory(delta) {
  await jumpHistory(Math.min(historyEntries.value.length - 1, Math.max(0, historyIndex.value + delta)))
}
async function focusNode(id, addHistory = true, version = beginGraphInteraction()) {
  if (!id || !graphData.nodes.some((node) => node.id === id)) return
  const selected = await selectNode(id, addHistory, version)
  if (!selected) return
  if (version !== interactionVersion) return
  if (viewDimension.value === '3d') graph3dRef.value?.focusNode(id)
  else if (graph) await graph.focusElement(id, { duration: 300, easing: 'ease-in-out' })
  if (version !== interactionVersion) return
  if (addHistory) syncCurrentHistoryState()
}
async function changeViewDimension(dimension) {
  if (viewDimension.value === dimension) return
  const version = beginGraphInteraction()
  viewDimension.value = dimension
  await nextTick()
  if (dimension === '3d') {
    shouldAnimate2DEntrance = true
    zoomPercent.value = 150
    if (selectedNodeId.value) {
      await graph3dRef.value?.refreshSelection?.(selectedNodeId.value)
      if (version !== interactionVersion) return
      graph3dRef.value?.focusNode(selectedNodeId.value)
    }
    else graph3dRef.value?.fitView()
    return
  }
  scheduleGraphResize(true, 0)
  // 3D 探索期间仍会更新共享 graphData，但 2D G6 实例不会渲染隐藏画布。
  // 切回 2D 时重建实例，避免有选中实体时对隐藏/旧画布设置状态。
  graph?.destroy()
  graph = null
  graphStateQueue = Promise.resolve()
  await renderGraph(true, true, shouldAnimate2DEntrance, version)
  if (version !== interactionVersion) return
  shouldAnimate2DEntrance = false
  if (selectedNodeId.value) await setSelectedState(selectedNodeId.value, true, version)
}
async function changeLayoutMode(mode) {
  if (layoutMode.value === mode) return
  const version = beginGraphInteraction()
  syncCurrentHistoryState()
  if (mode === 'knowledge') knowledgeLayoutSeed = Math.floor(Math.random() * 0xFFFFFFFF)
  layoutMode.value = mode
  layoutPositions = new Map()
  graph?.destroy()
  graph = null
  await renderGraph(true, true, false, version)
  if (version !== interactionVersion) return
  if (selectedNodeId.value) await setSelectedState(selectedNodeId.value, false, version)
  syncCurrentHistoryState()
}
async function changeZoom(delta) { if (viewDimension.value === '3d') { graph3dRef.value?.zoomBy(delta); return } if (!graph) return; await graph.zoomTo(Math.min(2.2, Math.max(.35, graph.getZoom() + delta)), { duration: 180 }); updateZoom() }
function updateZoom() {
  if (!graph) return
  try {
    const zoom = graph.getZoom()
    if (Number.isFinite(zoom)) zoomPercent.value = Math.round(zoom * 100)
  } catch {
    // Ignore the initial G6 transform event before viewport creation.
  }
}
function preferredGraphZoom() {
  return .85
}

async function fitGraph() {
  if (viewDimension.value === '3d') { graph3dRef.value?.fitView(); return }
  if (!graph) return
  await graph.fitView({ when: 'always' })
  const preferredZoom = preferredGraphZoom()
  await graph.zoomTo(preferredZoom, false, graph.getCanvasCenter())
  updateZoom()
}
async function refreshGraphLayout() {
  const version = beginGraphInteraction()
  if (viewDimension.value === '3d') { graph3dRef.value?.resetView(); return }
  if (layoutMode.value === 'knowledge') knowledgeLayoutSeed = Math.floor(Math.random() * 0xFFFFFFFF)
  await renderGraph(true, true, false, version)
}
async function resetGraph() {
  const version = beginGraphInteraction()
  searchText.value = ''
  searchDockOpen.value = true
  activeMode.value = 'explore'
  layoutMode.value = 'orbit'
  entityFilters.value = [...EXPLORE_ENTITY_TYPES]
  relationFilters.value = Object.keys(RELATION_TYPES)
  minConfidence.value = 75
  nodeLimit.value = 30
  noiseReduction.value = false
  selectedNodeId.value = ''
  selectedEdgeId.value = ''
  historyEntries.value = []
  historyIndex.value = -1
  expandedIds.clear()
  branchPositionIds.clear()
  contextReturnIndex.value = -1
  clearHighlightChain()
  layoutPositions = new Map()
  graph?.destroy()
  graph = null
  if (!await loadGraph(version) || version !== interactionVersion) return
  if (viewDimension.value === '3d') await nextTick(() => graph3dRef.value?.resetView())
  ElMessage.success('已恢复默认全景')
}
function scheduleLegendReveal() {
  window.clearTimeout(legendIdleTimer)
  legendIdleTimer = window.setTimeout(() => { legendVisible.value = true }, 1100)
}
function handleGraphPointerMove() {
  legendVisible.value = false
  scheduleLegendReveal()
}
async function toggleFullscreen() { try { if (!document.fullscreenElement) await workbenchRef.value?.requestFullscreen(); else await document.exitFullscreen() } catch { ElMessage.warning('当前浏览器未允许全屏显示') } }
function scheduleGraphResize(force = false, delay = 120) {
  window.clearTimeout(resizeTimer)
  resizeTimer = window.setTimeout(async () => {
    const { width, height } = graphViewportSize()
    const sizeKey = `${width}:${height}`
    if (!force && sizeKey === lastCanvasSize) return
    lastCanvasSize = sizeKey
    if (graph) graph.resize(width, height)
    if (graph && graphData.nodes.length) await renderGraph(true)
  }, delay)
}
function handleWindowResize() { scheduleGraphResize(false, 140) }
function handleFullscreenChange() { isFullscreen.value = document.fullscreenElement === workbenchRef.value; scheduleGraphResize(true, 100) }

onMounted(async () => {
  document.addEventListener('fullscreenchange', handleFullscreenChange)
  window.addEventListener('resize', handleWindowResize)
  resizeObserver = new ResizeObserver(() => scheduleGraphResize(false, 120))
  if (stageRef.value) resizeObserver.observe(stageRef.value)
  await reloadCloudGraph()
  scheduleLegendReveal()
  window.requestAnimationFrame(() => window.requestAnimationFrame(() => scheduleGraphResize(true, 0)))
})
onBeforeUnmount(() => { document.removeEventListener('fullscreenchange', handleFullscreenChange); window.removeEventListener('resize', handleWindowResize); beginGraphInteraction(); window.clearTimeout(resizeTimer); window.clearTimeout(legendIdleTimer); cancelDraggedCollision(); resizeObserver?.disconnect(); graph?.destroy(); graph = null })
</script>

<style scoped>
.panorama-workbench {
  --accent: #f56c2d;
  height: calc(100vh - 148px);
  min-height: 660px;
  width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  color: #1f2937;
  background: #fff;
  border: 1px solid #e3e8ef;
  border-radius: 6px;
}
.panorama-workbench:fullscreen { height: 100vh; border: 0; border-radius: 0; }
.mode-technology { --accent: #059669; }
.mode-level { --accent: #7c3aed; }
.mode-explore { --accent: #2563eb; }
.workbench-header {
  min-height: 74px;
  padding: 12px 16px 11px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  border-bottom: 1px solid #e5eaf0;
  flex-shrink: 0;
}
.title-block { min-width: 245px; }
.title-row { display: flex; align-items: center; gap: 10px; }
.title-row h1 { margin: 0; font-size: 18px; line-height: 1.2; letter-spacing: 0; color: #172033; }
.data-status { display: inline-flex; align-items: center; gap: 5px; font-size: 11px; color: #047857; }
.data-status i, .status-light { width: 7px; height: 7px; border-radius: 50%; background: #10b981; box-shadow: 0 0 0 3px #d1fae5; }
.dataset-meta { display: flex; flex-wrap: wrap; gap: 0; margin-top: 7px; color: #7b8798; font-size: 11px; }
.dataset-meta span + span::before { content: ''; border-left: 1px solid #dce2e9; margin: 0 8px; }
.header-actions { display: flex; align-items: center; justify-content: flex-end; gap: 14px; min-width: 0; }
.mode-switch { flex-shrink: 0; }
.graph-search { width: min(330px, 30vw); }
.search-option { width: 100%; display: grid; grid-template-columns: 10px minmax(0, 1fr) auto; gap: 9px; align-items: center; }
.search-dot { width: 8px; height: 8px; border-radius: 50%; }
.search-option div { display: flex; flex-direction: column; min-width: 0; }
.search-option strong { font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.search-option small, .search-heat { color: #98a2b3; font-size: 11px; }
.workbench-toolbar { min-height: 48px; display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 7px 12px; border-bottom: 1px solid #e5eaf0; background: #fbfcfe; flex-shrink: 0; }
.toolbar-section { min-width: 0; display: flex; align-items: center; gap: 7px; }
.toolbar-section-right { justify-content: flex-end; }
.toolbar-divider { width: 1px; height: 22px; background: #dde3ea; margin: 0 2px; }
.visible-count { color: #7b8798; font-size: 11px; white-space: nowrap; }
.node-limit { width: 126px; }
.noise-control { height: 28px; display: flex; align-items: center; gap: 6px; padding-left: 3px; color: #7b8798; font-size: 11px; white-space: nowrap; }
.noise-control :deep(.el-switch__core) { min-width: 48px; }
.filter-panel { padding: 2px 4px 0; }
.filter-panel-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; font-size: 13px; }
.filter-panel-head span { color: #667085; }
.filter-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px 12px; }
.relation-filter-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-bottom: 14px; }
.filter-swatch { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 6px; }
.filter-line { display: inline-block; width: 14px; height: 2px; margin: 0 6px 3px 0; }
.filter-apply { display: flex; justify-content: flex-end; padding-top: 12px; margin-top: 8px; border-top: 1px solid #eef1f5; }
.workbench-body { flex: 1; min-height: 0; min-width: 0; display: grid; grid-template-columns: 184px minmax(0, 1fr) 310px; }
.history-rail { min-width: 0; display: flex; flex-direction: column; overflow: hidden; border-right: 1px solid #e5eaf0; background: #fbfcfd; }
.history-rail.hidden { display: none; }
.history-rail.hidden + .graph-stage { grid-column: span 2; }
.rail-head, .inspector-head { min-height: 52px; padding: 0 12px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #e8edf2; }
.rail-head strong { font-size: 13px; }
.history-list { flex: 1; min-height: 0; overflow-y: auto; padding: 8px; }
.history-item { width: 100%; display: grid; grid-template-columns: 14px minmax(0, 1fr); gap: 7px; align-items: center; padding: 9px 7px; border: 0; border-radius: 4px; color: #475467; background: transparent; cursor: pointer; text-align: left; }
.history-item:hover { background: #f0f3f7; }
.history-item.active { background: #fff1ea; color: #9a3412; }
.history-dot { width: 9px; height: 9px; border: 2px solid; border-radius: 50%; }
.history-item span:last-child { display: flex; flex-direction: column; min-width: 0; }
.history-item strong { overflow: hidden; color: inherit; font-size: 12px; text-overflow: ellipsis; white-space: nowrap; }
.history-item small { margin-top: 2px; color: #98a2b3; font-size: 10px; }
.rail-foot { min-height: 42px; padding: 0 10px; display: flex; align-items: center; justify-content: space-between; border-top: 1px solid #e8edf2; color: #98a2b3; font-size: 10px; }
.graph-stage { position: relative; min-width: 0; min-height: 0; overflow: hidden; background: #f6faf9; }
.graph-canvas { position: absolute; inset: 0; z-index: 1; width: 100%; height: 100%; min-width: 0; min-height: 0; }
.history-open { position: absolute; top: 12px; left: 12px; z-index: 4; width: 30px; height: 30px; display: grid; place-items: center; border: 1px solid #d7dee8; border-radius: 4px; color: #64748b; background: #fff; cursor: pointer; }
.graph-breadcrumb { position: absolute; top: 12px; left: 50%; z-index: 4; max-width: 52%; transform: translateX(-50%); height: 30px; display: flex; align-items: center; gap: 3px; padding: 0 9px; border: 1px solid #e1e7ee; border-radius: 4px; background: rgba(255,255,255,.94); box-shadow: 0 3px 10px rgba(15,23,42,.06); overflow: hidden; }
.graph-breadcrumb button { max-width: 105px; padding: 0; overflow: hidden; border: 0; color: #526071; background: none; font-size: 11px; text-overflow: ellipsis; white-space: nowrap; cursor: pointer; }
.graph-breadcrumb .breadcrumb-back { max-width: none; display: inline-flex; align-items: center; gap: 3px; padding-right: 8px; border-right: 1px solid #e1e7ee; color: var(--accent); flex-shrink: 0; }
.graph-breadcrumb button:last-of-type { color: var(--accent); font-weight: 600; }
.graph-breadcrumb .el-icon { color: #a8b1be; font-size: 10px; flex-shrink: 0; }
.graph-status { position: absolute; top: 12px; right: 12px; z-index: 4; height: 30px; display: flex; align-items: center; gap: 8px; padding: 0 10px; border: 1px solid #e1e7ee; border-radius: 4px; color: #64748b; background: rgba(255,255,255,.94); font-size: 10px; }
.status-light { display: inline-block; box-shadow: none; }
.status-light.warning { background: #f59e0b; }
.graph-chapters { position: absolute; top: 54px; left: 12px; z-index: 4; width: 168px; overflow: hidden; border: 1px solid #dce3eb; border-radius: 6px; background: rgba(255,255,255,.96); box-shadow: 0 6px 18px rgba(15,23,42,.07); }
.chapter-head { height: 34px; display: flex; align-items: center; gap: 7px; padding: 0 10px; border-bottom: 1px solid #e9edf2; color: #475467; font-size: 11px; font-weight: 700; }
.chapter-head .el-icon { color: var(--accent); font-size: 14px; }
.graph-chapters button { width: 100%; min-height: 46px; display: grid; grid-template-columns: 28px minmax(0, 1fr); gap: 7px; align-items: center; padding: 7px 9px; border: 0; border-bottom: 1px solid #eef1f4; color: #344054; background: transparent; text-align: left; cursor: pointer; }
.graph-chapters button:last-child { border-bottom: 0; }
.graph-chapters button:hover { background: #f6f8fb; }
.chapter-index { width: 26px; height: 26px; display: grid; place-items: center; border-radius: 50%; color: #64748b; background: #eef2f6; font-size: 9px; font-weight: 700; }
.graph-chapters button > span:last-child { min-width: 0; display: flex; flex-direction: column; }
.graph-chapters strong { overflow: hidden; font-size: 11px; text-overflow: ellipsis; white-space: nowrap; }
.graph-chapters small { margin-top: 2px; color: #98a2b3; font-size: 9px; }
.layout-switcher { position: absolute; top: 54px; right: 12px; z-index: 4; width: 66px; overflow: hidden; border: 1px solid #dce3eb; border-radius: 6px; background: rgba(255,255,255,.96); box-shadow: 0 6px 18px rgba(15,23,42,.07); }
.layout-switcher button { width: 100%; height: 42px; display: flex; align-items: center; justify-content: center; gap: 5px; border: 0; border-bottom: 1px solid #edf1f4; color: #64748b; background: transparent; font-size: 10px; cursor: pointer; }
.layout-switcher button:last-child { border-bottom: 0; }
.layout-switcher button:hover { background: #f3f6f8; }
.layout-switcher button.active { color: #fff; background: var(--accent); }
.layout-switcher .el-icon { font-size: 13px; }
.layout-knowledge .orbit-guides { display: none; }
.graph-state-layer { position: absolute; inset: 0; z-index: 5; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; color: #64748b; background: rgba(252,253,254,.88); }
.graph-state-layer .el-icon { color: var(--accent); font-size: 26px; }
.graph-state-layer strong { color: #344054; font-size: 14px; }
.graph-state-layer span { max-width: 380px; text-align: center; font-size: 12px; }
.error-state .el-icon { color: #e5484d; }
.graph-legend { position: absolute; bottom: 13px; left: 12px; z-index: 4; max-width: calc(100% - 210px); display: flex; flex-wrap: wrap; align-items: center; gap: 5px 10px; padding: 7px 9px; border: 1px solid #e1e7ee; border-radius: 4px; background: rgba(255,255,255,.95); }
.graph-legend button { display: flex; align-items: center; gap: 5px; padding: 0; border: 0; color: #526071; background: none; font-size: 10px; cursor: pointer; }
.graph-legend button.muted { opacity: .35; }
.legend-shape { width: 9px; height: 9px; display: inline-block; }
.shape-circle, .shape-rect, .shape-pill, .shape-diamond, .shape-hexagon, .shape-triangle { border-radius: 50%; transform: none; clip-path: none; }
.canvas-tools { position: absolute; right: 12px; bottom: 13px; z-index: 4; height: 34px; display: flex; align-items: center; gap: 5px; padding: 0 5px; border: 1px solid #e1e7ee; border-radius: 4px; background: rgba(255,255,255,.96); box-shadow: 0 3px 10px rgba(15,23,42,.06); }
.canvas-tools > span:not(.tool-separator) { min-width: 36px; text-align: center; color: #667085; font-size: 10px; }
.tool-separator { width: 1px; height: 18px; background: #dde3ea; }
.inspector { min-width: 0; display: flex; flex-direction: column; overflow: hidden; border-left: 1px solid #e5eaf0; background: #fff; }
.inspector-head div { min-width: 0; display: flex; flex-direction: column; }
.inspector-head span { color: #98a2b3; font-size: 10px; }
.inspector-head strong { max-width: 250px; overflow: hidden; color: #253044; font-size: 13px; text-overflow: ellipsis; white-space: nowrap; }
.inspector-close { display: none; }
.inspector-content { flex: 1; min-height: 0; overflow-y: auto; padding: 16px; }
.entity-identity { display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: 11px; align-items: center; }
.entity-symbol { width: 46px; height: 46px; display: grid; place-items: center; font-size: 18px; font-weight: 700; }
.symbol-circle { border-radius: 50%; }
.symbol-rect { border-radius: 4px; }
.symbol-pill { border-radius: 999px; }
.symbol-diamond { width: 38px; height: 38px; margin: 4px; transform: rotate(45deg); }
.symbol-hexagon { clip-path: polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%); }
.symbol-triangle { clip-path: polygon(50% 0,100% 100%,0 100%); padding-top: 8px; }
.entity-identity h2 { margin: 5px 0 0; color: #182230; font-size: 17px; line-height: 1.3; letter-spacing: 0; word-break: break-word; }
.entity-definition { margin: 14px 0; color: #5d6878; font-size: 12px; line-height: 1.7; }
.metric-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); border: 1px solid #e6ebf1; border-radius: 5px; }
.metric-grid > div { min-width: 0; padding: 10px; }
.metric-grid > div:nth-child(odd) { border-right: 1px solid #e6ebf1; }
.metric-grid > div:nth-child(n+3) { border-top: 1px solid #e6ebf1; }
.metric-grid dt { color: #98a2b3; font-size: 10px; }
.metric-grid dd { margin: 4px 0 0; overflow-wrap: anywhere; color: #263244; font-size: 13px; font-weight: 700; }
.metric-grid dd.positive { color: #059669; }
.inspector-section { margin-top: 18px; }
.inspector-section h3 { display: flex; justify-content: space-between; margin: 0 0 8px; color: #344054; font-size: 12px; letter-spacing: 0; }
.inspector-section h3 span { color: #98a2b3; font-weight: 400; }
.attribute-list { margin: 0; }
.attribute-list div, .evidence-summary > div { display: grid; grid-template-columns: 72px minmax(0, 1fr); gap: 8px; padding: 6px 0; border-bottom: 1px solid #f0f2f5; font-size: 11px; }
.attribute-list dt, .evidence-summary span { color: #8b96a7; }
.attribute-list dd { margin: 0; color: #3e4a5c; text-align: right; overflow-wrap: anywhere; }
.relation-item { width: 100%; display: grid; grid-template-columns: 8px minmax(0, 1fr) auto; gap: 8px; align-items: center; padding: 8px 4px; border: 0; border-bottom: 1px solid #f0f2f5; background: none; text-align: left; cursor: pointer; }
.relation-item:hover { background: #f8fafc; }
.relation-item-dot { width: 7px; height: 7px; border-radius: 50%; }
.relation-item > span:nth-child(2) { display: flex; flex-direction: column; min-width: 0; }
.relation-item strong { overflow: hidden; color: #344054; font-size: 11px; text-overflow: ellipsis; white-space: nowrap; }
.relation-item small { color: #98a2b3; font-size: 10px; }
.relation-item em { color: #667085; font-size: 10px; font-style: normal; }
.evidence-summary strong { color: #465267; font-size: 11px; text-align: right; overflow-wrap: anywhere; }
.evidence-summary p { margin: 9px 0 0; color: #667085; font-size: 11px; line-height: 1.6; }
.role-actions { display: grid; grid-template-columns: 1fr; gap: 7px; margin-top: 18px; padding-top: 14px; border-top: 1px solid #e6ebf1; }
.role-actions .el-button { width: 100%; margin: 0; }
.role-actions-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2px; color: #344054; font-size: 11px; font-weight: 600; }
.relation-identity { display: flex; align-items: center; gap: 8px; }
.relation-identity > span { width: 24px; height: 3px; }
.relation-route { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 7px; align-items: center; margin: 18px 0; }
.relation-route button { min-height: 42px; padding: 6px; border: 1px solid #dde4ec; border-radius: 4px; color: #344054; background: #f8fafc; font-size: 11px; cursor: pointer; overflow-wrap: anywhere; }
.relation-metrics > div { text-align: center; }
.confidence-bar { height: 5px; margin-top: 12px; overflow: hidden; border-radius: 3px; background: #edf1f5; }
.confidence-bar span { display: block; height: 100%; }
.full-action { width: 100%; margin-top: 18px; }
.overview-inspector { text-align: center; }
.overview-mark { width: 46px; height: 46px; display: grid; place-items: center; margin: 2px auto 12px; border-radius: 50%; color: var(--accent); background: #f1f5f9; font-size: 22px; }
.overview-inspector h2 { margin: 0; font-size: 17px; letter-spacing: 0; }
.overview-inspector > p { color: #667085; font-size: 12px; line-height: 1.7; }
.overview-stats { display: grid; grid-template-columns: repeat(3, 1fr); margin: 16px 0; border-block: 1px solid #e6ebf1; }
.overview-stats div { padding: 10px 3px; }
.overview-stats div + div { border-left: 1px solid #e6ebf1; }
.overview-stats dt { color: #98a2b3; font-size: 9px; }
.overview-stats dd { margin: 4px 0 0; color: #253044; font-size: 14px; font-weight: 700; }
.overview-inspector .inspector-section { text-align: left; }
@media (max-width: 1460px) {
  .workbench-body { grid-template-columns: minmax(0, 1fr) 290px; }
  .history-rail { display: none; }
  .history-rail + .graph-stage, .history-rail.hidden + .graph-stage { grid-column: auto; }
  .history-open { display: grid; }
}
@media (min-width: 1461px) { .history-open { display: none; } }
@media (max-width: 1200px) {
  .workbench-header { align-items: flex-start; }
  .header-actions { align-items: flex-end; flex-direction: column-reverse; gap: 7px; }
  .graph-search { width: 370px; }
  .visible-count { display: none; }
}
@media (max-width: 980px) {
  .panorama-workbench { min-height: 620px; }
  .workbench-header { min-height: auto; flex-direction: column; }
  .title-block, .header-actions { width: 100%; }
  .header-actions { align-items: stretch; flex-direction: column-reverse; }
  .graph-search { width: 100%; }
  .mode-switch { display: grid; grid-template-columns: repeat(4, 1fr); }
  .mode-switch :deep(.el-radio-button__inner) { width: 100%; padding-inline: 8px; }
  .workbench-toolbar { align-items: flex-start; flex-wrap: wrap; }
  .toolbar-section { flex-wrap: wrap; }
  .workbench-body { display: block; position: relative; }
  .graph-stage { height: 100%; }
  .inspector { position: absolute; z-index: 8; top: 0; right: 0; bottom: 0; width: min(330px, 88%); transform: translateX(102%); box-shadow: -10px 0 24px rgba(15,23,42,.14); transition: transform .2s; }
  .inspector.open { transform: translateX(0); }
  .inspector-close { display: inline-flex; }
  .graph-chapters { width: 150px; }
}
@media (max-width: 640px) {
  .panorama-workbench { height: calc(100vh - 128px); min-height: 560px; border-radius: 0; }
  .dataset-meta span:last-child { display: none; }
  .mode-switch { grid-template-columns: repeat(2, 1fr); }
  .toolbar-section-right { margin-left: auto; }
  .node-limit { width: 116px; }
  .graph-status { display: none; }
  .graph-chapters { display: none; }
  .layout-switcher { top: 12px; }
  .graph-breadcrumb { left: 48px; max-width: calc(100% - 60px); transform: none; }
  .graph-legend { max-width: calc(100% - 24px); bottom: 56px; }
  .canvas-tools { left: 50%; right: auto; transform: translateX(-50%); }
}

/* Chaoxing-inspired exploration canvas: quiet chrome, full graph, concentric semantics. */
.panorama-workbench {
  height: 100%;
  min-height: 560px;
  border-color: #e5eaf1;
  background: #f7fafc;
}
.workbench-header {
  min-height: 64px;
  padding: 10px 16px;
  background: rgba(255, 255, 255, .98);
}
.title-block { min-width: 0; }
.title-row h1 { font-size: 17px; }
.dataset-meta { margin-top: 5px; }
.header-actions { flex-direction: row; align-items: center; gap: 14px; }
.visible-count { color: #8a95a5; font-size: 11px; }
.workbench-body { position: relative; display: block; flex: 1; min-height: 0; }
.graph-stage {
  width: 100%;
  height: 100%;
  min-height: 0;
  background-color: #f5f9fc;
  background-image:
    linear-gradient(rgba(148, 163, 184, .035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, .035) 1px, transparent 1px);
  background-size: 24px 24px;
}
.graph-canvas { z-index: 1; }
.orbit-guides { position: absolute; inset: 0; z-index: 0; pointer-events: none; }
.orbit-guides span {
  position: absolute;
  left: 52%;
  top: 53%;
  aspect-ratio: 1;
  transform: translate(-50%, -50%);
  border: 1px solid rgba(125, 160, 180, .13);
  border-radius: 50%;
  background: rgba(255, 255, 255, .05);
}
.orbit-guides span:nth-child(1) { height: 18%; }
.orbit-guides span:nth-child(2) { height: 38%; }
.orbit-guides span:nth-child(3) { height: 62%; }
.orbit-guides span:nth-child(4) { height: 88%; border-color: rgba(46, 181, 174, .18); }
.layout-chapter .orbit-guides { display: none; }
.discovery-panel {
  position: absolute;
  top: 16px;
  left: 16px;
  z-index: 4;
  width: 208px;
  padding: 12px;
  border: 1px solid #dfe6ee;
  border-radius: 6px;
  background: rgba(255, 255, 255, .96);
  box-shadow: 0 6px 18px rgba(31, 41, 55, .065);
  backdrop-filter: blur(8px);
}
.panel-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
.panel-heading > div { display: flex; min-width: 0; flex-direction: column; }
.panel-heading strong { color: #253044; font-size: 12px; }
.panel-heading span { margin-top: 2px; color: #98a2b3; font-size: 9px; }
.panel-heading em {
  min-width: 24px;
  height: 20px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  color: #0f766e;
  background: #e8f7f4;
  font-size: 10px;
  font-style: normal;
  font-weight: 700;
}
.graph-search { width: 100%; }
.graph-search :deep(.el-input__wrapper) { box-shadow: 0 0 0 1px #dfe5ec inset; }
.search-option { grid-template-columns: 10px minmax(0, 1fr); }
.entity-filter-list { display: grid; gap: 2px; margin-top: 10px; }
.entity-filter-list button {
  width: 100%;
  height: 30px;
  display: grid;
  grid-template-columns: 18px minmax(0, 1fr) auto;
  align-items: center;
  gap: 6px;
  padding: 0 6px;
  border: 0;
  border-radius: 4px;
  color: #526071;
  background: transparent;
  text-align: left;
  cursor: pointer;
}
.entity-filter-list button:hover { background: #f3f6f9; }
.entity-filter-list button.muted { opacity: .34; }
.entity-filter-list strong { font-size: 11px; font-weight: 500; }
.entity-filter-list em { color: #98a2b3; font-size: 10px; font-style: normal; }
.recent-path { margin-top: 10px; padding-top: 9px; border-top: 1px solid #edf0f4; }
.recent-path-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px; color: #7b8797; font-size: 9px; }
.recent-path-head button { padding: 0; border: 0; color: #98a2b3; background: none; font-size: 9px; cursor: pointer; }
.recent-path > button:not(.recent-path-head) {
  width: 100%;
  height: 25px;
  display: grid;
  grid-template-columns: 7px minmax(0, 1fr);
  align-items: center;
  gap: 6px;
  padding: 0 5px;
  overflow: hidden;
  border: 0;
  border-radius: 3px;
  color: #667085;
  background: none;
  font-size: 10px;
  text-align: left;
  cursor: pointer;
}
.recent-path > button.active { color: #c2410c; background: #fff3eb; }
.recent-path i { width: 6px; height: 6px; border-radius: 50%; }
.recent-path span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.stage-actions {
  position: absolute;
  top: 16px;
  left: 16px;
  z-index: 4;
  height: 34px;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 0 5px;
  transform: none;
  border: 1px solid #dfe6ee;
  border-radius: 5px;
  background: rgba(255, 255, 255, .95);
  box-shadow: 0 4px 12px rgba(31, 41, 55, .055);
}
.stage-actions > span { width: 1px; height: 18px; margin: 0 2px; background: #e2e7ed; }
.dimension-switcher {
  position: absolute;
  top: 16px;
  right: 16px;
  z-index: 4;
  width: 92px;
  height: 32px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  padding: 3px;
  border: 1px solid #dfe6ee;
  border-radius: 5px;
  background: rgba(255, 255, 255, .96);
  box-shadow: 0 5px 15px rgba(31, 41, 55, .06);
}
.dimension-switcher button {
  border: 0;
  border-radius: 3px;
  color: #7b8797;
  background: transparent;
  font-size: 10px;
  font-weight: 700;
  cursor: pointer;
}
.dimension-switcher button:hover { color: #2563eb; background: #f3f6f9; }
.dimension-switcher button.active { color: #fff; background: #2563eb; }
.layout-switcher { top: 58px; right: 16px; width: 60px; border-color: #dfe6ee; box-shadow: 0 6px 18px rgba(31, 41, 55, .065); }
.layout-title { height: 27px; display: grid; place-items: center; border-bottom: 1px solid #edf0f3; color: #98a2b3; font-size: 9px; }
.layout-switcher button { height: 40px; flex-direction: column; gap: 2px; font-size: 9px; }
.layout-switcher button.active { background: #3b82f6; }
.layout-switcher .el-icon { font-size: 14px; }
.graph-breadcrumb {
  top: auto;
  bottom: 58px;
  left: 50%;
  max-width: min(48%, 540px);
  transform: translateX(-50%);
  box-shadow: none;
}
.graph-breadcrumb > span { color: #98a2b3; font-size: 9px; white-space: nowrap; }
.graph-legend { max-width: calc(100% - 238px); bottom: 14px; left: 16px; gap: 6px 11px; }
.graph-legend button { font-size: 9px; }
.legend-divider { width: 1px; height: 14px; background: #e0e5eb; }
.legend-hint { color: #98a2b3; font-size: 9px; white-space: nowrap; }
.canvas-tools { right: 16px; bottom: 14px; box-shadow: none; }
.graph-state-layer { background: rgba(247, 250, 252, .9); }
@media (max-width: 1100px) {
  .panorama-workbench { min-height: 610px; }
  .visible-count { display: none; }
  .orbit-guides span:nth-child(4) { height: 82%; }
}
@media (max-width: 760px) {
  .panorama-workbench { height: calc(100vh - 112px); min-height: 560px; }
  .workbench-header { align-items: center; flex-direction: row; }
  .dataset-meta { display: none; }
  .header-actions { width: auto; }
  .discovery-panel { width: 186px; padding: 10px; }
  .entity-filter-list { display: none; }
  .recent-path { display: none; }
  .stage-actions { top: 52px; left: 12px; right: auto; transform: none; }
  .graph-breadcrumb { left: 12px; right: 12px; max-width: none; transform: none; }
  .graph-legend { bottom: 54px; max-width: calc(100% - 24px); }
  .legend-hint, .legend-divider { display: none; }
  .canvas-tools { left: 50%; right: auto; transform: translateX(-50%); }
}

.workbench-body { display: flex; flex-direction: column; }
.explore-topbar { min-height: 54px; padding: 8px 16px; display: flex; align-items: center; border-bottom: 1px solid #e5eaf1; background: rgba(255,255,255,.98); }
.explore-topbar.collapsed { min-height: 0; padding-block: 5px; }
.explore-search-row { width: 100%; min-width: 0; display: flex; align-items: center; gap: 9px; }
.explore-top-search { width: min(520px, 46vw); }
.explore-top-search :deep(.el-input__wrapper) { box-shadow: 0 0 0 1px #dfe5ec inset; }
.topbar-divider { width: 1px; height: 22px; margin: 0 2px; background: #e0e5eb; }
.display-label { color: #7b8798; font-size: 11px; white-space: nowrap; }
.node-limit-control { width: 128px; }
.node-limit-control :deep(.el-input__wrapper) { box-shadow: 0 0 0 1px #dfe5ec inset; }
.search-fab { width: 32px; height: 32px; display: grid; place-items: center; border: 1px solid #dfe5ec; border-radius: 50%; color: #2563eb; background: #fff; box-shadow: 0 3px 10px rgba(15,23,42,.06); cursor: pointer; }
.search-fab:hover { border-color: #93c5fd; background: #eff6ff; }
.graph-stage { flex: 1; height: auto; }
.graph-legend { top: 12px; bottom: auto; left: 50%; max-width: min(620px, calc(100% - 460px)); transform: translateX(-50%); }
.legend-slide-enter-active, .legend-slide-leave-active { transition: opacity .18s ease, transform .18s ease; }
.legend-slide-enter-from, .legend-slide-leave-to { opacity: 0; transform: translate(-50%, -8px); }
@media (max-width: 760px) {
  .explore-search-row { flex-wrap: wrap; }
  .explore-top-search { width: min(100%, 420px); flex: 1 1 240px; }
  .topbar-divider { display: none; }
  .visible-count { display: none; }
  .graph-legend { top: 10px; bottom: auto; left: 12px; max-width: calc(100% - 24px); transform: none; }
  .legend-slide-enter-from, .legend-slide-leave-to { transform: translateY(-8px); }
}
</style>
