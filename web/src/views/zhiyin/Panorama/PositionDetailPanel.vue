<template>
  <aside class="position-detail-panel" aria-label="岗位详情">
    <header class="position-detail-head">
      <div>
        <span>岗位详情</span>
        <h2>{{ position.name }}</h2>
      </div>
      <button type="button" aria-label="关闭详情" title="关闭详情" @click="emit('close')">
        <X :size="18" />
      </button>
    </header>

    <section class="position-definition">
      <div class="section-heading">
        <strong>岗位画像</strong>
        <span>{{ industryName }}</span>
      </div>
      <div class="position-identity">
        <span class="position-avatar" aria-hidden="true"></span>
        <div>
          <strong>{{ position.shortName || position.name }}</strong>
          <span>{{ industryName }} · {{ levels.length || '多' }} 个成长阶段</span>
        </div>
      </div>
      <h3><i></i>岗位定位</h3>
      <p>{{ introduction }}</p>
      <div class="position-tags">
        <span v-for="tag in profileTags" :key="tag">{{ tag }}</span>
      </div>
      <dl class="position-meta">
        <div><dt>岗位等级</dt><dd>{{ levelText }}</dd></div>
        <div><dt>核心技能</dt><dd>{{ skills.length }} 项</dd></div>
        <div class="importance"><dt>重要度</dt><dd>{{ position.importance || '--' }}</dd></div>
      </dl>
    </section>

    <section class="position-section">
      <div class="section-heading">
        <strong>岗位能力结构</strong>
        <span>{{ abilityBranches.length }} 个方向</span>
      </div>
      <div class="ability-map">
        <div class="ability-root">{{ position.shortName || position.name }}</div>
        <div class="ability-branches">
          <article v-for="branch in abilityBranches" :key="branch.title" :style="{ '--branch-color': branch.color }">
            <strong>{{ branch.title }}</strong>
            <div>
              <span v-for="item in branch.items" :key="item.id">{{ item.name }}</span>
              <span v-if="!branch.items.length">待补充</span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="position-section">
      <div class="section-heading">
        <strong>职业成长路径</strong>
        <span>{{ levels.length || 4 }} 个阶段</span>
      </div>
      <div class="career-path">
        <template v-for="(level, index) in careerLevels" :key="level.id || level.name">
          <article>
            <span>{{ index + 1 }}</span>
            <strong>{{ level.name }}</strong>
            <small>{{ stageDescription(level.stage) }}</small>
          </article>
          <ArrowRight v-if="index < careerLevels.length - 1" :size="15" />
        </template>
      </div>
    </section>

    <section class="position-section">
      <div class="section-heading">
        <strong>技术栈与应用场景</strong>
        <span>{{ techStacks.length || applicationScenes.length }} 个方向</span>
      </div>
      <div class="application-grid">
        <div>
          <h3><i></i>相关技术栈</h3>
          <div class="position-tags blue-tags">
            <span v-for="item in techStacks" :key="item.id">{{ item.name }}</span>
            <span v-if="!techStacks.length">通用工程技术</span>
          </div>
        </div>
        <div>
          <h3><i></i>应用场景</h3>
          <div class="position-tags orange-tags">
            <span v-for="item in applicationScenes" :key="item">{{ item }}</span>
          </div>
        </div>
      </div>
    </section>

    <section v-if="relatedPositions.length" class="position-section related-section">
      <div class="section-heading">
        <strong>关联岗位</strong>
        <span>{{ relatedPositions.length }} 个</span>
      </div>
      <div class="related-list">
        <button v-for="neighbor in relatedPositions.slice(0, 6)" :key="neighbor.id" type="button" @click="emit('select-entity', neighbor.id)">
          <i :style="{ background: entityConfig(neighbor.type).color }"></i>
          <span>{{ neighbor.name }}</span>
          <small>{{ entityConfig(neighbor.type).label }}</small>
        </button>
      </div>
    </section>

    <footer class="position-actions">
      <button v-if="skills.length" type="button" class="primary-action" @click="emit('select-entity', skills[0].id)">
        <Network :size="15" />查看核心技能
      </button>
      <button type="button" @click="emit('close')"><X :size="15" />返回图谱</button>
    </footer>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { ArrowRight, Network, X } from 'lucide-vue-next'
