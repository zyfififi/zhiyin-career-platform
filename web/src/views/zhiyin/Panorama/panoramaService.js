import { zhiyinApi } from '@/apis/zhiyin_api'

let panoramaNodes = []
let panoramaEdges = []
let datasetMeta = { source: 'mysql', stats: null, meta: {} }
let datasetPromise = null
let nodeMap = new Map()
const cloneNode = (node) => ({ ...node })
const cloneEdge = (edge) => ({ ...edge })
const STACK_SKILL_LIMIT = 8

export function setPanoramaDataset(dataset) {
  if (!dataset || !Array.isArray(dataset.nodes) || !Array.isArray(dataset.edges)) {
    throw new Error('图谱数据格式无效')
  }
  panoramaNodes = dataset.nodes.map(cloneNode)
  panoramaEdges = dataset.edges.map(cloneEdge)
  const sourceStats = dataset.stats || {}
  datasetMeta = {
    source: dataset.source || 'mysql',
    stats: {
      ...sourceStats,
      entityTotal: panoramaNodes.length,
      relationTotal: panoramaEdges.length
    },
    meta: { ...(dataset.meta || {}) }
  }
  nodeMap = new Map(panoramaNodes.map((node) => [node.id, node]))
  return getFullDataset()
}

export async function loadPanoramaDataset() {
  if (datasetPromise) return datasetPromise
  datasetPromise = zhiyinApi.getPanoramaGraph()
    .then((dataset) => setPanoramaDataset(dataset))
    .catch((error) => {
      datasetPromise = null
      throw error
    })
  return datasetPromise
}

export function getPanoramaDatasetMeta() {
  return { ...datasetMeta, stats: datasetMeta.stats ? { ...datasetMeta.stats } : null }
}

function defaultExploreNodes() {
  const typeOrder = ['industry', 'position', 'level', 'skill', 'tech_stack']
  const groups = new Map(typeOrder.map((type) => [type, panoramaNodes.filter((node) => node.type === type)]))
  const result = []
  let index = 0
  // Keep the landing state readable while showing a useful sample of every type.
  const targetCount = Math.min(30, panoramaNodes.length)
  while (result.length < targetCount) {
    let added = false
    typeOrder.forEach((type) => {
      const node = groups.get(type)[index]
      if (node && result.length < targetCount) {
        result.push(node)
        added = true
      }
    })
    if (!added) break
    index += 1
  }
  return result
}

export function getNodeById(id) {
  const node = nodeMap.get(id)
  return node ? cloneNode(node) : null
}

export function getDefaultExploreGraph() {
  return {
    nodes: defaultExploreNodes().map(cloneNode),
    edges: []
  }
}

export function getDirectRelations(nodeId, { entityTypes = null, relationTypes = null } = {}) {
  const node = nodeMap.get(nodeId)
  if (!node) return { nodes: [], edges: [] }

  const allowedNodeTypes = entityTypes ? new Set(entityTypes) : null
  const allowedRelationTypes = relationTypes ? new Set(relationTypes) : null
  const edges = panoramaEdges
    .filter((edge) => (edge.source === nodeId || edge.target === nodeId)
      && (!allowedRelationTypes || allowedRelationTypes.has(edge.type)))
    .map(cloneEdge)
  const nodeIds = new Set([nodeId, ...edges.flatMap((edge) => [edge.source, edge.target])])
  const nodes = [...nodeIds]
    .map((id) => nodeMap.get(id))
    .filter((item) => item && (!allowedNodeTypes || allowedNodeTypes.has(item.type)))
    .map(cloneNode)
  const visibleNodeIds = new Set(nodes.map((item) => item.id))
  visibleNodeIds.add(nodeId)

  return {
    nodes: nodes.some((item) => item.id === nodeId) ? nodes : [cloneNode(node)],
    edges: edges.filter((edge) => visibleNodeIds.has(edge.source) && visibleNodeIds.has(edge.target))
  }
}

export function getDirectExpansion(nodeId) {
  const node = nodeMap.get(nodeId)
  if (!node) return { nodes: [], edges: [], branchNodeIds: [] }

  let edges = []
  if (node.type === 'position') {
    edges = panoramaEdges.filter((edge) => edge.source === nodeId && edge.type === 'contains_level')
  } else if (node.type === 'level') {
    edges = panoramaEdges.filter((edge) => edge.source === nodeId && ['understand', 'master', 'proficient'].includes(edge.type))
  } else if (node.type === 'tech_stack') {
    edges = panoramaEdges.filter((edge) => edge.source === nodeId && edge.type === 'stack_contains')
  } else if (node.type === 'industry') {
    edges = panoramaEdges.filter((edge) => edge.source === nodeId && edge.type === 'industry_position')
  } else if (node.type === 'skill') {
    const levelIds = new Set(
      panoramaEdges
        .filter((edge) => edge.target === nodeId && ['understand', 'master', 'proficient'].includes(edge.type))
        .map((edge) => edge.source)
    )
    const positionIds = [...new Set(
      panoramaEdges
        .filter((edge) => edge.type === 'contains_level' && levelIds.has(edge.target))
        .map((edge) => edge.source)
    )]
    return {
      nodes: positionIds.map((id) => cloneNode(nodeMap.get(id))).filter(Boolean),
      edges: [],
      branchNodeIds: positionIds
    }
  }

  const targetIds = new Set(edges.flatMap((edge) => [edge.source, edge.target]).filter((id) => id !== nodeId))
  return {
    nodes: [...targetIds].map((id) => cloneNode(nodeMap.get(id))).filter(Boolean),
    edges: edges.map(cloneEdge),
    branchNodeIds: []
  }
}

