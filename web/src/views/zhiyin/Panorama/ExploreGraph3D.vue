<template>
  <div ref="rootRef" class="graph-3d" @contextmenu.prevent>
    <div ref="mountRef" class="graph-3d-mount"></div>
    <div
      v-if="hoveredNode"
      class="node-tooltip"
      :style="{ transform: `translate3d(${tooltipPosition.x}px, ${tooltipPosition.y}px, 0)` }"
    >
      <strong>{{ hoveredNode.name }}</strong>
      <span>{{ entityTypes[hoveredNode.type]?.label }}</span>
    </div>
    <div v-if="webglError" class="webgl-fallback">
      <strong>3D 图谱无法启动</strong>
      <span>{{ webglError }}</span>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const props = defineProps({
  nodes: { type: Array, default: () => [] },
  edges: { type: Array, default: () => [] },
  selectedId: { type: String, default: '' },
  entityTypes: { type: Object, required: true },
  relationTypes: { type: Object, required: true }
})

const emit = defineEmits(['select-node', 'clear', 'zoom-change'])

const rootRef = ref(null)
const mountRef = ref(null)
const hoveredNode = ref(null)
const webglError = ref('')
const prefersReducedMotion = ref(Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches))
const tooltipPosition = reactive({ x: 0, y: 0 })

const TYPE_LAYOUT = {
  industry: { x: 0, radius: 118, depth: 72 },
  position: { x: -180, radius: 126, depth: 76 },
  level: { x: -60, radius: 182, depth: 104 },
  skill: { x: 65, radius: 172, depth: 100 },
  tech_stack: { x: 180, radius: 136, depth: 82 }
}
const TYPE_ORDER = ['industry', 'position', 'level', 'skill', 'tech_stack']
const DEFAULT_CAMERA_TARGET = new THREE.Vector3(0, 0, 0)
const BASE_CAMERA_POSITION = new THREE.Vector3(0, 180, 760)
const DEFAULT_CAMERA_ZOOM_PERCENT = 150
const AUTO_ROTATE_RESUME_DELAY = 1800
let scene = null
let camera = null
let renderer = null
let controls = null
let animationFrame = null
let resizeObserver = null
let nodeGroup = null
let nodeLabelGroup = null
let edgeGroup = null
let selectedRing = null
let pointerStart = null
let cameraTween = null
let lastZoomPercent = 0
let previousNodeIds = new Set()
let autoRotateResumeTimer = null

const raycaster = new THREE.Raycaster()
const pointer = new THREE.Vector2()
const nodeMeshes = []
const nodeMeshById = new Map()
const nodeLabelById = new Map()
const nodePositionById = new Map()
const edgeObjectsById = new Map()
const activeNodeIds = new Set()
const activeEdgeIds = new Set()
const entryTweens = new Map()
const edgeRevealTweens = new Map()

function stableSortNodes(nodes) {
  return [...nodes].sort((a, b) => (b.importance || b.heat || 0) - (a.importance || a.heat || 0) || a.id.localeCompare(b.id))
}

function graphSpreadScale() {
  const progress = THREE.MathUtils.clamp((props.nodes.length - 25) / 75, 0, 1)
  return 1 + progress * 0.72
}

function scaledTypeLayout(type, typeCount) {
  const layout = TYPE_LAYOUT[type]
  const densityBoost = 1 + THREE.MathUtils.clamp((typeCount - 7) / 21, 0, 1) * 0.14
  const scale = Math.min(1.9, graphSpreadScale() * densityBoost)
  return {
    x: layout.x * scale,
    radius: layout.radius * scale,
    depth: layout.depth * scale
  }
}

function fittedCameraPosition() {
  const scale = graphSpreadScale()
  return new THREE.Vector3(
    BASE_CAMERA_POSITION.x,
    BASE_CAMERA_POSITION.y + (scale - 1) * 100,
    BASE_CAMERA_POSITION.z + (scale - 1) * 520
  )
}