import { getDirectRelations, getNodeById } from './panoramaService'

const props = defineProps({
  position: { type: Object, required: true },
  neighbors: { type: Array, default: () => [] },
  entityConfig: { type: Function, required: true }
})

const emit = defineEmits(['close', 'select-entity'])

const STAGE_ORDER = { junior: 0, middle: 1, senior: 2 }
const STAGE_LABELS = { junior: '初级', middle: '中级', senior: '高级' }
const BRANCH_COLORS = ['#35BFA0', '#4B87F5', '#F59E42']

const levels = computed(() => props.neighbors
  .filter((item) => item.type === 'level')
  .sort((left, right) => (STAGE_ORDER[left.stage] ?? 9) - (STAGE_ORDER[right.stage] ?? 9)))
const levelText = computed(() => levels.value.map((item) => item.stageLabel || STAGE_LABELS[item.stage] || item.name).join(' / ') || '岗位等级体系')
const industryName = computed(() => {
  const directIndustry = props.neighbors.find((item) => item.type === 'industry')
  return directIndustry?.name || getNodeById(props.position.industryId)?.name || '行业应用'
})

const levelSkillMap = computed(() => {
  const result = new Map()
  levels.value.forEach((level) => {
    result.set(level.id, getDirectRelations(level.id).nodes.filter((item) => item.type === 'skill'))
  })
  return result
})
const skills = computed(() => {
  const seen = new Set()
  return [...levelSkillMap.value.values()].flat().filter((item) => {
    if (seen.has(item.id)) return false
    seen.add(item.id)
    return true
  }).sort((left, right) => (right.importance || 0) - (left.importance || 0) || left.name.localeCompare(right.name, 'zh-CN'))
})
const techStacks = computed(() => {
  const seen = new Set()
  return skills.value.flatMap((skill) => {
    const stack = skill.stackId ? getNodeById(skill.stackId) : null
    return stack ? [stack] : getDirectRelations(skill.id).nodes.filter((item) => item.type === 'tech_stack')
  }).filter((item) => {
    if (seen.has(item.id)) return false
    seen.add(item.id)
    return true
  }).slice(0, 5)
})
const relatedPositions = computed(() => props.neighbors.filter((item) => item.type === 'position'))
const applicationScenes = computed(() => [...new Set([
  industryName.value,
  /数据|分析|机器/.test(props.position.name) ? '数据智能' : null,
  /AI|智能|模型|算法/.test(props.position.name) ? '人工智能应用' : null,
  /前端|Java|后端|软件|开发/.test(props.position.name) ? '企业软件研发' : null,
  '平台与业务交付'
].filter(Boolean))].slice(0, 4))
const profileTags = computed(() => [...new Set([
  '专业交付',
  industryName.value,
  techStacks.value[0]?.name?.replace(/技术栈$/, ''),
  '协作推进'
].filter(Boolean))].slice(0, 4))
const introduction = computed(() => props.position.definition
  || `${props.position.name}负责围绕${industryName.value}的业务目标完成专业方案设计、工程交付与持续优化，连接岗位等级要求、核心技能和实际应用场景。`)
