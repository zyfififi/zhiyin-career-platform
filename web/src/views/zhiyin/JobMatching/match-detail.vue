<template>
  <div class="match-detail">
    <!-- 匹配运算加载 -->
    <div v-if="loading" class="md-loading">
      <div class="md-loading-inner">
        <div class="md-spinner"></div>
        <p class="md-loading-text">正在基于已解析简历与该岗位进行匹配运算...</p>
      </div>
    </div>

    <template v-if="!loading">
      <!-- ===== 顶部 ===== -->
      <div class="md-top">
        <div class="md-top-left">
          <button class="md-back-btn" @click="goBack">← 返回岗位列表</button>
          <div class="md-job-info">
            <h1 class="md-job-name">{{ jobInfo.name }}</h1>
            <div class="md-job-meta">
              <span>{{ jobInfo.company }}</span><span class="md-dot">·</span><span>{{ jobInfo.area }}</span>
              <span class="md-dot">·</span><span>{{ jobInfo.salary }}</span>
              <span class="md-dot">·</span><span>{{ jobInfo.experience }}</span>
              <span class="md-dot">·</span><span>{{ jobInfo.education }}</span>
            </div>
          </div>
        </div>
        <div class="md-top-right">
          <button class="md-btn-outline">
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none"><path d="M7 1V13M1 7H13" stroke="#606266" stroke-width="1.5" stroke-linecap="round"/></svg>
            收藏岗位
          </button>
          <button class="md-btn-orange" @click="reMatch">重新匹配</button>
        </div>
      </div>

      <!-- ===== 模块1：综合匹配度 ===== -->
      <div class="md-section">
        <div class="md-match-overview">
          <!-- 左侧环形总分 -->
          <div class="md-match-left">
            <div class="md-circle-wrap">
              <svg width="130" height="130" viewBox="0 0 150 150">
                <circle cx="75" cy="75" r="62" fill="none" stroke="#F0F0F2" stroke-width="7"/>
                <circle cx="75" cy="75" r="62" fill="none" stroke="#F2A23C" stroke-width="7" :stroke-dasharray="389" :stroke-dashoffset="389 - 389 * overallScore / 100" stroke-linecap="round" transform="rotate(-90 75 75)"/>
                <text x="75" y="62" text-anchor="middle" font-size="30" font-weight="700" fill="#1D1D1F">{{ overallScore }}%</text>
                <text x="75" y="88" text-anchor="middle" font-size="13" fill="#F2A23C" font-weight="600">{{ matchLevel.text }}</text>
              </svg>
            </div>
          </div>

          <!-- 中间描述文本 + 进度条 -->
          <div class="md-match-center">
            <div class="md-match-desc">
              <p>该候选人与该岗位的综合匹配度较高，</p>
              <p>在技能、经验、教育背景等方面高度契合。</p>
            </div>
            <div class="md-progress-area">
              <div class="md-progress-track">
                <div class="md-progress-fill" :style="{ width: overallScore + '%' }"></div>
                <div class="md-progress-dot" :style="{ left: overallScore + '%' }"></div>
              </div>
              <div class="md-progress-labels">
                <span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span>
              </div>
            </div>
          </div>

          <!-- 右侧四项分项卡片 -->
          <div class="md-match-right">
            <div v-for="dim in dims" :key="dim.name" class="md-dim-card">
              <div class="md-dim-value-lg">{{ dim.value }}%</div>
              <div class="md-dim-level" :style="{ color: levelColor(dim.value) }">{{ levelText(dim.value) }}</div>
              <div class="md-dim-icon-wrap">
                <span class="md-dim-icon" :style="{ background: levelBg(dim.value) }">{{ dimIcon(dim.name) }}</span>
              </div>
              <div class="md-dim-label">{{ dim.name }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- ===== 模块2：左右双栏 ===== -->
      <div class="md-section md-dual">
        <div class="md-dual-left">
          <h3 class="md-section-title">能力雷达图</h3>
          <div ref="chartRef" class="md-radar-chart"></div>
          <p class="md-radar-summary">{{ radarSummary }}</p>
        </div>
        <div class="md-dual-right">
          <h3 class="md-section-title">匹配建议</h3>
          <div class="md-sugg-block green">
            <div class="md-sugg-title"><span class="md-sugg-icon" style="background:#E8F5E9;color:#67C23A;">✓</span>优势匹配项</div>
            <ul class="md-sugg-list"><li v-for="(item,i) in suggestions.advantages" :key="i">{{ item }}</li></ul>
          </div>
          <div class="md-sugg-block orange">
            <div class="md-sugg-title"><span class="md-sugg-icon" style="background:#FFF0E0;color:#F2A23C;">⚠</span>待提升项</div>
            <ul class="md-sugg-list"><li v-for="(item,i) in suggestions.improvements" :key="i">{{ item }}</li></ul>
          </div>
          <div class="md-sugg-block blue">
            <div class="md-sugg-title"><span class="md-sugg-icon" style="background:#E8F4FD;color:#409EFF;">ℹ</span>发展建议</div>
            <p class="md-sugg-text">{{ suggestions.advice }}</p>
          </div>
        </div>
      </div>

      <!-- ===== 模块3：岗位要求概览 ===== -->
      <div class="md-section">
        <h3 class="md-section-title">岗位要求概览</h3>
        <div class="md-four-col">
          <div class="md-col"><h4 class="md-col-title">岗位职责</h4><ul class="md-col-list"><li v-for="(d,i) in colData.duties" :key="i">{{ d }}</li></ul></div>
          <div class="md-col"><h4 class="md-col-title">任职要求</h4><ul class="md-col-list"><li v-for="(d,i) in colData.requirements" :key="i">{{ d }}</li></ul></div>
          <div class="md-col"><h4 class="md-col-title">加分项</h4><ul class="md-col-list"><li v-for="(d,i) in colData.bonus" :key="i">{{ d }}</li></ul></div>
          <div class="md-col"><h4 class="md-col-title">薪资福利</h4><ul class="md-col-list"><li v-for="(d,i) in colData.benefits" :key="i">{{ d }}</li></ul></div>
        </div>
      </div>

      <!-- ===== 底部 ===== -->
      <div class="md-footer">
        <span>数据来源于网络公开信息及企业官方信息，仅供参考</span>
        <span>匹配计算时间：{{ calcTime }}</span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { jobList } from '@/utils/mockData'
import * as echarts from 'echarts'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const calcTime = ref('')

// === Load job data ===
const jobId = computed(() => Number(route.query.jobId) || 1)
const jobInfo = computed(() => {
  const found = jobList.find(j => j.id === jobId.value) || { name:'AI Agent工程师', company:'某科技公司', area:'上海市', salary:'30K-45K' }
  return { ...found, experience: found.experience || '3-5年', education: found.education || '本科及以上' }
})

// === Match scores — 根据岗位ID切换不同静态数据 ===
const jobMatchData = {
  1: { score:92, dims:[{ name:'技能匹配',value:95 },{ name:'经验匹配',value:90 },{ name:'教育匹配',value:88 },{ name:'薪资匹配',value:85 }], radarCat:['前端技术','框架掌握','工程化','UI/UX','性能优化','组件设计','协作沟通'], radarCan:[92,88,85,78,82,90,85], radarPos:[95,85,80,75,80,85,80], adv:['前端技术栈全面覆盖岗位需求','项目经验丰富，有平台级产品经验','组件化开发能力突出'], impr:['后端知识储备可加强','系统设计能力可提升'], advice:'建议拓展后端基础知识，学习Node.js和服务端渲染技术，向全栈方向发展。', duties:['负责前端架构设计与核心模块开发','参与前端组件库建设与维护','优化页面性能提升用户体验','与后端协作完成接口联调'], req:['精通Vue3/React，5年以上经验','熟悉TypeScript','有大型项目前端架构经验'], bonus:['有SSR/SSG经验优先','有开源项目贡献','具备全栈能力'], benefits:['薪资25K-35K/月','五险一金','年终奖金2-4个月','弹性工作制'] },
  2: { score:78, dims:[{ name:'技能匹配',value:75 },{ name:'经验匹配',value:80 },{ name:'教育匹配',value:85 },{ name:'薪资匹配',value:72 }], radarCat:['Java基础','Spring生态','数据库','分布式','微服务','DevOps','需求分析'], radarCan:[78,72,85,65,60,55,80], radarPos:[88,90,82,85,80,70,75], adv:['Java基础扎实','数据库经验丰富','教育背景匹配'], impr:['微服务架构经验不足','DevOps技能待提升'], advice:'建议深入学习Spring Cloud微服务体系，补充Docker/K8s容器化部署经验，提升分布式系统设计能力。', duties:['负责后端服务核心模块开发','参与微服务架构设计与实现','编写单元测试和接口文档','配合前端完成接口联调'], req:['精通Java、Spring Boot','熟悉MySQL、Redis','3年以上后端开发经验'], bonus:['有Spring Cloud经验优先','熟悉消息队列','了解容器化技术'], benefits:['薪资30K-45K/月','五险一金','年终奖金','带薪年假'] },
  3: { score:70, dims:[{ name:'技能匹配',value:72 },{ name:'经验匹配',value:68 },{ name:'教育匹配',value:75 },{ name:'薪资匹配',value:65 }], radarCat:['产品思维','用户研究','数据分析','项目管理','商业洞察','沟通协作','文档能力'], radarCan:[80,75,70,65,60,85,82], radarPos:[85,80,78,75,80,85,80], adv:['产品思维清晰','沟通协作能力强','文档能力优秀'], impr:['数据分析深度待提升','商业洞察可加强'], advice:'建议加强数据驱动决策能力，学习SQL和数据分析工具，深入理解业务指标体系和用户增长模型。', duties:['负责产品规划与需求分析','撰写PRD并跟进开发','组织需求评审和产品验收','跟踪产品上线数据'], req:['3年以上产品经验','熟悉数据分析','有B端/C端产品经验'], bonus:['有电商平台经验','了解AI产品','有PMP认证'], benefits:['薪资20K-35K/月','五险一金','股票期权','弹性工作'] },
  4: { score:85, dims:[{ name:'技能匹配',value:88 },{ name:'经验匹配',value:82 },{ name:'教育匹配',value:90 },{ name:'薪资匹配',value:80 }], radarCat:['设计工具','视觉表现','用户研究','交互设计','设计规范','创意能力','沟通协作'], radarCan:[90,88,75,80,85,82,85], radarPos:[88,85,80,85,85,78,82], adv:['设计工具掌握熟练','视觉表现力强','设计规范经验丰富'], impr:['用户研究方法待系统化','交互设计理论可加强'], advice:'建议系统学习用户研究方法论，深入了解交互设计原则，提升从0到1的产品设计能力。', duties:['负责产品UI/UX设计','制定和维护设计规范','与产品经理协作完成原型','参与用户研究与可用性测试'], req:['精通Figma/Sketch','2年以上UI设计经验','有设计规范制定经验'], bonus:['有动效设计能力','熟悉前端基础','有B端产品经验'], benefits:['薪资18K-28K/月','五险一金','带薪年假','设计培训'] },
  5: { score:82, dims:[{ name:'技能匹配',value:85 },{ name:'经验匹配',value:80 },{ name:'教育匹配',value:88 },{ name:'薪资匹配',value:75 }], radarCat:['SQL','Python','统计学','可视化','业务理解','沟通协作','工具使用'], radarCan:[82,78,80,70,75,85,88], radarPos:[88,85,80,75,80,80,85], adv:['SQL掌握熟练','Python基础扎实','工具使用能力强'], impr:['业务理解深度待提升','数据可视化可加强'], advice:'建议深入理解业务场景，学习数据可视化工具（Tableau/PowerBI），提升数据讲故事能力。', duties:['负责数据分析与建模','输出数据分析报告','搭建数据看板和监控体系','为业务决策提供数据支持'], req:['精通SQL、Python','3年以上数据分析经验','熟悉统计学方法'], bonus:['有机器学习经验','熟悉Tableau','有金融行业背景'], benefits:['薪资22K-38K/月','五险一金','年终奖金','定期培训'] }
}
const defaultJobData = { score:80, dims:[{ name:'技能匹配',value:80 },{ name:'经验匹配',value:78 },{ name:'教育匹配',value:82 },{ name:'薪资匹配',value:75 }], radarCat:['专业技能','项目经验','工具掌握','问题解决','沟通协作','学习能力','业务理解'], radarCan:[80,78,82,75,80,85,70], radarPos:[82,80,80,78,75,80,75], adv:['技能覆盖全面','学习能力强','项目经验丰富'], impr:['业务理解深度可加强'], advice:'建议深化行业业务知识，提升在垂直领域的专业深度。', duties:['负责核心功能开发','参与技术方案设计','编写测试用例','代码评审'], req:['本科及以上学历','3年以上相关经验','熟悉主流技术栈'], bonus:['有全栈能力优先','有团队管理经验'], benefits:['薪资面议','五险一金','年终奖'] }
const jd = computed(() => jobMatchData[jobId.value] || defaultJobData)

const overallScore = ref(jd.value.score)
const dims = ref(jd.value.dims.map(d => ({ ...d })))
const matchLevel = computed(() => { const v = overallScore.value; if(v>=85)return {text:'非常匹配',class:'green'}; if(v>=70)return {text:'比较匹配',class:'orange'}; if(v>=60)return {text:'一般匹配',class:'yellow'}; return {text:'匹配度较低',class:'gray'} })
const suggestions = ref({ advantages: jd.value.adv, improvements: jd.value.impr, advice: jd.value.advice })
const radarCategories = jd.value.radarCat
const radarCandidate = jd.value.radarCan
const radarPosition = jd.value.radarPos
const radarSummary = computed(() => { const gaps = radarCategories.map((c,i) => ({name:c,gap:radarPosition[i]-radarCandidate[i]})); const max = gaps.reduce((a,b)=>a.gap>b.gap?a:b); return `候选人在「${max.name}」维度与岗位要求差距最大，建议重点提升。整体能力矩阵与岗位需求匹配度良好。` })
function dimScoreColor(v) { return v >= 80 ? '#67C23A' : v >= 60 ? '#F2A23C' : '#F56C6C' }
function dimTagBg(v) { return v >= 80 ? '#E8F5E9' : v >= 60 ? '#FFF0E0' : '#FFF0F0' }
function dimTagText(v) { return v >= 80 ? '优秀' : v >= 60 ? '良好' : '待提升' }
function levelColor(v) { return v >= 80 ? '#67C23A' : v >= 60 ? '#F2A23C' : '#909399' }
function levelText(v) { return v >= 80 ? '非常匹配' : v >= 60 ? '较为匹配' : '一般匹配' }
function levelBg(v) { return v >= 80 ? '#E8F5E9' : v >= 60 ? '#FFF0E0' : '#F5F5F5' }
function dimIcon(name) {
  const map = { '技能匹配':'⚡', '经验匹配':'📊', '教育匹配':'🎓', '薪资匹配':'💰' }
  return map[name] || '📌'
}
const colData = ref({ duties: jd.value.duties, requirements: jd.value.req, bonus: jd.value.bonus, benefits: jd.value.benefits })

// === Chart ===
const chartRef = ref(null)
let chartInstance = null

function initChart() {
  if (!chartRef.value) return
  if (chartInstance) chartInstance.dispose()
  chartInstance = echarts.init(chartRef.value)
  chartInstance.setOption({
    tooltip: { trigger: 'item' },
    legend: { data: ['候选人能力', '岗位需求'], bottom: 0, textStyle: { fontSize: 12 } },
    radar: {
      indicator: radarCategories.map(n => ({ name: n })),
      center: ['50%', '46%'], radius: '62%',
      axisName: { color: '#606266', fontSize: 11 },
      splitArea: { areaStyle: { color: ['rgba(64,158,255,0.02)', 'rgba(64,158,255,0.04)'] } }
    },
    series: [
      { type: 'radar', name: '候选人能力', data: [{ value: radarCandidate, name: '候选人能力', areaStyle: { color: 'rgba(64,158,255,0.2)' }, lineStyle: { color: '#409EFF', width: 2 }, itemStyle: { color: '#409EFF' } }], symbol: 'circle', symbolSize: 5 },
      { type: 'radar', name: '岗位需求', data: [{ value: radarPosition, name: '岗位需求', areaStyle: { color: 'rgba(242,162,60,0.2)' }, lineStyle: { color: '#F2A23C', width: 2 }, itemStyle: { color: '#F2A23C' } }], symbol: 'circle', symbolSize: 5 }
    ]
  })
}

function handleResize() { if (chartInstance) chartInstance.resize() }

// === Actions ===
function goBack() { router.back() }

function reMatch() {
  loading.value = true
  calcTime.value = new Date().toLocaleString('zh-CN')
  setTimeout(() => {
    loading.value = false
    nextTick(() => initChart())
  }, 800)
}

onMounted(() => {
  calcTime.value = new Date().toLocaleString('zh-CN')
  setTimeout(() => {
    loading.value = false
    nextTick(() => initChart())
  }, 800)
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (chartInstance) { chartInstance.dispose(); chartInstance = null }
})
</script>

<style scoped>
.match-detail { padding:32px; min-height:calc(100vh - 120px); background:#f7f9fc; max-width:1200px; margin:0 auto; }

.md-loading { display:flex; justify-content:center; align-items:center; padding:160px 0; }
.md-loading-inner { display:flex; flex-direction:column; align-items:center; gap:20px; }
.md-spinner { width:40px; height:40px; border:3px solid #F0F0F2; border-top-color:#F2A23C; border-radius:50%; animation:md-spin 0.8s linear infinite; }
@keyframes md-spin { to { transform:rotate(360deg); } }
.md-loading-text { font-size:14px; color:#8E8E93; }

.md-top { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:28px; }
.md-top-left { display:flex; flex-direction:column; gap:8px; }
.md-back-btn { font-size:13px; color:#F2A23C; background:none; border:none; cursor:pointer; font-weight:500; padding:0; }
.md-job-name { font-size:22px; font-weight:700; color:#1D1D1F; margin:0 0 6px; }
.md-job-meta { display:flex; align-items:center; gap:6px; flex-wrap:wrap; font-size:13px; color:#8E8E93; }
.md-dot { color:#D0D5DD; }
.md-top-right { display:flex; gap:8px; align-items:center; flex-shrink:0; margin-top:4px; }
.md-btn-outline { height:38px; padding:0 18px; border:1px solid #D0D5DD; border-radius:8px; background:#fff; color:#606266; font-size:13px; cursor:pointer; display:flex; align-items:center; gap:6px; }
.md-btn-outline:hover { border-color:#FFB86C; color:#F2A23C; }
.md-btn-orange { height:38px; padding:0 22px; background:#F2A23C; border:none; border-radius:8px; color:#fff; font-size:13px; font-weight:500; cursor:pointer; }
.md-btn-orange:hover { background:#E8962E; }

.md-section { background:#fff; border-radius:12px; padding:24px 28px; margin-bottom:20px; border:1px solid #F0F0F2; }
.md-section-title { font-size:16px; font-weight:600; color:#1D1D1F; margin:0 0 16px; }

.md-match-overview { display:flex; gap:24px; align-items:center; }
.md-match-left { flex-shrink:0; display:flex; align-items:center; }
.md-match-center { flex:1; min-width:0; display:flex; flex-direction:column; gap:16px; padding:4px 0; }
.md-match-desc p { font-size:13px; color:#606266; line-height:1.7; margin:0; }
.md-progress-area { width:100%; max-width:400px; }
.md-progress-track { height:6px; background:#F0F0F2; border-radius:3px; position:relative; margin-bottom:6px; }
.md-progress-fill { height:100%; border-radius:3px; background:#F2A23C; transition:width 0.6s; }
.md-progress-dot { position:absolute; top:50%; transform:translate(-50%,-50%); width:14px; height:14px; border-radius:50%; background:#F2A23C; border:2px solid #fff; box-shadow:0 1px 4px rgba(0,0,0,0.15); transition:left 0.6s; }
.md-progress-labels { display:flex; justify-content:space-between; }
.md-progress-labels span { font-size:10px; color:#C0C4CC; }
.md-match-right { flex:1; display:grid; grid-template-columns:1fr 1fr 1fr 1fr; gap:14px; }
.md-dim-card { background:#fff; border:1px solid #F0F0F2; border-radius:12px; padding:20px 14px 16px; display:flex; flex-direction:column; align-items:center; text-align:center; box-shadow:0 1px 4px rgba(0,0,0,0.03); }
.md-dim-value-lg { font-size:30px; font-weight:700; color:#1D1D1F; line-height:1.1; margin-bottom:4px; }
.md-dim-level { font-size:12px; font-weight:600; margin-bottom:14px; }
.md-dim-icon-wrap { margin-bottom:10px; }
.md-dim-icon { width:32px; height:32px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:16px; }
.md-dim-label { font-size:12px; color:#8E8E93; font-weight:500; }
.md-dim-value { font-size:16px; font-weight:700; }
.md-dim-bar-bg { height:6px; border-radius:3px; background:#F0F0F2; overflow:hidden; margin-bottom:8px; }
.md-dim-bar-fill { height:100%; border-radius:3px; transition:width 0.6s; }
.md-dim-tag { font-size:11px; font-weight:500; padding:1px 10px; border-radius:8px; }

.md-dual { display:flex; gap:28px; padding:0; border:none; background:transparent; }
.md-dual-left { flex:1; background:#fff; border-radius:12px; padding:24px 28px; border:1px solid #F0F0F2; }
.md-dual-right { width:340px; flex-shrink:0; background:#fff; border-radius:12px; padding:24px 28px; border:1px solid #F0F0F2; }
.md-radar-chart { width:100%; height:320px; }
.md-radar-summary { font-size:12px; color:#8E8E93; line-height:1.6; margin:12px 0 0; text-align:center; }

.md-sugg-block { border-radius:8px; padding:14px 16px; margin-bottom:12px; }
.md-sugg-block:last-child { margin-bottom:0; }
.md-sugg-block.green { background:#F6FFF6; border:1px solid #E8F5E9; }
.md-sugg-block.orange { background:#FFFAF0; border:1px solid #FFE0B2; }
.md-sugg-block.blue { background:#F6F9FF; border:1px solid #D9ECFF; }
.md-sugg-title { font-size:13px; font-weight:600; color:#1D1D1F; display:flex; align-items:center; gap:8px; margin-bottom:8px; }
.md-sugg-icon { width:20px; height:20px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:700; flex-shrink:0; }
.md-sugg-list { margin:0; padding-left:0; list-style:none; }
.md-sugg-list li { font-size:12px; color:#606266; line-height:1.6; padding:2px 0 2px 16px; position:relative; }
.md-sugg-list li::before { content:''; position:absolute; left:0; top:10px; width:4px; height:4px; border-radius:50%; background:#D0D5DD; }
.md-sugg-text { font-size:12px; color:#606266; line-height:1.7; margin:0; }

.md-four-col { display:grid; grid-template-columns:1fr 1fr 1fr 1fr; gap:16px; }
.md-col { background:#FAFAFC; border-radius:8px; padding:16px; border:1px solid #F0F0F2; }
.md-col-title { font-size:13px; font-weight:600; color:#1D1D1F; margin:0 0 10px; padding-bottom:8px; border-bottom:1px solid #F0F0F2; }
.md-col-list { margin:0; padding-left:0; list-style:none; }
.md-col-list li { font-size:12px; color:#606266; line-height:1.7; padding:3px 0 3px 12px; position:relative; }
.md-col-list li::before { content:''; position:absolute; left:0; top:11px; width:3px; height:3px; border-radius:50%; background:#C0C4CC; }

.md-footer { display:flex; justify-content:space-between; font-size:11px; color:#C0C4CC; padding:8px 0 24px; }
</style>