function defaultCameraPosition() {
  const offset = fittedCameraPosition().sub(DEFAULT_CAMERA_TARGET)
  return DEFAULT_CAMERA_TARGET.clone().add(offset.multiplyScalar(100 / DEFAULT_CAMERA_ZOOM_PERCENT))
}

function referenceCameraDistance() {
  return fittedCameraPosition().distanceTo(DEFAULT_CAMERA_TARGET)
}

function buildDeterministicPositions() {
  nodePositionById.clear()
  TYPE_ORDER.forEach((type) => {
    const nodes = stableSortNodes(props.nodes.filter((node) => node.type === type))
    const layout = scaledTypeLayout(type, nodes.length)
    const count = Math.max(1, nodes.length)
    const goldenAngle = Math.PI * (3 - Math.sqrt(5))

    nodes.forEach((node, index) => {
      const normalized = (index + 0.5) / count
      const y = (1 - 2 * normalized) * layout.radius
      const radial = Math.sqrt(Math.max(0, 1 - Math.pow(y / layout.radius, 2)))
      const angle = index * goldenAngle
      nodePositionById.set(node.id, new THREE.Vector3(
        layout.x + Math.cos(angle) * radial * layout.depth,
        y,
        Math.sin(angle) * radial * layout.radius
      ))
    })
  })
}

function roundedRect(context, x, y, width, height, radius) {
  const r = Math.min(radius, width / 2, height / 2)
  context.beginPath()
  context.moveTo(x + r, y)
  context.arcTo(x + width, y, x + width, y + height, r)
  context.arcTo(x + width, y + height, x, y + height, r)
  context.arcTo(x, y + height, x, y, r)
  context.arcTo(x, y, x + width, y, r)
  context.closePath()
}

function wrapLabelLines(context, text, maxWidth) {
  const source = String(text || '')
  const segments = typeof Intl.Segmenter === 'function'
    ? [...new Intl.Segmenter('zh-CN', { granularity: 'word' }).segment(source)].map((item) => item.segment)
    : Array.from(source)
  const lines = []
  let currentLine = ''

  const pushSegment = (segment) => {
    const candidate = `${currentLine}${segment}`
    if (!currentLine || context.measureText(candidate).width <= maxWidth) {
      currentLine = candidate
      return
    }
    lines.push(currentLine.trimEnd())
    currentLine = segment.trimStart()
    if (context.measureText(currentLine).width <= maxWidth) return

    let chunk = ''
    Array.from(currentLine).forEach((character) => {
      if (chunk && context.measureText(`${chunk}${character}`).width > maxWidth) {
        lines.push(chunk)
        chunk = character
      } else {
        chunk += character
      }
    })
    currentLine = chunk
  }

  segments.forEach(pushSegment)
  if (currentLine.trim()) lines.push(currentLine.trim())
  return lines.length ? lines : ['']
}

