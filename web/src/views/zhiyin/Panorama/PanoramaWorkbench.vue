<template>
  <section ref="workbenchRef" class="panorama-workbench" :class="`page-${pageMode}`">
    <header class="workbench-header">
      <div class="title-block">
        <div class="title-row">
          <h1>岗位全景图谱</h1>
          <span class="title-divider"></span>
          <strong>{{ pageTitle }}</strong>
        </div>
        <div class="scope-meta">
          <span>岗位</span><span>岗位等级</span><span>技能</span><span>技术栈</span><span>行业</span>
        </div>
      </div>

      <div class="header-controls">
        <el-radio-group
          v-if="!isExplore"
          v-model="activeView"
          size="small"
          class="view-switch"
          @change="handleViewChange"
        >
          <el-radio-button v-for="item in VIEW_OPTIONS" :key="item.id" :value="item.id">{{ item.label }}</el-radio-button>
        </el-radio-group>
        <el-autocomplete
          v-model="searchText"
          :fetch-suggestions="querySearch"
          :trigger-on-focus="true"
          value-key="name"
          clearable
          fit-input-width
          class="graph-search"
          placeholder="搜索岗位、岗位等级、技能、技术栈或行业"
          @select="handleSearchSelect"
          @keyup.enter="handleSearchEnter"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
          <template #default="{ item }">
            <div class="search-option">
              <span class="search-dot" :style="{ background: entityConfig(item.type).color }"></span>
              <strong>{{ item.name }}</strong>
              <small>{{ entityConfig(item.type).label }}</small>
            </div>
          </template>
        </el-autocomplete>
      </div>
    </header>

    <div class="workbench-toolbar">
      <div class="toolbar-left">
        <template v-if="isExplore">
          <el-button v-if="exploreHistory.length" :icon="Back" size="small" @click="returnToPrevious">返回上一级</el-button>
          <nav class="explore-path" aria-label="探索路径">
            <template v-for="(item, index) in explorePath" :key="`${item.id}-${index}`">
              <span :class="{ current: index === explorePath.length - 1 }">{{ item.name }}</span>
              <el-icon v-if="index < explorePath.length - 1"><ArrowRight /></el-icon>
            </template>
          </nav>
        </template>
        <template v-else>
          <el-popover placement="bottom-start" :width="430" trigger="click">
            <template #reference>
              <el-button :icon="Filter" size="small">关系 {{ visibleRelationCount }}/{{ availableRelationEntries.length }}</el-button>
            </template>
            <div class="relation-filter-panel">
              <div class="filter-head"><strong>显示关系</strong><span>{{ currentViewLabel }}</span></div>
              <el-checkbox-group v-model="relationFilters" class="relation-filter-grid" @change="applyViewRelationFilter">
                <el-checkbox v-for="[key, config] in availableRelationEntries" :key="key" :value="key">
                  <span class="filter-line" :style="{ background: config.color }"></span>{{ relationLegendLabel(key) }}
                </el-checkbox>
              </el-checkbox-group>
            </div>
          </el-popover>
          <span class="view-structure">{{ viewStructureText }}</span>
        </template>
      </div>

      <div class="toolbar-right">
        <span class="visible-count">{{ graphData.nodes.length }} 个实体 · {{ graphData.edges.length }} 条关系</span>
        <span class="toolbar-divider"></span>
        <el-tooltip content="适应画布" placement="bottom"><el-button :icon="Aim" circle size="small" @click="fitGraph" /></el-tooltip>
        <el-tooltip content="重置布局" placement="bottom"><el-button :icon="RefreshLeft" circle size="small" @click="resetCurrentLayout" /></el-tooltip>
        <el-tooltip :content="isFullscreen ? '退出全屏' : '全屏查看'" placement="bottom"><el-button :icon="isFullscreen ? CloseBold : FullScreen" circle size="small" @click="toggleFullscreen" /></el-tooltip>
      </div>
    </div>

    <main ref="stageRef" class="graph-stage" :class="{ 'has-detail': detailPanelOpen && Boolean(selectedNode), 'has-skill-detail': detailPanelOpen && selectedNode?.type === 'skill', 'has-position-detail': detailPanelOpen && selectedNode?.type === 'position' }" @mousemove="handleStagePointerMove" @mouseleave="scheduleLegendReveal">
      <div ref="canvasRef" class="graph-canvas"></div>

      <SkillDetailPanel
        v-if="!isExplore && detailPanelOpen && selectedNode?.type === 'skill'"
        :key="selectedNode.id"
        :skill="selectedNode"
        :neighbors="selectedNodeNeighbors"
        :relations="selectedNodeRelations"
        :entity-config="entityConfig"
        @close="clearSelection"
        @select-entity="(id) => selectNode(id, true)"
      />

      <PositionDetailPanel
        v-else-if="!isExplore && detailPanelOpen && selectedNode?.type === 'position'"
        :key="selectedNode.id"
        :position="selectedNode"
        :neighbors="selectedNodeNeighbors"
        :entity-config="entityConfig"
        @close="clearSelection"
        @select-entity="(id) => selectNode(id, true)"
      />

      <aside v-else-if="!isExplore && detailPanelOpen && selectedNode" class="detail-panel" aria-label="实体详情">
        <div class="detail-panel-head">
          <div>
            <span class="detail-kicker">{{ entityConfig(selectedNode.type).label }}详情</span>
            <h2>{{ selectedNode.name }}</h2>
          </div>
          <el-tooltip content="关闭详情" placement="left">
            <el-button :icon="Close" circle size="small" aria-label="关闭详情" @click="clearSelection" />
          </el-tooltip>
        </div>

        <div class="detail-summary">
          <span class="detail-avatar" :style="{ background: entityConfig(selectedNode.type).color }" aria-hidden="true"></span>
          <div>
            <strong>{{ entityConfig(selectedNode.type).label }}</strong>
            <span v-if="selectedNode.stageLabel">{{ selectedNode.stageLabel }} · 岗位等级</span>
            <span v-else-if="selectedNode.shortName">{{ selectedNode.shortName }}</span>
            <span v-else>知识图谱实体</span>
          </div>
        </div>

        <dl class="detail-metrics">
          <div><dt>关联实体</dt><dd>{{ selectedNodeNeighbors.length }}</dd></div>
          <div><dt>关系数量</dt><dd>{{ selectedNodeRelations.length }}</dd></div>
          <div><dt>重要度</dt><dd>{{ selectedNode.importance || '--' }}</dd></div>
        </dl>

        <section class="detail-section">
          <div class="detail-section-title"><strong>关系概览</strong><span>{{ selectedNodeRelations.length }} 条</span></div>
          <div v-if="selectedNodeRelationGroups.length" class="detail-relation-list">
            <div v-for="group in selectedNodeRelationGroups" :key="group.type" class="detail-relation-row">
              <span class="relation-mark" :style="{ background: relationConfig(group.type).color }"></span>
              <span>{{ relationLegendLabel(group.type) }}</span>
              <em>{{ group.count }}</em>
            </div>
          </div>
          <span v-else class="detail-empty">暂无直接关系</span>
        </section>

        <section class="detail-section detail-neighbor-section">
          <div class="detail-section-title"><strong>关联实体</strong><span>{{ selectedNodeNeighbors.length }}</span></div>
          <div v-if="selectedNodeNeighbors.length" class="detail-neighbor-list">
            <button v-for="neighbor in selectedNodeNeighbors" :key="neighbor.id" type="button" @click="selectNode(neighbor.id, true)">
              <span class="neighbor-dot" :style="{ background: entityConfig(neighbor.type).color }"></span>
              <span class="neighbor-name">{{ neighbor.name }}</span>
              <small>{{ entityConfig(neighbor.type).label }}</small>
            </button>
          </div>
          <span v-else class="detail-empty">暂无关联实体</span>
        </section>

        <template v-if="selectedNode.type === 'level'">
          <section class="detail-section">
            <div class="detail-section-title"><strong>等级定位</strong><span>{{ selectedNode.stageLabel || '岗位等级' }}</span></div>
            <p class="detail-copy">{{ levelPositioning }}</p>
            <div class="detail-tags">
              <span v-for="item in levelResponsibilityTags" :key="item">{{ item }}</span>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>核心技能组成</strong><span>{{ selectedNodeSkillNames.length }} 项</span></div>
            <div class="detail-tags detail-tags-skill">
              <span v-for="item in selectedNodeSkillNames" :key="item">{{ item }}</span>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>职业成长路径</strong><span>能力进阶</span></div>
            <div class="career-path">
              <span v-for="(item, index) in levelCareerPath" :key="item">
                {{ item }}<el-icon v-if="index < levelCareerPath.length - 1"><ArrowRight /></el-icon>
              </span>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>行业应用场景</strong><span>典型方向</span></div>
            <div class="detail-tags">
              <span v-for="item in levelIndustryScenes" :key="item">{{ item }}</span>
            </div>
          </section>
        </template>

        <template v-else-if="selectedNode.type === 'tech_stack'">
          <section class="detail-section">
            <div class="detail-section-title"><strong>技术栈简介</strong><span>能力组合</span></div>
            <p class="detail-copy">{{ techStackIntroduction }}</p>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>包含技能</strong><span>{{ selectedNodeSkillNames.length }} 项</span></div>
            <div class="detail-tags detail-tags-skill">
              <span v-for="item in selectedNodeSkillNames" :key="item">{{ item }}</span>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>技能能力拆解</strong><span>从基础到应用</span></div>
            <div class="ability-grid">
              <div><strong>基础能力</strong><span>{{ stackAbilityGroups.foundation }}</span></div>
              <div><strong>工程能力</strong><span>{{ stackAbilityGroups.engineering }}</span></div>
              <div><strong>应用能力</strong><span>{{ stackAbilityGroups.application }}</span></div>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>应用领域</strong><span>典型场景</span></div>
            <div class="detail-tags">
              <span v-for="item in techStackApplications" :key="item">{{ item }}</span>
            </div>
          </section>

          <section class="detail-section">
            <div class="detail-section-title"><strong>学习路径</strong><span>建议顺序</span></div>
            <div class="career-path stack-path">
              <span v-for="(item, index) in techStackLearningPath" :key="item">
                {{ item }}<el-icon v-if="index < techStackLearningPath.length - 1"><ArrowRight /></el-icon>
              </span>
            </div>
          </section>
        </template>

        <p class="detail-definition">{{ selectedNode.definition || `${entityConfig(selectedNode.type).label}“${selectedNode.name}”的图谱信息。` }}</p>
      </aside>

      <div v-if="loading" class="graph-state-layer">
        <el-icon class="is-loading"><Loading /></el-icon>
      </div>
      <div v-else-if="errorMessage" class="graph-state-layer error-state">
        <strong>云端图谱加载失败</strong>
        <span>{{ errorMessage }}</span>
        <el-button size="small" type="primary" @click="reloadCloudDataset">重新加载</el-button>
      </div>

      <transition name="legend-slide">
        <aside v-show="legendVisible" class="graph-legend" aria-label="图谱图例">
          <div class="legend-row entity-legend">
            <strong>实体</strong>
            <span v-for="[key, config] in entityTypeEntries" :key="key">
              <i :class="`legend-shape shape-${config.shape}`" :style="{ background: config.color }"></i>{{ config.label }}
            </span>
          </div>
          <div class="legend-row relation-legend">
            <strong>关系</strong>
            <span v-for="[key, config] in legendRelationEntries" :key="key">
              <i class="legend-line" :class="{ dashed: config.lineDash }" :style="{ borderColor: config.color }"></i>{{ relationLegendLabel(key) }}
            </span>
          </div>
        </aside>
      </transition>

      <div class="canvas-tools">
        <el-tooltip content="缩小" placement="top"><el-button :icon="Minus" circle size="small" @click="changeZoom(-0.12)" /></el-tooltip>
        <span>{{ zoomPercent }}%</span>
        <el-tooltip content="放大" placement="top"><el-button :icon="Plus" circle size="small" @click="changeZoom(0.12)" /></el-tooltip>
      </div>
    </main>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { Graph, NodeEvent, CanvasEvent } from '@antv/g6'