export function getPositionCenterGraph(positionId) {
  const position = nodeMap.get(positionId)
  if (!position || position.type !== 'position') return { nodes: [], edges: [] }
  const edges = panoramaEdges.filter((edge) => edge.source === positionId && edge.type === 'contains_level')
  return {
    nodes: [cloneNode(position), ...edges.map((edge) => cloneNode(nodeMap.get(edge.target))).filter(Boolean)],
    edges: edges.map(cloneEdge)
  }
}

export function getViewGraph(viewId) {
  const rules = {
    integrated: {
      nodeTypes: ['position', 'level', 'skill', 'tech_stack'],
      edgeTypes: Object.keys({
        contains_level: true,
        understand: true,
        master: true,
        proficient: true,
        stack_contains: true,
        skill_prerequisite: true,
        related_position: true
      })
    },
    level: {
      nodeTypes: ['position', 'level'],
      edgeTypes: ['contains_level']
    },
    stack: {
      nodeTypes: ['tech_stack', 'skill'],
      edgeTypes: ['stack_contains', 'skill_prerequisite']
    },
    industry: {
      nodeTypes: ['industry', 'position'],
      edgeTypes: ['industry_position', 'related_position']
    }
  }
  const rule = rules[viewId] || rules.integrated
  let nodes = panoramaNodes.filter((node) => rule.nodeTypes.includes(node.type)).map(cloneNode)
  if (viewId === 'level') {
    const positionIds = new Set(nodes.filter((node) => node.type === 'position').map((node) => node.id))
    const levelIds = new Set(
      nodes
        .filter((node) => node.type === 'level' && positionIds.has(node.positionId))
        .map((node) => node.id)
    )
    nodes = nodes.filter((node) =>
      (node.type === 'position' && positionIds.has(node.id))
      || (node.type === 'level' && levelIds.has(node.id))
    )
  }
  if (viewId === 'stack') {
    const stackIds = new Set(nodes.filter((node) => node.type === 'tech_stack').map((node) => node.id))
    const selectedSkillIds = new Set()
    stackIds.forEach((stackId) => {
      panoramaEdges
        .filter((edge) => edge.type === 'stack_contains' && edge.source === stackId)
        .map((edge) => nodeMap.get(edge.target))
        .filter(Boolean)
        .sort((left, right) => (
          (right.importance || 0) - (left.importance || 0)
          || left.name.localeCompare(right.name, 'zh-CN')
        ))
        .slice(0, STACK_SKILL_LIMIT)
        .forEach((skill) => selectedSkillIds.add(skill.id))
    })
    nodes = nodes.filter((node) => node.type === 'tech_stack' || selectedSkillIds.has(node.id))
  }
  const visibleIds = new Set(nodes.map((node) => node.id))
  const edges = panoramaEdges
    .filter((edge) => rule.edgeTypes.includes(edge.type) && visibleIds.has(edge.source) && visibleIds.has(edge.target))
    .map(cloneEdge)
  return { nodes, edges }
}

export function searchGraphNodes(searchText, allowedTypes = null) {
  const query = String(searchText || '').trim().toLowerCase()
  const typeSet = allowedTypes ? new Set(allowedTypes) : null
  return panoramaNodes
    .filter((node) => (!typeSet || typeSet.has(node.type)) && (!query || node.name.toLowerCase().includes(query)))
    .sort((a, b) => {
      const aName = a.name.toLowerCase()
      const bName = b.name.toLowerCase()
      const aMatch = aName === query ? 2 : aName.startsWith(query) ? 1 : 0
      const bMatch = bName === query ? 2 : bName.startsWith(query) ? 1 : 0
      return bMatch - aMatch || b.importance - a.importance || a.name.localeCompare(b.name, 'zh-CN')
    })
    .slice(0, 12)
    .map(cloneNode)
}

export function getFullDataset() {
  return {
    nodes: panoramaNodes.map(cloneNode),
    edges: panoramaEdges.map(cloneEdge),
    source: datasetMeta.source,
    stats: datasetMeta.stats ? { ...datasetMeta.stats } : null,
    meta: { ...datasetMeta.meta }
  }
}