function makeLabelSprite(text, options = {}) {
  const canvas = document.createElement('canvas')
  const context = canvas.getContext('2d')
  const fontWeight = options.fontWeight || 600
  const fontSize = options.fontSize || 25
  const maxTextWidth = options.maxTextWidth || 250
  context.font = `${fontWeight} ${fontSize}px "Microsoft YaHei", sans-serif`
  const lines = wrapLabelLines(context, text, maxTextWidth)
  const lineHeight = options.lineHeight || Math.round(fontSize * 1.22)
  const textWidth = Math.ceil(Math.max(...lines.map((line) => context.measureText(line).width)))
  const width = Math.max(64, Math.min(512, textWidth + 28))
  const height = Math.max(options.height || 0, lines.length * lineHeight + 16, 48)
  canvas.width = width * 2
  canvas.height = height * 2
  context.scale(2, 2)
  context.font = `${fontWeight} ${fontSize}px "Microsoft YaHei", sans-serif`
  context.textAlign = 'center'
  context.textBaseline = 'middle'
  roundedRect(context, 1, 1, width - 2, height - 2, options.radius || 10)
  context.fillStyle = options.background || 'rgba(255,255,255,.92)'
  context.fill()
  if (options.border) {
    context.strokeStyle = options.border
    context.lineWidth = 1
    context.stroke()
  }
  context.fillStyle = options.color || '#253044'
  const firstLineY = height / 2 - (lines.length - 1) * lineHeight / 2
  lines.forEach((line, index) => context.fillText(line, width / 2, firstLineY + index * lineHeight + 1, maxTextWidth))

  const texture = new THREE.CanvasTexture(canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  texture.minFilter = THREE.LinearFilter
  const material = new THREE.SpriteMaterial({ map: texture, transparent: true, depthTest: false, opacity: options.opacity ?? 1 })
  const sprite = new THREE.Sprite(material)
  const scale = options.scale || 0.15
  sprite.scale.set(width * scale, height * scale, 1)
  sprite.renderOrder = options.renderOrder || 8
  return sprite
}

function createNodeGeometry(type) {
  return new THREE.SphereGeometry(nodeRadius(type), 28, 20)
}

function nodeRadius(type) { return { position: 15, level: 12.5, skill: 10, tech_stack: 13.5, industry: 12 }[type] || 12 }

function nodeLabelScale(type) {
  const progress = THREE.MathUtils.clamp((props.nodes.length - 25) / 75, 0, 1)
  return THREE.MathUtils.lerp(type === 'skill' ? 0.27 : 0.29, type === 'skill' ? 0.2 : 0.22, progress)
}

function baseNodeScale() { return new THREE.Vector3(1, 1, 1) }

function setGroupOpacity(group, multiplier) {
  group?.traverse((object) => {
    if (!object.material) return
    const materials = Array.isArray(object.material) ? object.material : [object.material]
    materials.filter(Boolean).forEach((material) => {
      const baseOpacity = object.userData.baseOpacity ?? material.opacity
      object.userData.baseOpacity = baseOpacity
      material.opacity = baseOpacity * multiplier
    })
  })
}

function createNode(node) {
  const config = props.entityTypes[node.type] || props.entityTypes.position
  const material = new THREE.MeshStandardMaterial({
    color: config.color,
    emissive: new THREE.Color(config.color).multiplyScalar(0.05),
    roughness: 0.48,
    metalness: 0.08,
    transparent: true,
    opacity: previousNodeIds.has(node.id) || prefersReducedMotion.value ? 0.97 : 0
  })
  const mesh = new THREE.Mesh(createNodeGeometry(node.type), material)
  const position = nodePositionById.get(node.id) || new THREE.Vector3()
  mesh.position.copy(position)
  const targetScale = baseNodeScale(node.type)
  mesh.scale.copy(targetScale)
  const isEntering = !previousNodeIds.has(node.id) && !prefersReducedMotion.value
  if (isEntering) mesh.scale.multiplyScalar(0.72)
  mesh.userData = {
    nodeId: node.id,
    node,
    baseScale: targetScale,
    targetScale: targetScale.clone(),
    targetOpacity: 0.97
  }
  mesh.renderOrder = 3
  nodeGroup.add(mesh)
  nodeMeshes.push(mesh)
  nodeMeshById.set(node.id, mesh)

  const label = makeLabelSprite(node.name, {
    border: `${config.color}38`,
    maxTextWidth: 250,
    scale: nodeLabelScale(node.type),
    opacity: isEntering ? 0 : 1
  })
  const labelOffset = nodeRadius(node.type) + label.scale.y / 2 + 5
  label.position.copy(position).add(new THREE.Vector3(0, labelOffset, 0))
  label.userData = { nodeId: node.id, targetOpacity: 1 }
  nodeLabelGroup.add(label)
  nodeLabelById.set(node.id, label)
  if (isEntering) {
    entryTweens.set(node.id, {
      mesh,
      label,
      startedAt: performance.now(),
      fromScale: mesh.scale.clone(),
      duration: 420
    })
  }
}

function createEdge(edge) {
  const source = nodePositionById.get(edge.source)
  const target = nodePositionById.get(edge.target)
  if (!source || !target) return
  const config = props.relationTypes[edge.type] || { color: '#64748B', label: edge.label || '' }
  const group = new THREE.Group()
  const direction = target.clone().sub(source)
  const distance = direction.length()
  const normalizedDirection = direction.clone().normalize()
  const lineEnd = target.clone().addScaledVector(normalizedDirection, -13)
  const geometry = new THREE.BufferGeometry().setFromPoints([source, lineEnd])
  const material = new THREE.LineBasicMaterial({ color: config.color, transparent: true, opacity: 0.96, fog: false, depthTest: false, depthWrite: false })
  const line = new THREE.Line(geometry, material)
  line.renderOrder = 6
  group.add(line)

  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(3.2, 3.2, Math.max(8, distance - 26), 8),
    new THREE.MeshBasicMaterial({ color: config.color, transparent: true, opacity: 0.92, fog: false, depthTest: false, depthWrite: false })
  )
  shaft.position.copy(source).lerp(target, 0.5)
  shaft.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), normalizedDirection)
  shaft.renderOrder = 5
  group.add(shaft)

  const arrow = new THREE.Mesh(
    new THREE.ConeGeometry(3.1, 8, 12),
    new THREE.MeshBasicMaterial({ color: config.color, transparent: true, opacity: 0.98, fog: false, depthTest: false, depthWrite: false })
  )
  arrow.position.copy(lineEnd).addScaledVector(normalizedDirection, -2.5)
  arrow.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), normalizedDirection)
  arrow.renderOrder = 7
  group.add(arrow)

  const label = makeLabelSprite(edge.label || config.label, {
    fontSize: 20,
    fontWeight: 600,
    height: 38,
    scale: 0.22,
    background: 'rgba(255,255,255,.95)',
    border: `${config.color}55`,
    renderOrder: 10
  })
  label.position.copy(source).lerp(target, 0.5)
  label.userData = { edgeLabel: true, distance }
  group.add(label)
  group.visible = false
  group.userData = { edgeId: edge.id, label }
  setGroupOpacity(group, 0)
  edgeGroup.add(group)
  edgeObjectsById.set(edge.id, group)
}