import { forceCenter, forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY } from 'd3'
import {
  Aim,
  ArrowRight,
  Back,
  Close,
  CloseBold,
  Filter,
  FullScreen,
  Loading,
  Minus,
  Plus,
  RefreshLeft,
  Search
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { ENTITY_TYPES, RELATION_TYPES, VIEW_OPTIONS } from './panoramaData'
import SkillDetailPanel from './SkillDetailPanel.vue'
import PositionDetailPanel from './PositionDetailPanel.vue'
import {
  getDefaultExploreGraph,
  getDirectExpansion,
  getDirectRelations,
  getNodeById,
  getPositionCenterGraph,
  getViewGraph,
  loadPanoramaDataset,
  searchGraphNodes
} from './panoramaService'

const props = defineProps({ pageMode: { type: String, default: 'explore' } })

const NODE_VISUALS = {
  position: { shape: 'circle', size: [112, 112], radius: 56 },
  level: { shape: 'circle', size: [96, 96], radius: 48 },
  skill: { shape: 'circle', size: [92, 92], radius: 46 },
  tech_stack: { shape: 'circle', size: [128, 128], radius: 64 },
  industry: { shape: 'circle', size: [82, 82], radius: 41 }
}
const DEFAULT_2D_ZOOM = .85

const RELATION_LEGEND_LABELS = {
  contains_level: '岗位→等级 包含',
  understand: '等级→技能 了解',
  master: '等级→技能 掌握',
  proficient: '等级→技能 精通',
  stack_contains: '技术栈→技能 包含',
  skill_prerequisite: '技能→技能 进阶依赖',
  related_position: '岗位→岗位 同源关联',
  industry_position: '行业→岗位 行业适配'
}

const VIEW_STRUCTURE = {
  integrated: '岗位 → 岗位等级 → 技能 ← 技术栈',
  level: '岗位 → 初级 / 中级 / 高级岗位等级',
  stack: '技术栈 → 技能 · 技能进阶依赖',
  industry: '行业 → 岗位 · 同源关联岗位'
}

const workbenchRef = ref(null)
const stageRef = ref(null)
const canvasRef = ref(null)
const loading = ref(false)
const errorMessage = ref('')
const legendVisible = ref(false)
const searchText = ref('')
const activeView = ref('integrated')
const currentRenderedView = ref('integrated')
const relationFilters = ref(Object.keys(RELATION_TYPES))
const zoomPercent = ref(DEFAULT_2D_ZOOM * 100)
const isFullscreen = ref(false)
const selectedNodeId = ref('')
const detailPanelOpen = ref(false)
const exploreHistory = ref([])
const explorePath = ref([{ id: 'root', name: '默认探索' }])
const expandedIds = reactive(new Set())
const branchPositionIds = reactive(new Set())
const branchOrigins = reactive(new Map())
const graphData = reactive({ nodes: [], edges: [], combos: [] })
const allViewEdges = ref([])

const isExplore = computed(() => props.pageMode === 'explore')
const isIntegratedView = computed(() => !isExplore.value && activeView.value === 'integrated')
const pageTitle = computed(() => isExplore.value ? '探查分析' : '视图切换')
const entityTypeEntries = computed(() => {
  const visibleTypes = isExplore.value ? null : new Set(graphData.nodes.map((node) => node.type))
  return Object.entries(ENTITY_TYPES).filter(([key]) => !visibleTypes || visibleTypes.has(key))
})
const availableRelationEntries = computed(() => {
  const available = new Set(allViewEdges.value.map((edge) => edge.type))
  return Object.entries(RELATION_TYPES).filter(([key]) => available.has(key))
})
const visibleRelationCount = computed(() => availableRelationEntries.value.filter(([key]) => relationFilters.value.includes(key)).length)
const legendRelationEntries = computed(() => isExplore.value ? Object.entries(RELATION_TYPES) : availableRelationEntries.value)
const currentViewLabel = computed(() => VIEW_OPTIONS.find((item) => item.id === activeView.value)?.label || '综合视图')
const viewStructureText = computed(() => VIEW_STRUCTURE[activeView.value])
const selectedNodeInGraph = computed(() => selectedNodeId.value
  ? graphData.nodes.find((node) => node.id === selectedNodeId.value) || null
  : null)
const selectedNode = computed(() => selectedNodeId.value
  ? selectedNodeInGraph.value || getNodeById(selectedNodeId.value)
  : null)
const selectedNodeContext = computed(() => {
  if (!selectedNode.value) return { nodes: [], edges: [] }
  if (['position', 'level', 'tech_stack'].includes(selectedNode.value.type)) return getDirectRelations(selectedNode.value.id)
  if (selectedNodeInGraph.value) return graphData
  return getDirectRelations(selectedNode.value.id)
})
const selectedNodeRelations = computed(() => selectedNode.value
  ? selectedNodeContext.value.edges.filter((edge) => edge.source === selectedNode.value.id || edge.target === selectedNode.value.id)
  : [])
const selectedNodeNeighbors = computed(() => {
  if (!selectedNode.value) return []
  const neighborIds = new Set(selectedNodeRelations.value.map((edge) => edge.source === selectedNode.value.id ? edge.target : edge.source))
  return selectedNodeContext.value.nodes
    .filter((node) => neighborIds.has(node.id))
    .sort((a, b) => b.importance - a.importance || a.name.localeCompare(b.name, 'zh-CN'))
    .slice(0, 12)
})
const selectedNodeRelationGroups = computed(() => {
  const counts = new Map()
  selectedNodeRelations.value.forEach((edge) => counts.set(edge.type, (counts.get(edge.type) || 0) + 1))
  return [...counts.entries()].map(([type, count]) => ({ type, count }))
})
const selectedNodeSkillNames = computed(() => selectedNodeNeighbors.value
  .filter((node) => node.type === 'skill')
  .map((node) => node.name)
  .slice(0, 12))
const selectedPositionName = computed(() => {
  if (!selectedNode.value) return '目标岗位'
  const positionId = selectedNode.value.positionId
  return graphData.nodes.find((node) => node.id === positionId)?.name
    || getNodeById(positionId)?.name
    || selectedNode.value.name.replace(/·(初级|中级|高级)$/, '')
})
const levelPositioning = computed(() => {
  const stage = selectedNode.value?.stage || 'middle'
  const descriptions = {
    junior: `面向 ${selectedPositionName.value} 的基础执行阶段，重点是理解规范、完成清晰任务并建立工程习惯。`,
    middle: `面向 ${selectedPositionName.value} 的独立交付阶段，能够拆解需求、处理复杂问题并对交付质量负责。`,
    senior: `面向 ${selectedPositionName.value} 的技术引领阶段，负责架构决策、复杂问题攻坚和团队能力建设。`
  }
  return descriptions[stage] || descriptions.middle
})
const levelResponsibilityTags = computed(() => ({
  junior: ['基础开发', '代码维护', '接口联调', '问题修复'],
  middle: ['独立交付', '方案设计', '性能优化', '协作推进'],
  senior: ['架构设计', '技术攻坚', '质量治理', '团队指导']
}[selectedNode.value?.stage] || ['岗位实践', '能力建设', '质量保障']))
const levelCareerPath = computed(() => {
  const name = selectedPositionName.value.replace(/工程师|经理|架构师/g, '')
  return [`初级${name}`, `中级${name}`, `高级${name}`, `${name}专家`]
})
const levelIndustryScenes = computed(() => ['互联网平台', '企业数字化', '智能制造', '金融科技', '行业解决方案'])
const techStackIntroduction = computed(() => `${selectedNode.value?.name || '该技术栈'}围绕相关技能形成从基础开发、工程交付到业务应用的完整能力组合，适用于团队技术选型和个人学习规划。`)
const stackAbilityGroups = computed(() => {
  const names = selectedNodeSkillNames.value
  return {
    foundation: names.slice(0, 3).join('、') || '基础语言与工具',
    engineering: names.slice(3, 7).join('、') || '工程实践与质量保障',
    application: names.slice(7, 11).join('、') || '业务场景与综合应用'
  }
})
const techStackApplications = computed(() => ['业务系统开发', '数据平台建设', '智能应用交付', '工程效能提升', '企业数字化'])
const techStackLearningPath = computed(() => ['基础知识', '核心技能', '工程实践', '场景项目', '架构进阶'])

let graph = null
let resizeObserver = null
let resizeTimer = null
let transformFrame = null
let nodeClickTimer = null
let legendIdleTimer = null
let positions = new Map()
let edgeLabelsVisible = true
const viewStateCache = new Map()

function cancelPendingNodeClick() {
  window.clearTimeout(nodeClickTimer)
  nodeClickTimer = null
}

function entityConfig(type) { return ENTITY_TYPES[type] || ENTITY_TYPES.position }
function relationConfig(type) { return RELATION_TYPES[type] || RELATION_TYPES.contains_level }
function relationLegendLabel(type) { return RELATION_LEGEND_LABELS[type] || relationConfig(type).label }
function nodeVisual(type) { return NODE_VISUALS[type] || NODE_VISUALS.position }
function cloneNodes(nodes) { return nodes.map((node) => ({ ...node })) }
function cloneEdges(edges) { return edges.map((edge) => ({ ...edge })) }
function stageSize() {
  const element = stageRef.value || canvasRef.value
  return {
    width: Math.max(520, Math.round(element?.clientWidth || 1120)),
    height: Math.max(500, Math.round(element?.clientHeight || 650))
  }
}

function roundRobinNodes(nodes) {
  const typeOrder = ['position', 'skill', 'level', 'tech_stack', 'industry']
  const groups = new Map(typeOrder.map((type) => [type, nodes.filter((node) => node.type === type)]))
  const result = []
  let index = 0
  while (result.length < nodes.length) {
    typeOrder.forEach((type) => {
      const node = groups.get(type)[index]
      if (node) result.push(node)
    })
    index += 1
  }
  return result
}

function buildExploreDefaultLayout(nodes) {
  const { width, height } = stageSize()
  const ordered = roundRobinNodes(nodes)
  const columns = 5
  const rows = Math.ceil(ordered.length / columns)
  const startX = 130
  const endX = Math.max(startX + 760, width - 130)
  const startY = 78
  const endY = Math.max(startY + 360, height - 150)
  const gapX = (endX - startX) / Math.max(1, columns - 1)
  const gapY = (endY - startY) / Math.max(1, rows - 1)
  const map = new Map()
  ordered.forEach((node, index) => {
    const row = Math.floor(index / columns)
    const column = index % columns
    map.set(node.id, { x: startX + column * gapX, y: startY + row * gapY })
  })
  return map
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

function buildIntegratedLayout(nodes, edges) {
  const { width, height } = stageSize()
  const random = seededRandom(0x5A17C9E3)
  const centerX = width / 2
  const centerY = height / 2
  const spreadX = Math.max(width * 1.05, Math.sqrt(nodes.length) * 292)
  const spreadY = Math.max(height, Math.sqrt(nodes.length) * 226)
  const simulationNodes = nodes.map((node) => ({
    id: node.id,
    node,
    x: centerX + (random() - .5) * spreadX,
    y: centerY + (random() - .5) * spreadY
  }))
  const nodeIds = new Set(simulationNodes.map((node) => node.id))
  const simulationLinks = edges
    .filter((edge) => nodeIds.has(edge.source) && nodeIds.has(edge.target))
    .map((edge) => ({ source: edge.source, target: edge.target, type: edge.type }))
  const simulation = forceSimulation(simulationNodes)
    .randomSource(random)
    .force('link', forceLink(simulationLinks)
      .id((node) => node.id)
      .distance((link) => link.type === 'related_position' ? 340 : 252)
      .strength((link) => link.type === 'related_position' ? .055 : .11))
    .force('charge', forceManyBody().strength(-980).distanceMin(116).distanceMax(1240))
    .force('collision', forceCollide((node) => nodeVisual(node.node.type).radius + 44).strength(1).iterations(5))
    .force('center', forceCenter(centerX, centerY))
    .force('x', forceX(centerX).strength(.012))
    .force('y', forceY(centerY).strength(.016))
    .stop()

  for (let tick = 0; tick < 320; tick += 1) simulation.tick()

  return {
    positions: new Map(simulationNodes.map((node) => [node.id, { x: node.x, y: node.y }])),
    combos: []
  }
}

function buildLevelLayout(nodes) {
  const map = new Map()
  const combos = []
  const positionNodes = nodes.filter((node) => node.type === 'position')
  const laneColumns = Math.min(4, Math.max(1, Math.ceil(Math.sqrt(positionNodes.length / 1.3))))
  const laneWidth = 1060
  const laneHeight = 238
  const laneBoxWidth = 980
  const laneBoxHeight = 204
  const nodeOffsets = { junior: 280, middle: 540, senior: 800 }
  positionNodes.forEach((node, index) => {
    const column = index % laneColumns
    const row = Math.floor(index / laneColumns)
    const startX = 110 + column * laneWidth
    const y = 125 + row * laneHeight
    map.set(node.id, { x: startX, y })
    const levels = nodes.filter((item) => item.type === 'level' && item.positionId === node.id)
    levels.forEach((level) => {
      const x = startX + (nodeOffsets[level.stage] || nodeOffsets.middle)
      map.set(level.id, { x, y })
    })
    combos.push({
      id: `lane-${node.id}`,
      data: { kind: 'lane', title: node.name },
      style: { x: startX + 400, y, collapsedSize: [laneBoxWidth, laneBoxHeight] }
    })
  })
  return { positions: map, combos }
}

function buildStackLayout(nodes, edges) {
  const map = new Map()
  const combos = []
  const stacks = nodes.filter((node) => node.type === 'tech_stack')
  const skillIdsByStack = new Map(stacks.map((stack) => [
    stack.id,
    edges.filter((edge) => edge.source === stack.id && edge.type === 'stack_contains').map((edge) => edge.target)
  ]))
  const skillGapX = 138
  const skillGapY = 126
  const panelGapX = 100
  const panelGapY = 104
  const outerPadding = 80
  const panelMetrics = stacks.map((stack, order) => {
    const skillIds = skillIdsByStack.get(stack.id) || []
    const skillCount = Math.max(1, skillIds.length)
    const skillsPerRow = Math.min(12, Math.max(1, Math.ceil(Math.sqrt(skillCount * 1.15))))
    const occupiedColumns = Math.min(skillsPerRow, skillCount)
    const skillRows = Math.ceil(skillCount / skillsPerRow)
    return {
      stack,
      order,
      skillIds,
      skillsPerRow,
      width: Math.max(520, 236 + Math.max(0, occupiedColumns - 1) * skillGapX),
      height: Math.max(400, 358 + Math.max(0, skillRows - 1) * skillGapY)
    }
  }).sort((left, right) => right.skillIds.length - left.skillIds.length || left.order - right.order)

  const { width: viewportWidth, height: viewportHeight } = stageSize()
  const viewportRatio = Math.min(1.8, Math.max(1.2, viewportWidth / viewportHeight))
  const totalArea = panelMetrics.reduce((sum, panel) => (
    sum + (panel.width + panelGapX) * (panel.height + panelGapY)
  ), 0)
  const widestPanel = Math.max(520, ...panelMetrics.map((panel) => panel.width))
  const targetRowWidth = Math.max(widestPanel, Math.sqrt(totalArea * viewportRatio * 1.2))
  const panelRows = []
  let currentRow = []
  let currentRowWidth = 0
  let currentRowHeight = 0

  panelMetrics.forEach((panel) => {
    const exceedsWidth = currentRow.length && currentRowWidth + panelGapX + panel.width > targetRowWidth
    const leavesLargeVerticalGap = currentRow.length && panel.height < currentRowHeight * .72
    if (exceedsWidth || leavesLargeVerticalGap) {
      panelRows.push({ panels: currentRow, width: currentRowWidth, height: currentRowHeight })
      currentRow = []
      currentRowWidth = 0
      currentRowHeight = 0
    }
    currentRow.push(panel)
    currentRowWidth += (currentRow.length > 1 ? panelGapX : 0) + panel.width
    currentRowHeight = Math.max(currentRowHeight, panel.height)
  })
  if (currentRow.length) panelRows.push({ panels: currentRow, width: currentRowWidth, height: currentRowHeight })

  const packedPanels = []
  let cursorY = outerPadding
  panelRows.forEach((row) => {
    let cursorX = outerPadding + (targetRowWidth - row.width) / 2
    row.panels.forEach((panel) => {
      packedPanels.push({ ...panel, left: cursorX, top: cursorY })
      cursorX += panel.width + panelGapX
    })
    cursorY += row.height + panelGapY
  })

  packedPanels.forEach(({ stack, skillIds, skillsPerRow, width, height, left, top }) => {
    const centerX = left + width / 2
    const centerY = top + height / 2
    map.set(stack.id, { x: centerX, y: top + 100 })
    skillIds.forEach((skillId, skillIndex) => {
      const row = Math.floor(skillIndex / skillsPerRow)
      const rowStart = row * skillsPerRow
      const itemsInRow = Math.min(skillsPerRow, skillIds.length - rowStart)
      const column = skillIndex - rowStart
      map.set(skillId, {
        x: centerX + (column - (itemsInRow - 1) / 2) * skillGapX,
        y: top + 260 + row * skillGapY
      })
    })
    combos.push({
      id: `panel-${stack.id}`,
      data: { kind: 'panel', title: stack.name, stackId: stack.id },
      style: { x: centerX, y: centerY, collapsedSize: [width, height] }
    })
  })
  return { positions: map, combos }
}

function buildIndustryLayout(nodes) {
  const map = new Map()
  const combos = []
  const industries = nodes.filter((node) => node.type === 'industry')
  const jobs = nodes.filter((node) => node.type === 'position')
  const industryColumns = industries.length > 12 ? 2 : 1
  const industryRows = Math.ceil(industries.length / industryColumns)
  const jobColumns = Math.min(6, Math.max(2, Math.ceil(Math.sqrt(jobs.length * 1.8))))
  const jobRows = Math.ceil(jobs.length / jobColumns)
  const industryGapX = 150
  const industryGapY = 178
  const jobGapX = 238
  const jobGapY = 210
  const contentHeight = Math.max(760, Math.max(0, industryRows - 1) * industryGapY, Math.max(0, jobRows - 1) * jobGapY)
  const industryBandWidth = industryColumns === 1 ? 230 : 390
  const industryStartX = 130
  const jobStartX = industryStartX + industryBandWidth / 2 + 210
  industries.forEach((industry, index) => {
    const column = index % industryColumns
    const row = Math.floor(index / industryColumns)
    map.set(industry.id, {
      x: industryStartX + column * industryGapX,
      y: 130 + row * (contentHeight / Math.max(1, industryRows - 1))
    })
  })
  jobs.forEach((job, index) => map.set(job.id, {
    x: jobStartX + (index % jobColumns) * jobGapX,
    y: 130 + Math.floor(index / jobColumns) * jobGapY
  }))
  combos.push({
    id: 'industry-band',
    data: { kind: 'panel', title: '行业' },
    style: {
      x: industryStartX + Math.max(0, industryColumns - 1) * industryGapX / 2,
      y: contentHeight / 2 + 130,
      collapsedSize: [industryBandWidth, contentHeight + 150]
    }
  })
  combos.push({
    id: 'position-band',
    data: { kind: 'panel', title: '适配岗位' },
    style: {
      x: jobStartX + Math.max(0, jobColumns - 1) * jobGapX / 2,
      y: contentHeight / 2 + 130,
      collapsedSize: [Math.max(560, Math.max(0, jobColumns - 1) * jobGapX + 190), contentHeight + 150]
    }
  })
  return { positions: map, combos }
}

function buildViewLayout(viewId, nodes, edges) {
  if (viewId === 'level') return buildLevelLayout(nodes, edges)
  if (viewId === 'stack') return buildStackLayout(nodes, edges)
  if (viewId === 'industry') return buildIndustryLayout(nodes)
  return buildIntegratedLayout(nodes, edges)
}

function toG6Data() {
  return {
    nodes: graphData.nodes.map((node) => ({ id: node.id, data: { ...node }, style: positions.get(node.id) })),
    edges: graphData.edges.map((edge) => ({ id: edge.id, source: edge.source, target: edge.target, data: { ...edge } })),
    combos: graphData.combos.map((combo) => ({ ...combo, data: { ...combo.data }, style: { ...combo.style } }))
  }
}

function edgeType(datum) {
  if (['skill_prerequisite', 'related_position'].includes(datum.data.type)) return 'quadratic'
  if (isIntegratedView.value) return 'quadratic'
  if (!isExplore.value && ['stack', 'industry'].includes(activeView.value)) return 'line'
  return 'cubic-horizontal'
}

function createGraph() {
  if (!canvasRef.value || graph) return
  const { width, height } = stageSize()
  graph = new Graph({
    container: canvasRef.value,
    width,
    height,
    background: 'transparent',
    padding: isExplore.value ? [110, 76, 110, 76] : [90, 68, 90, 68],
    data: toG6Data(),
    node: {
      type: (datum) => nodeVisual(datum.data.type).shape,
      style: (datum) => {
        const config = entityConfig(datum.data.type)
        const visual = nodeVisual(datum.data.type)
        const isSkill = datum.data.type === 'skill'
        return {
          size: visual.size,
          radius: visual.radius,
          fill: config.color,
          stroke: '#FFFFFF',
          lineWidth: 2,
          shadowColor: 'rgba(31, 41, 55, 0.14)',
          shadowBlur: isIntegratedView.value ? 0 : 3,
          shadowOffsetY: 2,
          labelText: datum.data.name,
          labelFill: '#FFFFFF',
          labelFontSize: isSkill ? 11.5 : 12.5,
          labelFontWeight: 600,
          labelPlacement: 'center',
          labelOffsetY: 0,
          labelMaxWidth: visual.size[0] - 14,
          labelWordWrap: true,
          labelMaxLines: 3,
          labelBackground: false,
          labelPointerEvents: 'none',
          zIndex: 2,
          cursor: 'pointer'
        }
      },
      state: {
        selected: {
          lineWidth: 4,
          stroke: '#F56C2D',
          shadowColor: '#F56C2D',
          shadowBlur: 14,
          opacity: 1,
          fillOpacity: 1,
          strokeOpacity: 1,
          labelOpacity: 1
        },
        active: {
          lineWidth: 3,
          stroke: '#FFFFFF',
          opacity: 1,
          fillOpacity: 1,
          strokeOpacity: 1,
          labelOpacity: 1
        },
        inactive: {
          opacity: 1,
          fillOpacity: .16,
          strokeOpacity: .16,
          labelOpacity: .16,
          shadowBlur: 0
        }
      }
    },
    edge: {
      type: edgeType,
      style: (datum) => {
        const config = relationConfig(datum.data.type)
        const curveDirection = String(datum.id).split('').reduce((sum, char) => sum + char.charCodeAt(0), 0) % 2 ? 1 : -1
        return {
          stroke: config.color,
          lineWidth: datum.data.type === 'related_position'
            ? (isIntegratedView.value ? 1.9 : 2.1)
            : (isIntegratedView.value ? 1.45 : 1.65),
          opacity: isIntegratedView.value ? .82 : .9,
          lineDash: config.lineDash || undefined,
          curveOffset: 34 * curveDirection,
          endArrow: true,
          endArrowSize: 7,
          labelText: edgeLabelsVisible ? datum.data.label : '',
          labelFill: '#475467',
          labelFontSize: 12,
          labelFontWeight: 600,
          labelBackground: true,
          labelBackgroundFill: '#FFFFFF',
          labelBackgroundOpacity: .96,
          labelBackgroundPadding: [2, 5, 2, 5],
          labelAutoRotate: false,
          pointerEvents: 'none',
          labelPointerEvents: 'none',
          zIndex: 1
        }
      },
      state: {
        active: { lineWidth: 2.4, opacity: 1 },
        inactive: { opacity: .06 }
      }
    },
    combo: {
      type: 'rect',
      style: (datum) => {
        const kind = datum.data?.kind
        const isLane = kind === 'lane'
        const isSkillPool = kind === 'skill-pool'
        return {
          x: datum.style?.x,
          y: datum.style?.y,
          collapsedSize: datum.style?.collapsedSize,
          padding: 0,
          fill: isLane ? '#F8FAFC' : '#FFFFFF',
          fillOpacity: isLane ? .5 : .82,
          stroke: isSkillPool ? '#BFDBFE' : '#DDE4EC',
          lineWidth: 1,
          lineDash: isLane || isSkillPool ? [6, 5] : undefined,
          radius: 6,
          labelText: datum.data?.title,
          labelFill: isSkillPool ? '#2563EB' : '#64748B',
          labelFontSize: 11,
          labelFontWeight: 700,
          labelPlacement: 'top-left',
          labelOffsetX: 10,
          labelOffsetY: 8,
          labelBackground: true,
          labelBackgroundFill: '#FFFFFF',
          labelBackgroundOpacity: .96,
          labelBackgroundPadding: [3, 6, 3, 6],
          pointerEvents: 'none',
          labelPointerEvents: 'none',
          draggable: false,
          droppable: false,
          zIndex: 0
        }
      }
    },
    behaviors: [
      'drag-canvas',
      'zoom-canvas',
      { type: 'drag-element', animation: false, dropEffect: 'none', hideEdge: 'none' }
    ],
    animation: false
  })
  graph.on(NodeEvent.CLICK, (event) => {
    cancelPendingNodeClick()
    nodeClickTimer = window.setTimeout(() => handleNodeClick(event.target.id), 220)
  })
  graph.on(NodeEvent.DBLCLICK, (event) => {
    cancelPendingNodeClick()
    handleNodeDoubleClick(event.target.id)
  })
  graph.on(NodeEvent.DRAG_START, async () => {
    if (!edgeLabelsVisible) return
    edgeLabelsVisible = false
    await graph.draw()
  })
  graph.on(NodeEvent.DRAG_END, (event) => {
    const nodePosition = graph.getElementPosition(event.target.id)
    if (nodePosition) positions.set(event.target.id, { x: nodePosition[0], y: nodePosition[1] })
    updateZoom()
  })
  graph.on(CanvasEvent.CLICK, clearSelection)
  graph.on('aftertransform', handleTransform)
}

async function renderGraph({ fit = false, viewport = null } = {}) {
  await nextTick()
  if (!graph) createGraph()
  if (!graph) return
  graph.setData(toG6Data())
  await graph.render()
  if (viewport) await restoreViewport(viewport)
  else if (fit) await fitGraph()
  await updateZoom()
  if (selectedNodeId.value) await applySelection(selectedNodeId.value)
}

function capturePositions() {
  if (!graph) return new Map(positions)
  const captured = new Map()
  graphData.nodes.forEach((node) => {
    const value = graph.getElementPosition(node.id)
    if (value) captured.set(node.id, { x: value[0], y: value[1] })
  })
  return captured
}

function captureViewport() {
  if (!graph) return null
  try {
    const viewportCenter = graph.getCanvasCenter()
    return {
      zoom: graph.getZoom(),
      center: graph.getCanvasByViewport(viewportCenter)
    }
  } catch {
    return null
  }
}

async function restoreViewport(viewport) {
  if (!graph || !viewport) return
  const viewportCenter = graph.getCanvasCenter()
  await graph.zoomTo(viewport.zoom, false, viewportCenter)
  const currentCenter = graph.getViewportByCanvas(viewport.center)
  await graph.translateBy([
    viewportCenter[0] - currentCenter[0],
    viewportCenter[1] - currentCenter[1]
  ], false)
}

async function updateZoom() {
  if (!graph) return
  let zoom
  try {
    zoom = graph.getZoom()
  } catch {
    return
  }
  if (!Number.isFinite(zoom)) return
  zoomPercent.value = Math.round(zoom * 100)
  const shouldShowLabels = zoom >= .5
  if (shouldShowLabels !== edgeLabelsVisible) {
    edgeLabelsVisible = shouldShowLabels
    await graph.draw()
  }
}

function handleTransform() {
  window.cancelAnimationFrame(transformFrame)
  transformFrame = window.requestAnimationFrame(() => updateZoom())
}

async function clearSelection() {
  cancelPendingNodeClick()
  selectedNodeId.value = ''
  detailPanelOpen.value = false
  if (isIntegratedView.value) return
  if (!graph) return
  // G6 can retain opacity from removed states when clearing a large state map.
  // Recreate the current graph so a blank-canvas click always restores default visuals.
  const viewport = captureViewport()
  positions = capturePositions()
  graph.destroy()
  graph = null
  await renderGraph({ viewport })
}

async function applySelection(id) {
  if (!graph) return
  const incidentEdges = graphData.edges.filter((edge) => edge.source === id || edge.target === id)
  const incidentIds = new Set(incidentEdges.map((edge) => edge.id))
  const neighbourIds = new Set(incidentEdges.flatMap((edge) => [edge.source, edge.target]))
  branchOrigins.forEach((sourceId, positionId) => {
    if (sourceId === id) neighbourIds.add(positionId)
  })
  // G6 can retain a previous inactive state when a node is selected repeatedly.
  // Clear both state maps before applying the new selection so the selected node
  // cannot keep the low-opacity style from the previous selection.
  await graph.setElementState(Object.fromEntries(graphData.nodes.map((node) => [node.id, []])), false)
  await graph.setElementState(Object.fromEntries(graphData.edges.map((edge) => [edge.id, []])), false)
  await graph.setElementState(Object.fromEntries(graphData.nodes.map((node) => [
    node.id,
    node.id === id ? ['selected'] : neighbourIds.has(node.id) ? ['active'] : ['inactive']
  ])), false)
  await graph.setElementState(Object.fromEntries(graphData.edges.map((edge) => [
    edge.id,
    incidentIds.has(edge.id) ? ['active'] : ['inactive']
  ])), false)
}

async function selectNode(id, focus = false) {
  if (isIntegratedView.value) {
    selectedNodeId.value = ''
    if (focus && graph && graphData.nodes.some((node) => node.id === id)) {
      await graph.focusElement(id, { duration: 260, easing: 'ease-in-out' })
    }
    return
  }
  selectedNodeId.value = id
  if (!graphData.nodes.some((node) => node.id === id)) return
  await applySelection(id)
  if (focus && graph) await graph.focusElement(id, { duration: 260, easing: 'ease-in-out' })
}

async function handleNodeClick(id) {
  if (isIntegratedView.value) return
  if (!isExplore.value) detailPanelOpen.value = false
  if (isExplore.value && branchPositionIds.has(id)) {
    await enterPositionContext(id)
    return
  }
  await selectNode(id)
}

function occupied(position, currentPositions, minDistance = 112) {
  return [...currentPositions.values()].some((item) => Math.hypot(item.x - position.x, item.y - position.y) < minDistance)
}

function visibleCanvasBounds() {
  const { width, height } = stageSize()
  if (!graph) return { minX: 80, maxX: width - 80, minY: 70, maxY: height - 170 }
  const topLeft = graph.getCanvasByViewport([74, 64])
  const bottomRight = graph.getCanvasByViewport([width - 74, height - 174])
  return {
    minX: Math.min(topLeft[0], bottomRight[0]),
    maxX: Math.max(topLeft[0], bottomRight[0]),
    minY: Math.min(topLeft[1], bottomRight[1]),
    maxY: Math.max(topLeft[1], bottomRight[1])
  }
}

function expansionPosition(source, index, total, currentPositions) {
  const sourcePosition = currentPositions.get(source.id) || { x: 420, y: 300 }
  const bounds = visibleCanvasBounds()
  const clampPoint = ([offsetX, offsetY]) => ({
    x: Math.min(bounds.maxX, Math.max(bounds.minX, sourcePosition.x + offsetX)),
    y: Math.min(bounds.maxY, Math.max(bounds.minY, sourcePosition.y + offsetY))
  })
  const preferredOffsets = source.type === 'tech_stack'
    ? [[190, 0], [0, -170], [0, 170], [-190, 0], [145, -140], [145, 140], [-145, -140], [-145, 140]]
    : [[225, -125], [225, 125], [340, -70], [340, 70], [150, -205], [150, 205], [-190, -135], [-190, 135]]

  for (let offsetIndex = 0; offsetIndex < preferredOffsets.length; offsetIndex += 1) {
    const offset = preferredOffsets[(offsetIndex + index * 2) % preferredOffsets.length]
    const point = clampPoint(offset)
    if (!occupied(point, currentPositions)) return point
  }

  const gridCandidates = []
  for (let y = bounds.minY; y <= bounds.maxY; y += 112) {
    for (let x = bounds.minX; x <= bounds.maxX; x += 126) {
      gridCandidates.push({ x, y })
    }
  }
  gridCandidates.sort((a, b) => {
    const aPenalty = a.x < sourcePosition.x ? 260 : 0
    const bPenalty = b.x < sourcePosition.x ? 260 : 0
    return Math.hypot(a.x - sourcePosition.x, a.y - sourcePosition.y) + aPenalty
      - Math.hypot(b.x - sourcePosition.x, b.y - sourcePosition.y) - bPenalty
  })
  const openPoint = gridCandidates.find((point) => !occupied(point, currentPositions, 104))
  if (openPoint) return openPoint

  let point
  if (source.type === 'tech_stack') {
    const angle = -Math.PI / 2 + index * Math.PI * 2 / Math.max(1, total)
    point = { x: sourcePosition.x + Math.cos(angle) * 185, y: sourcePosition.y + Math.sin(angle) * 155 }
  } else {
    point = {
      x: sourcePosition.x + 220,
      y: sourcePosition.y + (index - (total - 1) / 2) * 105
    }
  }
  return clampPoint([point.x - sourcePosition.x, point.y - sourcePosition.y])
}

async function handleNodeDoubleClick(id) {
  if (isIntegratedView.value) return
  if (!isExplore.value) {
    await selectNode(id, true)
    detailPanelOpen.value = true
    return
  }
  if (expandedIds.has(id)) return
  const source = graphData.nodes.find((node) => node.id === id)
  if (!source) return
  const expansion = getDirectExpansion(id)
  if (!expansion.nodes.length && !expansion.edges.length) return

  const currentPositions = capturePositions()
  positions = currentPositions
  const existingIds = new Set(graphData.nodes.map((node) => node.id))
  const newNodes = expansion.nodes.filter((node) => !existingIds.has(node.id))
  newNodes.forEach((node, index) => positions.set(node.id, expansionPosition(source, index, newNodes.length, positions)))
  graphData.nodes.push(...cloneNodes(newNodes))

  const edgeIds = new Set(graphData.edges.map((edge) => edge.id))
  graphData.edges.push(...cloneEdges(expansion.edges.filter((edge) => !edgeIds.has(edge.id))))
  const newNodeIds = new Set(newNodes.map((node) => node.id))
  expansion.branchNodeIds.filter((nodeId) => newNodeIds.has(nodeId)).forEach((nodeId) => {
    branchPositionIds.add(nodeId)
    branchOrigins.set(nodeId, id)
  })
  expandedIds.add(id)
  await renderGraph({ viewport: captureViewport() })
  await selectNode(id)
}

function snapshotExploreState() {
  return {
    nodes: cloneNodes(graphData.nodes),
    edges: cloneEdges(graphData.edges),
    positions: new Map(capturePositions()),
    expandedIds: new Set(expandedIds),
    branchPositionIds: new Set(branchPositionIds),
    branchOrigins: new Map(branchOrigins),
    path: explorePath.value.map((item) => ({ ...item })),
    viewport: captureViewport(),
    selectedNodeId: selectedNodeId.value
  }
}

function replaceReactiveSet(target, values) {
  target.clear()
  values.forEach((value) => target.add(value))
}

function replaceReactiveMap(target, values) {
  target.clear()
  values.forEach((value, key) => target.set(key, value))
}

async function enterPositionContext(positionId) {
  const position = getNodeById(positionId)
  if (!position) return
  exploreHistory.value.push(snapshotExploreState())
  const centered = getPositionCenterGraph(positionId)
  Object.assign(graphData, { nodes: cloneNodes(centered.nodes), edges: cloneEdges(centered.edges), combos: [] })
  positions = new Map()
  const { width, height } = stageSize()
  const centerX = width / 2 - 120
  const centerY = height / 2 - 10
  positions.set(positionId, { x: centerX, y: centerY })
  centered.nodes.filter((node) => node.type === 'level').forEach((node, index, levels) => {
    positions.set(node.id, { x: centerX + 270, y: centerY + (index - (levels.length - 1) / 2) * 130 })
  })
  replaceReactiveSet(expandedIds, [positionId])
  branchPositionIds.clear()
  branchOrigins.clear()
  explorePath.value = [...explorePath.value, { id: positionId, name: position.name }]
  selectedNodeId.value = positionId
  await renderGraph({ fit: true })
  await selectNode(positionId)
}

async function returnToPrevious() {
  const snapshot = exploreHistory.value.pop()
  if (!snapshot) return
  Object.assign(graphData, { nodes: cloneNodes(snapshot.nodes), edges: cloneEdges(snapshot.edges), combos: [] })
  positions = new Map(snapshot.positions)
  replaceReactiveSet(expandedIds, snapshot.expandedIds)
  replaceReactiveSet(branchPositionIds, snapshot.branchPositionIds)
  replaceReactiveMap(branchOrigins, snapshot.branchOrigins)
  explorePath.value = snapshot.path.map((item) => ({ ...item }))
  selectedNodeId.value = snapshot.selectedNodeId
  await renderGraph({ viewport: snapshot.viewport })
}

function saveCurrentViewState(viewId) {
  if (!graph || isExplore.value) return
  viewStateCache.set(viewId, { positions: new Map(capturePositions()), viewport: captureViewport() })
}

async function loadView(viewId, restoreCached = true) {
  cancelPendingNodeClick()
  loading.value = true
  try {
    const dataset = getViewGraph(viewId)
    allViewEdges.value = cloneEdges(dataset.edges)
    const cached = restoreCached ? viewStateCache.get(viewId) : null
    const layout = buildViewLayout(viewId, dataset.nodes, dataset.edges)
    positions = cached ? new Map(cached.positions) : layout.positions
    Object.assign(graphData, {
      nodes: cloneNodes(dataset.nodes),
      edges: cloneEdges(dataset.edges.filter((edge) => relationFilters.value.includes(edge.type))),
      combos: layout.combos
    })
    selectedNodeId.value = ''
    detailPanelOpen.value = false
    graph?.destroy()
    graph = null
    await renderGraph({ fit: !cached, viewport: cached?.viewport || null })
  } finally {
    loading.value = false
  }
}

async function reloadCloudDataset() {
  loading.value = true
  errorMessage.value = ''
  try {
    await loadPanoramaDataset()
    if (isExplore.value) await resetExplore()
    else await loadView(activeView.value, false)
  } catch (error) {
    errorMessage.value = error?.message || '请检查云端 MySQL 与全景图谱接口连接。'
  } finally {
    loading.value = false
  }
}

async function handleViewChange(viewId) {
  const previousView = currentRenderedView.value
  saveCurrentViewState(previousView)
  try {
    await loadView(viewId, true)
    currentRenderedView.value = viewId
  } catch (error) {
    activeView.value = previousView
    console.error('切换全景图谱视图失败:', error)
    ElMessage.error('视图加载失败，请重试')
  }
}

async function applyViewRelationFilter() {
  if (isExplore.value) return
  positions = capturePositions()
  const viewport = captureViewport()
  graphData.edges = cloneEdges(allViewEdges.value.filter((edge) => relationFilters.value.includes(edge.type)))
  await renderGraph({ viewport })
}

async function resetExplore() {
  cancelPendingNodeClick()
  const initial = getDefaultExploreGraph()
  Object.assign(graphData, { nodes: cloneNodes(initial.nodes), edges: [], combos: [] })
  positions = buildExploreDefaultLayout(initial.nodes)
  selectedNodeId.value = ''
  expandedIds.clear()
  branchPositionIds.clear()
  branchOrigins.clear()
  exploreHistory.value = []
  explorePath.value = [{ id: 'root', name: '默认探索' }]
  await renderGraph({ fit: true })
}

async function resetCurrentLayout() {
  searchText.value = ''
  if (isExplore.value) return resetExplore()
  viewStateCache.delete(activeView.value)
  await loadView(activeView.value, false)
}

function querySearch(query, callback) {
  callback(searchGraphNodes(query, Object.keys(ENTITY_TYPES)))
}

async function handleSearchSelect(item) {
  searchText.value = item.name
  detailPanelOpen.value = false
  if (isExplore.value && !graphData.nodes.some((node) => node.id === item.id)) {
    positions = capturePositions()
    const viewportCenter = graph
      ? graph.getCanvasByViewport(graph.getCanvasCenter())
      : [stageSize().width / 2, stageSize().height / 2]
    positions.set(item.id, { x: viewportCenter[0], y: viewportCenter[1] })
    graphData.nodes.push({ ...item })
    await renderGraph({ viewport: captureViewport() })
  } else if (!isExplore.value && !graphData.nodes.some((node) => node.id === item.id)) {
    const targetView = item.type === 'tech_stack' ? 'stack' : item.type === 'industry' ? 'industry' : 'integrated'
    activeView.value = targetView
    await handleViewChange(targetView)
  }
  await selectNode(item.id, true)
}

async function handleSearchEnter() {
  const result = searchGraphNodes(searchText.value, Object.keys(ENTITY_TYPES))[0]
  if (result) await handleSearchSelect(result)
  else ElMessage.warning('未找到匹配实体')
}

function minimumGraphZoom() {
  if (isExplore.value) return .28
  return .2
}

function primaryStackNodeId() {
  if (activeView.value !== 'stack') return ''
  const relationCounts = new Map()
  graphData.edges.forEach((edge) => {
    if (edge.type !== 'stack_contains') return
    relationCounts.set(edge.source, (relationCounts.get(edge.source) || 0) + 1)
  })
  return graphData.nodes
    .filter((node) => node.type === 'tech_stack')
    .sort((left, right) => (relationCounts.get(right.id) || 0) - (relationCounts.get(left.id) || 0))[0]?.id || ''
}

async function focusPrimaryStackPanel() {
  if (!graph) return
  const stackNodeId = primaryStackNodeId()
  const panel = graphData.combos.find((combo) => combo.data?.stackId === stackNodeId)
  if (!panel) return
  const viewportCenter = graph.getCanvasCenter()
  const panelViewportPosition = graph.getViewportByCanvas([panel.style.x, panel.style.y])
  await graph.translateBy([
    viewportCenter[0] - panelViewportPosition[0],
    viewportCenter[1] - panelViewportPosition[1]
  ], false)
}

async function changeZoom(delta) {
  if (!graph) return
  await graph.zoomTo(Math.min(2.2, Math.max(minimumGraphZoom(), graph.getZoom() + delta)), { duration: 160 })
  await updateZoom()
}

async function fitGraph() {
  if (!graph || !graphData.nodes.length) return
  await graph.fitView({ when: 'always' })
  if (!isExplore.value) {
    await graph.zoomTo(DEFAULT_2D_ZOOM, false, graph.getCanvasCenter())
    await focusPrimaryStackPanel()
  }
  await updateZoom()
}

async function toggleFullscreen() {
  try {
    if (!document.fullscreenElement) await workbenchRef.value?.requestFullscreen()
    else await document.exitFullscreen()
  } catch {
    ElMessage.warning('当前浏览器未允许全屏显示')
  }
}

function scheduleResize() {
  window.clearTimeout(resizeTimer)
  resizeTimer = window.setTimeout(async () => {
    if (!graph) return
    const { width, height } = stageSize()
    const [currentWidth, currentHeight] = graph.getSize()
    if (currentWidth === width && currentHeight === height) return
    graph.resize(width, height)
    await fitGraph()
  }, 100)
}

function handleFullscreenChange() {
  isFullscreen.value = document.fullscreenElement === workbenchRef.value
  scheduleResize()
}

function scheduleLegendReveal() {
  window.clearTimeout(legendIdleTimer)
  legendIdleTimer = window.setTimeout(() => { legendVisible.value = true }, 1100)
}

function handleStagePointerMove() {
  legendVisible.value = false
  scheduleLegendReveal()
}

watch(selectedNodeId, () => nextTick(scheduleResize))

onMounted(async () => {
  document.addEventListener('fullscreenchange', handleFullscreenChange)
  resizeObserver = new ResizeObserver(scheduleResize)
  if (stageRef.value) resizeObserver.observe(stageRef.value)
  await reloadCloudDataset()
  scheduleLegendReveal()
})

onBeforeUnmount(() => {
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
  window.clearTimeout(resizeTimer)
  cancelPendingNodeClick()
  window.clearTimeout(legendIdleTimer)
  window.cancelAnimationFrame(transformFrame)
  resizeObserver?.disconnect()
  graph?.destroy()
  graph = null
})
</script>

<style scoped>
.panorama-workbench {
  height: 100%;
  min-height: 560px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid #E4E7ED;
  border-radius: 6px;
  color: #303133;
  background: #FFFFFF;
}
.panorama-workbench:fullscreen { height: 100vh; border: 0; border-radius: 0; }
.workbench-header { min-height: 72px; padding: 12px 16px; display: flex; align-items: center; justify-content: space-between; gap: 20px; border-bottom: 1px solid #EBEEF5; flex-shrink: 0; }
.title-block { min-width: 305px; }
.title-row { display: flex; align-items: center; gap: 10px; }
.title-row h1 { margin: 0; font-size: 18px; line-height: 1.25; color: #303133; letter-spacing: 0; }
.title-row strong { color: #F56C2D; font-size: 13px; }
.title-divider { width: 1px; height: 15px; background: #DCDFE6; }
.scope-meta { display: flex; gap: 0; margin-top: 8px; color: #909399; font-size: 11px; }
.scope-meta span + span::before { content: ''; display: inline-block; height: 9px; margin: 0 8px; border-left: 1px solid #DCDFE6; }
.header-controls { min-width: 0; display: flex; align-items: center; justify-content: flex-end; gap: 12px; }
.view-switch { flex-shrink: 0; }
.graph-search { width: min(340px, 30vw); }
.search-option { width: 100%; display: grid; grid-template-columns: 9px minmax(0, 1fr) auto; gap: 8px; align-items: center; }
.search-dot { width: 8px; height: 8px; border-radius: 50%; }
.search-option strong { overflow: hidden; font-size: 12px; text-overflow: ellipsis; white-space: nowrap; }
.search-option small { color: #909399; font-size: 10px; }
.workbench-toolbar { min-height: 46px; padding: 7px 12px; display: flex; align-items: center; justify-content: space-between; gap: 12px; border-bottom: 1px solid #EBEEF5; background: #FAFBFC; flex-shrink: 0; }
.toolbar-left, .toolbar-right { min-width: 0; display: flex; align-items: center; gap: 8px; }
.toolbar-right { justify-content: flex-end; }
.toolbar-divider { width: 1px; height: 20px; margin: 0 2px; background: #DCDFE6; }
.visible-count, .view-structure { color: #909399; font-size: 11px; white-space: nowrap; }
.explore-path { min-width: 0; display: flex; align-items: center; gap: 4px; color: #909399; font-size: 11px; }
.explore-path span { max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.explore-path span.current { color: #F56C2D; font-weight: 600; }
.explore-path .el-icon { color: #C0C4CC; font-size: 10px; }
.relation-filter-panel { padding: 2px 4px; }
.filter-head { display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 12px; }
.filter-head span { color: #909399; }
.relation-filter-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 12px; }
.filter-line { width: 14px; height: 2px; display: inline-block; margin: 0 6px 3px 0; }
.graph-stage { position: relative; flex: 1; min-width: 0; min-height: 0; overflow: hidden; background: #F8FAFC; }
.graph-canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
.graph-stage.has-detail .graph-canvas { right: 430px; width: auto; }
.graph-stage.has-skill-detail .graph-canvas { right: 520px; }
.graph-stage.has-position-detail .graph-canvas { right: 520px; }
.detail-panel { position: absolute; top: 0; right: 0; bottom: 0; z-index: 9; width: 430px; overflow-y: auto; padding: 26px 24px 30px; border-left: 1px solid #E4E7ED; background: rgba(255,255,255,.98); box-shadow: -6px 0 18px rgba(15,23,42,.06); }
.detail-panel-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 14px; }
.detail-kicker { display: block; margin-bottom: 6px; color: #909399; font-size: 13px; }
.detail-panel h2 { margin: 0; color: #303133; font-size: 24px; line-height: 1.3; overflow-wrap: anywhere; }
.detail-summary { display: flex; align-items: center; gap: 12px; margin-top: 22px; padding: 16px; border-radius: 8px; background: #F8FAFC; }
.detail-avatar { width: 46px; height: 46px; display: grid; place-items: center; flex: 0 0 auto; border-radius: 50%; color: #FFFFFF; font-size: 16px; font-weight: 700; }
.detail-summary div { min-width: 0; }
.detail-summary strong, .detail-summary span { display: block; overflow-wrap: anywhere; }
.detail-summary strong { color: #303133; font-size: 14px; }
.detail-summary span { margin-top: 4px; color: #909399; font-size: 12px; }
.detail-metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1px; margin: 14px 0 0; border: 1px solid #EBEEF5; border-radius: 7px; overflow: hidden; background: #EBEEF5; }
.detail-metrics div { min-width: 0; padding: 10px 7px; background: #FFFFFF; text-align: center; }
.detail-metrics dt { color: #909399; font-size: 10px; }
.detail-metrics dd { margin: 4px 0 0; color: #303133; font-size: 15px; font-weight: 700; }
.detail-section { margin-top: 20px; }
.detail-section-title { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 9px; }
.detail-section-title strong { color: #303133; font-size: 14px; }
.detail-section-title span { color: #A8ABB2; font-size: 10px; }
.detail-relation-list { display: grid; gap: 7px; }
.detail-relation-row { display: grid; grid-template-columns: 8px minmax(0, 1fr) auto; gap: 8px; align-items: center; color: #606266; font-size: 12px; }
.relation-mark { width: 7px; height: 7px; border-radius: 50%; }
.detail-relation-row em { color: #303133; font-size: 11px; font-style: normal; font-weight: 700; }
.detail-neighbor-list { display: grid; gap: 5px; }
.detail-neighbor-list button { min-width: 0; display: grid; grid-template-columns: 8px minmax(0, 1fr) auto; gap: 8px; align-items: center; padding: 8px 0; border: 0; border-bottom: 1px solid #F0F2F5; color: #606266; background: transparent; text-align: left; cursor: pointer; }
.detail-neighbor-list button:hover .neighbor-name { color: #F56C2D; }
.neighbor-dot { width: 8px; height: 8px; border-radius: 50%; }
.neighbor-name { min-width: 0; overflow: hidden; color: #303133; font-size: 12px; text-overflow: ellipsis; white-space: nowrap; transition: color .16s ease; }
.detail-neighbor-list small { color: #A8ABB2; font-size: 10px; }
.detail-empty { color: #A8ABB2; font-size: 11px; }
.detail-definition { margin: 26px 0 0; padding-top: 16px; border-top: 1px solid #EBEEF5; color: #909399; font-size: 12px; line-height: 1.7; }
.detail-copy { margin: 0; color: #667085; font-size: 12px; line-height: 1.75; }
.detail-tags { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }
.detail-tags span { padding: 5px 9px; border-radius: 12px; color: #526071; background: #F1F5F9; font-size: 11px; line-height: 1.2; }
.detail-tags-skill span { color: #1D4ED8; background: #EFF6FF; }
.career-path { display: flex; align-items: center; gap: 4px; overflow-x: auto; padding-bottom: 3px; }
.career-path > span { display: inline-flex; align-items: center; gap: 4px; flex-shrink: 0; padding: 8px 9px; border: 1px solid #E5E7EB; border-radius: 6px; color: #667085; background: #F8FAFC; font-size: 11px; }
.career-path .el-icon { color: #A8ABB2; font-size: 12px; }
.ability-grid { display: grid; gap: 7px; }
.ability-grid div { display: grid; grid-template-columns: 74px minmax(0, 1fr); gap: 8px; padding: 8px 9px; border-radius: 5px; background: #F8FAFC; }
.ability-grid strong { color: #344054; font-size: 11px; }
.ability-grid span { color: #667085; font-size: 11px; line-height: 1.45; }
.graph-state-layer { position: absolute; inset: 0; z-index: 8; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; color: #F56C2D; background: rgba(248,250,252,.72); font-size: 26px; }
.graph-state-layer strong { color: #344054; font-size: 14px; }
.graph-state-layer span { max-width: 380px; color: #64748B; text-align: center; font-size: 12px; }
.graph-legend { position: absolute; top: 12px; left: 50%; z-index: 5; width: max-content; max-width: calc(100% - 220px); padding: 7px 10px; transform: translateX(-50%); border: 1px solid #E1E6EC; border-radius: 5px; background: rgba(255,255,255,.96); box-shadow: 0 3px 10px rgba(15,23,42,.05); }
.graph-stage.has-detail .graph-legend { left: calc((100% - 430px) / 2); max-width: calc(100% - 462px); }
.graph-stage.has-skill-detail .graph-legend { left: calc((100% - 520px) / 2); max-width: calc(100% - 552px); }
.graph-stage.has-position-detail .graph-legend { left: calc((100% - 520px) / 2); max-width: calc(100% - 552px); }
.legend-slide-enter-active, .legend-slide-leave-active { transition: opacity .18s ease, transform .18s ease; }
.legend-slide-enter-from, .legend-slide-leave-to { opacity: 0; transform: translate(-50%, -8px); }
.legend-row { display: flex; flex-wrap: wrap; align-items: center; gap: 5px 12px; color: #606266; font-size: 10px; }
.legend-row + .legend-row { margin-top: 6px; padding-top: 6px; border-top: 1px solid #F0F2F5; }
.legend-row strong { min-width: 28px; color: #303133; font-size: 10px; }
.legend-row > span { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }
.legend-shape { width: 10px; height: 10px; display: inline-block; }
.shape-circle, .shape-rect, .shape-diamond, .shape-triangle, .shape-hexagon { border-radius: 50%; transform: none; clip-path: none; }
.legend-line { width: 18px; height: 0; display: inline-block; border-top: 2px solid; }
.legend-line.dashed { border-top-style: dashed; }
.canvas-tools { position: absolute; right: 12px; bottom: 12px; z-index: 5; height: 34px; display: flex; align-items: center; gap: 5px; padding: 0 5px; border: 1px solid #E1E6EC; border-radius: 5px; background: rgba(255,255,255,.96); box-shadow: 0 3px 10px rgba(15,23,42,.05); }
.canvas-tools > span { min-width: 38px; color: #606266; font-size: 10px; text-align: center; }
@media (max-width: 1240px) {
  .workbench-header { align-items: flex-start; }
  .header-controls { flex-direction: column-reverse; align-items: flex-end; gap: 7px; }
  .graph-search { width: 360px; }
  .view-structure { display: none; }
}
@media (max-width: 900px) {
  .panorama-workbench { min-height: 620px; }
  .workbench-header { flex-direction: column; }
  .title-block, .header-controls, .graph-search { width: 100%; }
  .header-controls { align-items: stretch; }
  .view-switch { display: grid; grid-template-columns: repeat(2, 1fr); }
  .view-switch :deep(.el-radio-button__inner) { width: 100%; }
  .visible-count { display: none; }
  .graph-legend { top: 10px; left: 12px; width: calc(100% - 24px); max-width: none; transform: none; }
  .graph-stage.has-detail .graph-legend { display: none; }
  .legend-slide-enter-from, .legend-slide-leave-to { transform: translateY(-8px); }
  .canvas-tools { left: 50%; right: auto; transform: translateX(-50%); }
  .graph-stage.has-detail .graph-canvas { right: 100%; width: 0; }
  .detail-panel { width: 100%; border-left: 0; }
}
</style>
