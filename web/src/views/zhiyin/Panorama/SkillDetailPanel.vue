<template>
  <aside class="skill-detail-panel" aria-label="技能详情">
    <header class="skill-detail-head">
      <div>
        <span>技能详情</span>
        <h2>{{ skill.name }}</h2>
      </div>
      <button type="button" aria-label="关闭详情" title="关闭详情" @click="emit('close')">
        <X :size="18" />
      </button>
    </header>

    <section class="skill-definition">
      <div class="section-heading">
        <strong>技术定义</strong>
        <span>{{ profile.category }}</span>
      </div>
      <h3><i></i>技术简介</h3>
      <p>{{ introduction }}</p>
      <h3><i></i>技术标签</h3>
      <div class="skill-tags">
        <span v-for="tag in profile.tags" :key="tag">{{ tag }}</span>
      </div>
    </section>

    <section class="skill-section ability-section">
      <div class="section-heading">
        <strong>技能能力分解</strong>
        <span>{{ abilityBranches.length }} 个方向</span>
      </div>
      <div class="ability-map">
        <div class="ability-root">{{ skill.name }}</div>
        <div class="ability-branches">
          <article v-for="branch in abilityBranches" :key="branch.title" :style="{ '--branch-color': branch.color }">
            <strong>{{ branch.title }}</strong>
            <div>
              <span v-for="item in branch.items" :key="item">{{ item }}</span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="skill-section application-section">
      <div class="section-heading">
        <strong>应用方向</strong>
        <span>{{ selectedPositions.length || applicationDirections.length }} 个方向</span>
      </div>
      <div class="application-content">
        <div class="application-list">
          <div v-for="item in applicationDirections" :key="item.name">
            <span class="application-icon" :style="{ color: item.color, background: `${item.color}18` }"><Target :size="13" /></span>
            <span>{{ item.name }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="skill-section learning-section">
      <div class="section-heading">
        <strong>学习路径推荐</strong>
        <span>{{ learningPath.length }} 个阶段</span>
      </div>
      <div class="learning-path">
        <template v-for="(step, index) in learningPath" :key="step.title">
          <article>
            <span>{{ index + 1 }}</span>
            <strong>{{ step.title }}</strong>
            <small>{{ step.duration }}</small>
          </article>
          <ArrowRight v-if="index < learningPath.length - 1" :size="15" />
        </template>
      </div>
    </section>

    <section v-if="neighbors.length" class="skill-section related-section">
      <div class="section-heading">
        <strong>关联实体</strong>
        <span>{{ neighbors.length }} 个</span>
      </div>
      <div class="related-list">
        <button v-for="neighbor in neighbors.slice(0, 8)" :key="neighbor.id" type="button" @click="emit('select-entity', neighbor.id)">
          <i :style="{ background: entityConfig(neighbor.type).color }"></i>
          <span>{{ neighbor.name }}</span>
          <small>{{ entityConfig(neighbor.type).label }}</small>
        </button>
      </div>
    </section>

    <footer class="skill-actions">
      <button v-if="neighbors.length" type="button" class="primary-action" @click="emit('select-entity', neighbors[0].id)">
        <Network :size="15" />查看技能关系
      </button>
      <button type="button" @click="emit('close')"><X :size="15" />返回图谱</button>
    </footer>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { ArrowRight, Network, Target, X } from 'lucide-vue-next'

const props = defineProps({
  skill: { type: Object, required: true },
  neighbors: { type: Array, default: () => [] },
  relations: { type: Array, default: () => [] },
  entityConfig: { type: Function, required: true }
})

const emit = defineEmits(['close', 'select-entity'])

const PROFILE_LIBRARY = [
  {
    match: /Python|Java|JavaScript|Vue|React|开发|接口|编程|代码|微服务|分布式/,
    category: '软件研发',
    tags: ['工程开发', '系统设计', '质量保障', '开发效率'],
    domains: ['软件工程', '企业应用'],
    resources: ['官方文档', '开发框架', '实践项目'],
    abilities: [['基础语法', '工程规范', '调试工具'], ['组件设计', '接口开发', '测试验证'], ['性能优化', '架构实践', '持续交付']],
    applications: ['业务系统', '平台研发', '工程效能', '技术服务'],
    path: ['基础入门', '核心开发', '工程实践', '架构进阶']
  },
  {
    match: /数据|SQL|建模|统计|分析|指标|仓库|风控|特征/,
    category: '数据智能',
    tags: ['数据处理', '分析建模', '指标洞察', '业务决策'],
    domains: ['数据科学', '商业分析'],
    resources: ['数据集', '分析工具', '案例项目'],
    abilities: [['数据理解', '数据清洗', '质量校验'], ['指标构建', '统计分析', '模型评估'], ['洞察表达', '业务解释', '决策支持']],
    applications: ['经营分析', '用户洞察', '风险管理', '智能决策'],
    path: ['数据基础', '分析方法', '场景实训', '综合建模']
  },
  {
    match: /模型|学习|智能|Agent|大模型|提示词|视觉|识别|自然语言|推荐|搜索|知识|向量/,
    category: '人工智能',
    tags: ['算法基础', '模型应用', '智能开发', '工程实践'],
    domains: ['人工智能', '算法工程'],
    resources: ['论文资料', '模型工具', '开放数据集'],
    abilities: [['理论基础', '数据准备', '特征表达'], ['模型构建', '训练调优', '结果验证'], ['服务部署', '场景集成', '持续迭代']],
    applications: ['智能应用', '内容理解', '预测决策', '自动化服务'],
    path: ['理论基础', '模型实践', '工程部署', '应用创新']
  },
  {
    match: /云|容器|运维|部署|监控|日志|平台|网络|安全|协议|设备|边缘/,
    category: '基础设施',
    tags: ['平台建设', '可靠性', '自动化', '安全治理'],
    domains: ['云计算', '系统运维'],
    resources: ['平台文档', '实验环境', '运维案例'],
    abilities: [['系统基础', '环境配置', '资源管理'], ['自动化交付', '监控诊断', '容量治理'], ['稳定性设计', '安全防护', '应急响应']],
    applications: ['云平台', '生产运维', '系统保障', '基础设施'],
    path: ['系统基础', '平台操作', '生产实践', '可靠性进阶']
  },
  {
    match: /产品|需求|项目|协同|研究|管理|写作|服务设计/,
    category: '业务协同',
    tags: ['需求洞察', '方案设计', '组织协同', '价值交付'],
    domains: ['产品管理', '组织协作'],
    resources: ['方法指南', '行业案例', '协作模板'],
    abilities: [['问题识别', '需求分析', '目标拆解'], ['方案设计', '项目推进', '资源协调'], ['效果复盘', '价值评估', '持续优化']],
    applications: ['产品规划', '项目交付', '团队协作', '业务创新'],
    path: ['方法入门', '场景分析', '项目实践', '体系建设']
  }
]

const FALLBACK_PROFILE = {
  category: '专业技能',
  tags: ['基础认知', '专业实践', '场景应用', '持续提升'],
  domains: ['专业能力', '行业实践'],
  resources: ['专业文档', '工具平台', '实践案例'],
  abilities: [['概念基础', '常用工具', '规范方法'], ['任务实践', '问题分析', '质量验证'], ['场景应用', '综合交付', '能力进阶']],
  applications: ['业务实践', '专业服务', '能力建设', '协同交付'],
  path: ['基础认知', '核心方法', '场景实践', '综合进阶']
}

function hashName(value) {
  return [...value].reduce((hash, character) => (hash * 31 + character.charCodeAt(0)) >>> 0, 2166136261)
}

function rotate(items, offset) {
  if (!items.length) return []
  const index = offset % items.length
  return [...items.slice(index), ...items.slice(0, index)]
}

const skillSeed = computed(() => hashName(`${props.skill.id}:${props.skill.name}`))
const profile = computed(() => PROFILE_LIBRARY.find((item) => item.match.test(props.skill.name)) || FALLBACK_PROFILE)
const selectedPositions = computed(() => props.neighbors.filter((item) => ['position', 'level'].includes(item.type)).map((item) => item.name))
const dependencyNames = computed(() => props.neighbors.filter((item) => item.type === 'skill').map((item) => item.name))
const introduction = computed(() => props.skill.definition || `${props.skill.name}是${profile.value.category}领域的重要能力，围绕${profile.value.tags.slice(0, 2).join('、')}形成可落地的知识与实践体系，适用于学习规划和项目交付。`)

const BRANCH_COLORS = ['#4B87F5', '#F59E42', '#43BFA9']
const abilityBranches = computed(() => profile.value.abilities.map((items, index) => ({
  title: ['基础能力', '核心实践', '场景应用'][index],
  color: BRANCH_COLORS[index],
  items: index === 0 && dependencyNames.value.length
    ? [...new Set([dependencyNames.value[0], ...items])].slice(0, 3)
    : items
})))

const APPLICATION_COLORS = ['#FF8A3D', '#35BFC7', '#7B70E8', '#4B87F5']
const applicationDirections = computed(() => [...new Set([
  ...selectedPositions.value,
  ...rotate(profile.value.applications, skillSeed.value)
])].slice(0, 4).map((name, index) => ({ name, color: APPLICATION_COLORS[index] })))

const learningPath = computed(() => rotate(profile.value.path, skillSeed.value).map((title, index) => ({
  title: index === 1 && dependencyNames.value[0] ? dependencyNames.value[0] : title,
  duration: ['1-2周', '2-4周', '1-2个月', '2-3个月'][index]
})))
</script>

<style scoped>
.skill-detail-panel {
  position: absolute;
  inset: 0 0 0 auto;
  z-index: 9;
  width: 520px;
  overflow-y: auto;
  padding: 22px 26px 18px;
  border-left: 1px solid var(--gray-200);
  color: var(--gray-1000);
  background: rgba(255, 255, 255, .99);
  box-shadow: -6px 0 18px rgba(15, 23, 42, .06);
}
.skill-detail-head, .section-heading, .application-content, .skill-actions { display: flex; }
.skill-detail-head { align-items: flex-start; justify-content: space-between; gap: 16px; }
.skill-detail-head span { display: block; margin-bottom: 5px; color: var(--gray-500); font-size: 12px; }
.skill-detail-head h2 { margin: 0; color: var(--gray-900); font-size: 25px; line-height: 1.25; overflow-wrap: anywhere; }
.skill-detail-head > button { width: 32px; height: 32px; display: grid; place-items: center; flex: 0 0 auto; border: 1px solid var(--gray-200); border-radius: 50%; color: var(--gray-600); background: #fff; cursor: pointer; }
.skill-detail-head > button:hover { border-color: var(--main-300); color: var(--main-700); background: var(--main-30); }
.skill-definition { margin-top: 18px; padding: 17px 18px 15px; border: 1px solid var(--gray-150); border-radius: 7px; box-shadow: 0 3px 12px rgba(15, 23, 42, .05); }
.section-heading { align-items: baseline; justify-content: space-between; gap: 10px; margin-bottom: 12px; }
.section-heading strong { color: var(--gray-900); font-size: 14px; }
.section-heading span { color: var(--gray-500); font-size: 10px; }
.skill-definition h3 { display: flex; align-items: center; gap: 7px; margin: 10px 0 6px; color: var(--gray-800); font-size: 12px; }
.skill-definition h3 i { width: 6px; height: 6px; border-radius: 50%; background: var(--main-400); }
.skill-definition p { margin: 0; color: var(--gray-600); font-size: 11px; line-height: 1.75; }
.skill-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.skill-tags span { padding: 5px 9px; border-radius: 12px; color: var(--main-700); background: var(--main-40); font-size: 10px; }
.skill-section { margin-top: 22px; }
.ability-map { position: relative; padding-top: 46px; }
.ability-root { position: absolute; top: 0; left: 50%; z-index: 2; max-width: 180px; padding: 7px 14px; transform: translateX(-50%); border: 2px solid var(--main-500); border-radius: 6px; color: var(--main-800); background: #fff; font-size: 11px; font-weight: 700; text-align: center; overflow-wrap: anywhere; }
.ability-root::after { content: ''; position: absolute; top: 100%; left: 50%; width: 1px; height: 17px; background: var(--gray-300); }
.ability-branches { position: relative; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 9px; }
.ability-branches::before { content: ''; position: absolute; top: -12px; left: 16.6%; right: 16.6%; height: 1px; background: var(--gray-300); }
.ability-branches article { position: relative; min-width: 0; padding: 11px 8px 9px; border-radius: 6px; background: color-mix(in srgb, var(--branch-color) 8%, white); }
.ability-branches article::before { content: ''; position: absolute; bottom: 100%; left: 50%; width: 1px; height: 12px; background: var(--branch-color); }
.ability-branches article > strong { display: block; color: var(--branch-color); font-size: 10px; text-align: center; }
.ability-branches article > div { display: flex; flex-wrap: wrap; justify-content: center; gap: 4px; margin-top: 8px; }
.ability-branches article span { padding: 3px 5px; border-radius: 4px; color: var(--gray-700); background: rgba(255,255,255,.86); font-size: 9px; line-height: 1.2; }
.application-content { align-items: stretch; gap: 12px; }
.application-list { min-width: 0; flex: 1; }
.application-list { display: grid; align-content: center; gap: 7px; }
.application-list > div { display: grid; grid-template-columns: 22px minmax(0, 1fr); align-items: center; gap: 7px; color: var(--gray-700); font-size: 10px; }
.application-icon { width: 21px; height: 21px; display: grid; place-items: center; border-radius: 50%; }
.learning-path { display: flex; align-items: center; gap: 4px; overflow-x: auto; padding-bottom: 4px; }
.learning-path article { min-width: 86px; min-height: 68px; display: grid; align-content: center; justify-items: center; gap: 4px; flex: 1 0 86px; padding: 8px 6px; border: 1px solid var(--gray-150); border-radius: 6px; background: var(--gray-25); text-align: center; }
.learning-path article > span { width: 20px; height: 20px; display: grid; place-items: center; border-radius: 50%; color: #fff; background: var(--main-500); font-size: 9px; font-weight: 700; }
.learning-path strong { color: var(--gray-800); font-size: 10px; }
.learning-path small { color: var(--gray-500); font-size: 9px; }
.learning-path > svg { flex: 0 0 auto; color: var(--gray-400); }
.related-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
.related-list button { min-width: 0; display: grid; grid-template-columns: 7px minmax(0, 1fr) auto; align-items: center; gap: 7px; padding: 8px 9px; border: 1px solid var(--gray-150); border-radius: 5px; color: var(--gray-800); background: #fff; cursor: pointer; text-align: left; }
.related-list button:hover { border-color: var(--main-300); background: var(--main-30); }
.related-list i { width: 7px; height: 7px; border-radius: 50%; }
.related-list span { overflow: hidden; font-size: 10px; text-overflow: ellipsis; white-space: nowrap; }
.related-list small { color: var(--gray-500); font-size: 9px; }
.skill-actions { position: sticky; bottom: -18px; gap: 9px; margin: 22px -26px -18px; padding: 12px 26px 16px; border-top: 1px solid var(--gray-150); background: rgba(255,255,255,.98); }
.skill-actions button { min-width: 0; height: 34px; display: inline-flex; align-items: center; justify-content: center; gap: 6px; flex: 1; border: 1px solid var(--gray-200); border-radius: 5px; color: var(--gray-700); background: #fff; font-size: 11px; cursor: pointer; }
.skill-actions .primary-action { border-color: var(--main-600); color: #fff; background: var(--main-600); }
.skill-actions button:hover { filter: brightness(.97); }
@media (max-width: 900px) {
  .skill-detail-panel { width: 100%; }
}
</style>