function clearObjectGroup(group) {
  if (!group) return
  group.traverse((object) => {
    if (object.geometry) object.geometry.dispose()
    const materials = Array.isArray(object.material) ? object.material : [object.material]
    materials.filter(Boolean).forEach((material) => {
      material.map?.dispose()
      material.dispose()
    })
  })
  group.clear()
}

function resetObjectMaps() {
  nodeMeshes.length = 0
  nodeMeshById.clear()
  nodeLabelById.clear()
  edgeObjectsById.clear()
  entryTweens.clear()
  edgeRevealTweens.clear()
}

function rebuildScene() {
  if (!scene) return
  clearObjectGroup(nodeGroup)
  clearObjectGroup(nodeLabelGroup)
  clearObjectGroup(edgeGroup)
  resetObjectMaps()
  buildDeterministicPositions()
  props.nodes.forEach(createNode)
  props.edges.forEach(createEdge)
  previousNodeIds = new Set(props.nodes.map((node) => node.id))
  if (props.selectedId) activateNode(props.selectedId, false)
  else clearLocalSelection(false)
}

function updateNodeStates() {
  const hasSelection = activeNodeIds.size > 0
  nodeMeshById.forEach((mesh, id) => {
    const isActive = activeNodeIds.has(id)
    const isSelected = id === props.selectedId
    const targetOpacity = hasSelection ? (isActive ? 1 : 0.1) : 0.97
    const targetScale = mesh.userData.baseScale.clone().multiplyScalar(isSelected ? 1.28 : isActive ? 1.08 : 1)
    mesh.userData.targetOpacity = targetOpacity
    mesh.userData.targetScale = targetScale
    if (!entryTweens.has(id)) {
      mesh.material.opacity = targetOpacity
      mesh.scale.copy(targetScale)
    }
    mesh.material.emissiveIntensity = isSelected ? 0.65 : isActive ? 0.24 : 0.08
    const label = nodeLabelById.get(id)
    if (label) {
      label.userData.targetOpacity = hasSelection ? (isActive ? 1 : 0.08) : 1
      if (!entryTweens.has(id)) label.material.opacity = label.userData.targetOpacity
    }
  })
  edgeObjectsById.forEach((group, id) => {
    const active = activeEdgeIds.has(id)
    group.visible = active
    if (active) {
      if (prefersReducedMotion.value) setGroupOpacity(group, 1)
      else if (!group.userData.revealed) {
        group.userData.revealed = true
        group.userData.revealStartedAt = performance.now()
        setGroupOpacity(group, 0)
        edgeRevealTweens.set(id, group)
      }
    } else {
      group.userData.revealed = false
      edgeRevealTweens.delete(id)
      setGroupOpacity(group, 0)
    }
  })

  const selectedMesh = nodeMeshById.get(props.selectedId)
  selectedRing.visible = Boolean(selectedMesh)
  if (selectedMesh) selectedRing.position.copy(selectedMesh.position)
}