const abilityBranches = computed(() => [
  { title: '基础能力', items: skills.value.slice(0, 3) },
  { title: '核心实践', items: skills.value.slice(3, 6) },
  { title: '场景应用', items: skills.value.slice(6, 9) }
].map((item, index) => ({ ...item, color: BRANCH_COLORS[index] })))
const careerLevels = computed(() => levels.value.length
  ? levels.value
  : [
      { id: `${props.position.id}-junior`, name: `初级${props.position.shortName || props.position.name}`, stage: 'junior' },
      { id: `${props.position.id}-middle`, name: `中级${props.position.shortName || props.position.name}`, stage: 'middle' },
      { id: `${props.position.id}-senior`, name: `高级${props.position.shortName || props.position.name}`, stage: 'senior' }
    ])

function stageDescription(stage) {
  return { junior: '基础执行', middle: '独立交付', senior: '技术引领' }[stage] || '能力进阶'
}
</script>

<style scoped>
.position-detail-panel { position: absolute; inset: 0 0 0 auto; z-index: 9; width: 520px; overflow-y: auto; padding: 22px 26px 18px; border-left: 1px solid var(--gray-200); color: var(--gray-1000); background: rgba(255,255,255,.99); box-shadow: -6px 0 18px rgba(15,23,42,.06); }
.position-detail-head, .section-heading, .position-meta, .position-identity { display: flex; }
.position-detail-head { align-items: flex-start; justify-content: space-between; gap: 16px; }
.position-detail-head > div > span { display: block; margin-bottom: 5px; color: var(--gray-500); font-size: 12px; }
.position-detail-head h2 { margin: 0; color: var(--gray-900); font-size: 25px; line-height: 1.25; overflow-wrap: anywhere; }
.position-detail-head > button { width: 32px; height: 32px; display: grid; place-items: center; flex: 0 0 auto; border: 1px solid var(--gray-200); border-radius: 50%; color: var(--gray-600); background: #fff; cursor: pointer; }
.position-detail-head > button:hover { border-color: var(--main-300); color: var(--main-700); background: var(--main-30); }
.position-definition { margin-top: 18px; padding: 17px 18px 15px; border: 1px solid var(--gray-150); border-radius: 7px; box-shadow: 0 3px 12px rgba(15,23,42,.05); }
.section-heading { align-items: baseline; justify-content: space-between; gap: 10px; margin-bottom: 12px; }
.section-heading strong { color: var(--gray-900); font-size: 14px; }
.section-heading > span { color: var(--gray-500); font-size: 10px; }
.position-identity { align-items: center; gap: 12px; margin: 3px 0 15px; }
.position-avatar { width: 42px; height: 42px; display: grid; place-items: center; flex: 0 0 auto; border-radius: 50%; color: #fff; background: #F56C2D; }
.position-identity strong, .position-identity span { display: block; overflow-wrap: anywhere; }
.position-identity strong { color: var(--gray-900); font-size: 14px; }
.position-identity span { margin-top: 4px; color: var(--gray-500); font-size: 11px; }
.position-definition h3, .application-grid h3 { display: flex; align-items: center; gap: 7px; margin: 10px 0 6px; color: var(--gray-800); font-size: 12px; }
.position-definition h3 i, .application-grid h3 i { width: 6px; height: 6px; border-radius: 50%; background: var(--main-400); }
.position-definition p { margin: 0; color: var(--gray-600); font-size: 11px; line-height: 1.75; }
.position-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.position-tags span { padding: 5px 9px; border-radius: 12px; color: var(--main-700); background: var(--main-40); font-size: 10px; }
.position-tags.blue-tags span { color: #1D4ED8; background: #EFF6FF; }
.position-tags.orange-tags span { color: #C2410C; background: #FFF7ED; }
.position-meta { gap: 12px; margin: 15px 0 0; padding-top: 13px; border-top: 1px solid var(--gray-150); }
.position-meta div { min-width: 0; flex: 1; }
.position-meta dt { color: var(--gray-500); font-size: 10px; }
.position-meta dd { margin: 5px 0 0; color: var(--gray-800); font-size: 10px; line-height: 1.4; overflow-wrap: anywhere; }
.position-meta .importance dd { color: #F59E0B; font-size: 14px; font-weight: 700; }
.position-section { margin-top: 22px; }
.ability-map { position: relative; padding-top: 46px; }
.ability-root { position: absolute; top: 0; left: 50%; z-index: 2; max-width: 180px; padding: 7px 14px; transform: translateX(-50%); border: 2px solid #F56C2D; border-radius: 6px; color: #C2410C; background: #fff; font-size: 11px; font-weight: 700; text-align: center; overflow-wrap: anywhere; }
.ability-root::after { content: ''; position: absolute; top: 100%; left: 50%; width: 1px; height: 17px; background: var(--gray-300); }
.ability-branches { position: relative; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 9px; }
.ability-branches::before { content: ''; position: absolute; top: -12px; left: 16.6%; right: 16.6%; height: 1px; background: var(--gray-300); }
.ability-branches article { position: relative; min-width: 0; padding: 11px 8px 9px; border-radius: 6px; background: color-mix(in srgb, var(--branch-color) 8%, white); }
.ability-branches article::before { content: ''; position: absolute; bottom: 100%; left: 50%; width: 1px; height: 12px; background: var(--branch-color); }
.ability-branches article > strong { display: block; color: var(--branch-color); font-size: 10px; text-align: center; }
.ability-branches article > div { display: flex; flex-wrap: wrap; justify-content: center; gap: 4px; margin-top: 8px; }
.ability-branches article span { padding: 3px 5px; border-radius: 4px; color: var(--gray-700); background: rgba(255,255,255,.86); font-size: 9px; line-height: 1.2; }
.career-path { display: flex; align-items: center; gap: 4px; overflow-x: auto; padding-bottom: 4px; }
.career-path article { min-width: 86px; min-height: 68px; display: grid; align-content: center; justify-items: center; gap: 4px; flex: 1 0 86px; padding: 8px 6px; border: 1px solid var(--gray-150); border-radius: 6px; background: var(--gray-25); text-align: center; }
.career-path article > span { width: 20px; height: 20px; display: grid; place-items: center; border-radius: 50%; color: #fff; background: var(--main-500); font-size: 9px; font-weight: 700; }
.career-path strong { color: var(--gray-800); font-size: 10px; }
.career-path small { color: var(--gray-500); font-size: 9px; }
.career-path > svg { flex: 0 0 auto; color: var(--gray-400); }
.application-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.application-grid > div { min-width: 0; padding: 10px; border: 1px solid var(--gray-150); border-radius: 7px; }
.application-grid .position-tags { min-height: 28px; }
.related-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
.related-list button { min-width: 0; display: grid; grid-template-columns: 7px minmax(0, 1fr) auto; align-items: center; gap: 7px; padding: 8px 9px; border: 1px solid var(--gray-150); border-radius: 5px; color: var(--gray-800); background: #fff; cursor: pointer; text-align: left; }
.related-list button:hover { border-color: var(--main-300); background: var(--main-30); }
.related-list i { width: 7px; height: 7px; border-radius: 50%; }
.related-list span { overflow: hidden; font-size: 10px; text-overflow: ellipsis; white-space: nowrap; }
.related-list small { color: var(--gray-500); font-size: 9px; }
.position-actions { position: sticky; bottom: -18px; display: flex; gap: 9px; margin: 22px -26px -18px; padding: 12px 26px 16px; border-top: 1px solid var(--gray-150); background: rgba(255,255,255,.98); }
.position-actions button { min-width: 0; height: 34px; display: inline-flex; align-items: center; justify-content: center; gap: 6px; flex: 1; border: 1px solid var(--gray-200); border-radius: 5px; color: var(--gray-700); background: #fff; font-size: 11px; cursor: pointer; }
.position-actions .primary-action { border-color: var(--main-600); color: #fff; background: var(--main-600); }
.position-actions button:hover { filter: brightness(.97); }
@media (max-width: 900px) { .position-detail-panel { width: 100%; } }
</style>