function activateNode(id, extend = false) {
  if (!nodeMeshById.has(id)) return
  const shouldExtend = extend && activeNodeIds.has(id)
  if (!shouldExtend) {
    activeNodeIds.clear()
    activeEdgeIds.clear()
  }
  props.edges.forEach((edge) => {
    if (edge.source !== id && edge.target !== id) return
    activeEdgeIds.add(edge.id)
    activeNodeIds.add(edge.source)
    activeNodeIds.add(edge.target)
  })
  activeNodeIds.add(id)
  updateNodeStates()
}

function clearLocalSelection(notify = true) {
  activeNodeIds.clear()
  activeEdgeIds.clear()
  updateNodeStates()
  if (notify) emit('clear')
}

async function refreshSelection(id) {
  if (!id) return
  for (let attempt = 0; attempt < 4; attempt += 1) {
    await nextTick()
    await new Promise((resolve) => window.requestAnimationFrame(resolve))
    if (props.selectedId !== id) return
    if (nodeMeshById.has(id)) activateNode(id, false)
    const hasDirectEdge = props.edges.some((edge) => edge.source === id || edge.target === id)
    const hasRenderedEdge = [...activeEdgeIds].some((edgeId) => edgeObjectsById.has(edgeId))
    if (!hasDirectEdge || hasRenderedEdge) return
  }
}

function updatePointer(event) {
  const rect = renderer.domElement.getBoundingClientRect()
  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1
}

function intersectNode(event) {
  if (!camera || !renderer) return null
  updatePointer(event)
  raycaster.setFromCamera(pointer, camera)
  const intersection = raycaster.intersectObjects(nodeMeshes, false)[0]
  return intersection?.object || null
}

function handlePointerDown(event) {
  if (event.button !== 0) return
  pointerStart = { x: event.clientX, y: event.clientY }
}

function handlePointerUp(event) {
  const start = pointerStart
  pointerStart = null
  if (!start || event.button !== 0 || Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) return
  const mesh = intersectNode(event)
  if (mesh) emit('select-node', mesh.userData.nodeId)
  else clearLocalSelection()
}

function handlePointerMove(event) {
  const mesh = intersectNode(event)
  const nextNode = mesh?.userData.node || null
  if (hoveredNode.value?.id !== nextNode?.id) {
    hoveredNode.value = nextNode
    renderer.domElement.style.cursor = nextNode ? 'pointer' : 'grab'
  }
  if (nextNode) {
    const rect = rootRef.value.getBoundingClientRect()
    tooltipPosition.x = Math.min(rect.width - 150, Math.max(10, event.clientX - rect.left + 14))
    tooltipPosition.y = Math.min(rect.height - 58, Math.max(10, event.clientY - rect.top + 14))
  }
}

function handlePointerLeave() {
  hoveredNode.value = null
  if (renderer) renderer.domElement.style.cursor = 'grab'
}

function emitZoom() {
  if (!camera || !controls) return
  const distance = camera.position.distanceTo(controls.target)
  const percent = Math.round(referenceCameraDistance() / distance * 100)
  if (Math.abs(percent - lastZoomPercent) < 2) return
  lastZoomPercent = percent
  emit('zoom-change', percent)
}

function pauseAutoRotation() {
  window.clearTimeout(autoRotateResumeTimer)
  autoRotateResumeTimer = null
  if (controls) controls.autoRotate = false
}

function scheduleAutoRotation() {
  window.clearTimeout(autoRotateResumeTimer)
  autoRotateResumeTimer = null
  if (!controls || prefersReducedMotion.value) return
  autoRotateResumeTimer = window.setTimeout(() => {
    if (controls) controls.autoRotate = true
    autoRotateResumeTimer = null
  }, AUTO_ROTATE_RESUME_DELAY)
}

function animateCameraTo(position, target, duration = 460) {
  pauseAutoRotation()
  if (prefersReducedMotion.value) {
    camera.position.copy(position)
    controls.target.copy(target)
    cameraTween = null
    controls.update()
    return
  }
  cameraTween = {
    startedAt: performance.now(),
    duration,
    fromPosition: camera.position.clone(),
    fromTarget: controls.target.clone(),
    toPosition: position.clone(),
    toTarget: target.clone()
  }
}

function focusNode(id) {
  const position = nodePositionById.get(id)
  if (!position || !camera || !controls) return
  const direction = camera.position.clone().sub(controls.target).normalize()
  const destination = position.clone().add(direction.multiplyScalar(390))
  animateCameraTo(destination, position)
}

function resetView() {
  if (!camera || !controls) return
  animateCameraTo(defaultCameraPosition(), DEFAULT_CAMERA_TARGET, 520)
}

function fitView() {
  resetView()
}

function zoomBy(delta) {
  if (!camera || !controls) return
  pauseAutoRotation()
  const offset = camera.position.clone().sub(controls.target)
  const factor = delta > 0 ? 0.82 : 1.22
  const distance = THREE.MathUtils.clamp(offset.length() * factor, controls.minDistance, controls.maxDistance)
  camera.position.copy(controls.target).add(offset.normalize().multiplyScalar(distance))
  controls.update()
  emitZoom()
  scheduleAutoRotation()
}

function updateCameraTween(now) {
  if (!cameraTween) return
  const progress = THREE.MathUtils.clamp((now - cameraTween.startedAt) / cameraTween.duration, 0, 1)
  const eased = 1 - Math.pow(1 - progress, 3)
  camera.position.lerpVectors(cameraTween.fromPosition, cameraTween.toPosition, eased)
  controls.target.lerpVectors(cameraTween.fromTarget, cameraTween.toTarget, eased)
  if (progress >= 1) {
    cameraTween = null
    scheduleAutoRotation()
  }
}

function updateEntryTweens(now) {
  entryTweens.forEach((entry, id) => {
    const progress = THREE.MathUtils.clamp((now - entry.startedAt) / entry.duration, 0, 1)
    const eased = 1 - Math.pow(1 - progress, 3)
    const targetScale = entry.mesh.userData.targetScale || entry.mesh.userData.baseScale
    entry.mesh.scale.lerpVectors(entry.fromScale, targetScale, eased)
    entry.mesh.material.opacity = THREE.MathUtils.lerp(0, entry.mesh.userData.targetOpacity ?? 0.97, eased)
    if (entry.label) entry.label.material.opacity = THREE.MathUtils.lerp(0, entry.label.userData.targetOpacity ?? 1, eased)
    if (progress >= 1) {
      entry.mesh.scale.copy(targetScale)
      entry.mesh.material.opacity = entry.mesh.userData.targetOpacity ?? 0.97
      if (entry.label) entry.label.material.opacity = entry.label.userData.targetOpacity ?? 1
      entryTweens.delete(id)
    }
  })
}

function updateEdgeRevealTweens(now) {
  edgeRevealTweens.forEach((group, id) => {
    const progress = THREE.MathUtils.clamp((now - group.userData.revealStartedAt) / 260, 0, 1)
    const eased = 1 - Math.pow(1 - progress, 3)
    setGroupOpacity(group, eased)
    if (progress >= 1) edgeRevealTweens.delete(id)
  })
}

function animate(now = performance.now()) {
  animationFrame = window.requestAnimationFrame(animate)
  updateCameraTween(now)
  updateEntryTweens(now)
  updateEdgeRevealTweens(now)
  controls?.update()
  if (selectedRing?.visible && camera) {
    selectedRing.quaternion.copy(camera.quaternion)
    const pulse = prefersReducedMotion.value ? 1 : 1 + Math.sin(now * 0.004) * 0.08
    selectedRing.scale.setScalar(pulse)
  }
  if (camera && controls) {
    const hideLabels = camera.position.distanceTo(controls.target) > 1120
    edgeObjectsById.forEach((group) => {
      if (group.userData.label) group.userData.label.visible = !hideLabels
    })
  }
  renderer?.render(scene, camera)
}

function resize() {
  if (!mountRef.value || !camera || !renderer) return
  const width = Math.max(1, mountRef.value.clientWidth)
  const height = Math.max(1, mountRef.value.clientHeight)
  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height, false)
}

function initScene() {
  if (!mountRef.value || renderer) return
  try {
    scene = new THREE.Scene()
    scene.fog = new THREE.FogExp2(0xf5f9fc, 0.0005)
    camera = new THREE.PerspectiveCamera(46, 1, 1, 4000)
    camera.position.copy(defaultCameraPosition())

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    renderer.setClearColor(0xf5f9fc, 0)
    renderer.outputColorSpace = THREE.SRGBColorSpace
    renderer.domElement.tabIndex = 0
    renderer.domElement.setAttribute('aria-label', '岗位知识3D图谱')
    renderer.domElement.style.cursor = 'grab'
    mountRef.value.appendChild(renderer.domElement)

    controls = new OrbitControls(camera, renderer.domElement)
    controls.target.copy(DEFAULT_CAMERA_TARGET)
    controls.enableDamping = true
    controls.dampingFactor = 0.075
    controls.autoRotate = !prefersReducedMotion.value
    controls.autoRotateSpeed = 0.45
    controls.enablePan = true
    controls.screenSpacePanning = true
    controls.minDistance = 190
    controls.maxDistance = 1550
    controls.maxPolarAngle = Math.PI * 0.92
    controls.addEventListener('change', emitZoom)
    controls.addEventListener('start', pauseAutoRotation)
    controls.addEventListener('end', scheduleAutoRotation)

    scene.add(new THREE.HemisphereLight(0xffffff, 0xd8e6ec, 1.65))
    const keyLight = new THREE.DirectionalLight(0xffffff, 2.2)
    keyLight.position.set(420, 560, 640)
    scene.add(keyLight)
    const fillLight = new THREE.DirectionalLight(0xbdd7ff, 0.9)
    fillLight.position.set(-420, -180, 260)
    scene.add(fillLight)

    const floor = new THREE.GridHelper(1500, 30, 0xc9d8e2, 0xdfe8ed)
    floor.position.y = -420
    floor.material.transparent = true
    floor.material.opacity = 0.18
    floor.material.depthWrite = false
    scene.add(floor)

    nodeGroup = new THREE.Group()
    nodeLabelGroup = new THREE.Group()
    edgeGroup = new THREE.Group()
    scene.add(edgeGroup, nodeGroup, nodeLabelGroup)

    selectedRing = new THREE.Mesh(
      new THREE.RingGeometry(16, 19, 48),
      new THREE.MeshBasicMaterial({ color: 0x172033, transparent: true, opacity: 0.72, side: THREE.DoubleSide, depthTest: false })
    )
    selectedRing.visible = false
    selectedRing.renderOrder = 12
    scene.add(selectedRing)

    renderer.domElement.addEventListener('pointerdown', handlePointerDown)
    renderer.domElement.addEventListener('pointerup', handlePointerUp)
    renderer.domElement.addEventListener('pointermove', handlePointerMove)
    renderer.domElement.addEventListener('pointerleave', handlePointerLeave)
    resizeObserver = new ResizeObserver(resize)
    resizeObserver.observe(mountRef.value)
    resize()
    rebuildScene()
    controls.update()
    animate()
  } catch (error) {
    webglError.value = error?.message || '当前浏览器未提供可用的 WebGL 环境。'
  }
}

function disposeScene() {
  window.cancelAnimationFrame(animationFrame)
  window.clearTimeout(autoRotateResumeTimer)
  autoRotateResumeTimer = null
  resizeObserver?.disconnect()
  if (renderer?.domElement) {
    renderer.domElement.removeEventListener('pointerdown', handlePointerDown)
    renderer.domElement.removeEventListener('pointerup', handlePointerUp)
    renderer.domElement.removeEventListener('pointermove', handlePointerMove)
    renderer.domElement.removeEventListener('pointerleave', handlePointerLeave)
  }
  controls?.removeEventListener('change', emitZoom)
  controls?.removeEventListener('start', pauseAutoRotation)
  controls?.removeEventListener('end', scheduleAutoRotation)
  controls?.dispose()
  scene?.traverse((object) => {
    object.geometry?.dispose()
    const materials = Array.isArray(object.material) ? object.material : [object.material]
    materials.filter(Boolean).forEach((material) => { material.map?.dispose(); material.dispose() })
  })
  renderer?.dispose()
  renderer?.domElement?.remove()
  renderer = null
  scene = null
  camera = null
  controls = null
}

watch(() => [props.nodes, props.edges], () => {
  rebuildScene()
  if (!props.selectedId) resetView()
}, { deep: true })
watch(() => props.selectedId, (id) => {
  if (!scene) return
  if (!id) {
    clearLocalSelection(false)
    return
  }
  activateNode(id, false)
})

onMounted(async () => { await nextTick(); initScene() })
onBeforeUnmount(disposeScene)

defineExpose({ fitView, focusNode, refreshSelection, resetView, zoomBy })
</script>

<style scoped>
.graph-3d { position: absolute; inset: 0; z-index: 1; overflow: hidden; }
.graph-3d-mount { width: 100%; height: 100%; }
.graph-3d-mount :deep(canvas) { display: block; width: 100%; height: 100%; outline: none; touch-action: none; }
.node-tooltip {
  position: absolute;
  top: 0;
  left: 0;
  z-index: 3;
  min-width: 104px;
  max-width: 180px;
  padding: 7px 9px;
  pointer-events: none;
  border: 1px solid rgba(203, 213, 225, .9);
  border-radius: 5px;
  background: rgba(255, 255, 255, .96);
  box-shadow: 0 5px 14px rgba(15, 23, 42, .08);
}
.node-tooltip strong, .node-tooltip span { display: block; overflow-wrap: anywhere; }
.node-tooltip strong { color: #253044; font-size: 11px; line-height: 1.35; }
.node-tooltip span { margin-top: 2px; color: #8a95a5; font-size: 9px; }
.webgl-fallback {
  position: absolute;
  inset: 0;
  display: grid;
  place-content: center;
  gap: 7px;
  color: #667085;
  background: rgba(247, 250, 252, .95);
  text-align: center;
}
.webgl-fallback strong { color: #344054; font-size: 14px; }
.webgl-fallback span { max-width: 360px; font-size: 11px; }
</style>
