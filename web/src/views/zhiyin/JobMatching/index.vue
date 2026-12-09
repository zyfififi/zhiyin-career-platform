<template>
  <main class="matching-page">


    <section v-if="view === 'search'" class="search-shell">
      <el-select v-if="!isHR" v-model="selectedResumeId" class="resume-select" placeholder="选择候选人简历" filterable @change="onResumeChange">
        <el-option v-for="resume in resumeOptions" :key="resume.resumeId" :label="resume.name || resume.resumeId" :value="resume.resumeId" />
      </el-select>
      <div class="mode-tabs">
        <button :class="{ active: searchMode === 'normal' }" @click="switchMode('normal')">普通搜索</button>
        <button :class="{ active: searchMode === 'advanced' }" @click="switchMode('advanced')">高级检索</button>
      </div>

      <template v-if="searchMode === 'normal'">
        <div class="hero-search">
          <div class="hero-mark"><Search :size="26" /></div>
          <h2>智能岗位检索</h2>
          <p>精准匹配您的职业需求，发现理想工作机会</p>
          <div class="hero-search-bar">
            <el-input v-model="positionKeyword" clearable placeholder="搜索归一化岗位、技能或行业" @keyup.enter="searchPositions">
              <template #prefix><Search :size="18" /></template>
            </el-input>
            <el-button type="warning" :loading="loading" @click="searchPositions"><Search :size="17" />搜索</el-button>
          </div>
          <div class="hot-searches">
            <span>热门搜索：</span>
            <button v-for="item in hotPositions" :key="item.id" @click="quickSearch(item.name)">{{ item.name }}</button>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="advanced-hero">
          <div><h2>高级检索</h2><p>快速定位理想岗位，发现更多职业机会</p></div>
          <Search :size="88" />
        </div>
        <div class="advanced-form">
          <div class="form-heading"><span></span><h3>岗位条件</h3><p>填写越详细，匹配结果越精准</p></div>
          <label class="condition-row">
            <MapPin :size="23" />
            <strong>地区</strong>
            <el-select v-model="advancedFilters.areas" multiple collapse-tags collapse-tags-tooltip clearable placeholder="请选择地区（可多选）">
              <el-option v-for="area in areaOptions" :key="area" :label="area" :value="area" />
            </el-select>
          </label>
          <label class="condition-row">
            <TrendingUp :size="23" />
            <strong>级别</strong>
            <el-select v-model="advancedFilters.level" clearable placeholder="请选择级别">
              <el-option v-for="level in levelOptions" :key="level" :label="level" :value="level" />
            </el-select>
          </label>
          <label class="condition-row">
            <BriefcaseBusiness :size="23" />
            <strong>岗位名称</strong>
            <el-input v-model="advancedFilters.keyword" clearable placeholder="请输入岗位名称关键词，如：Java开发工程师" @keyup.enter="searchAdvancedJobs" />
          </label>
          <label class="condition-row">
            <GraduationCap :size="23" />
            <strong>学历要求</strong>
            <el-select v-model="advancedFilters.degree" clearable placeholder="请选择学历要求">
              <el-option v-for="degree in degreeOptions" :key="degree" :label="degree" :value="degree" />
            </el-select>
          </label>
          <div class="form-actions">
            <el-button type="warning" :loading="loading" @click="searchAdvancedJobs"><Search :size="17" />开始检索</el-button>
            <el-button @click="resetAdvanced"><RotateCcw :size="17" />重置条件</el-button>
          </div>
        </div>
      </template>
    </section>

    <section v-else-if="view === 'positions'" class="workspace">
      <div class="toolbar">
        <el-button text @click="view = 'search'"><ArrowLeft :size="17" />返回搜索</el-button>
        <el-input v-model="positionKeyword" clearable placeholder="搜索归一化岗位、技能或行业" @keyup.enter="searchPositions"><template #prefix><Search :size="17" /></template></el-input>
        <el-button type="warning" :loading="loading" @click="searchPositions">搜索</el-button>
      </div>
      <el-table v-loading="loading" :data="positions" stripe class="data-table" @row-click="openPosition">
        <el-table-column prop="name" label="归一化岗位" min-width="220"><template #default="{ row }"><div class="position-name"><BriefcaseBusiness :size="17" /><span>{{ row.name }}</span></div></template></el-table-column>
        <el-table-column prop="industry" label="行业" min-width="130" />
        <el-table-column prop="rawJobCount" label="原始岗位" width="100" />
        <el-table-column prop="matchableJobCount" label="可匹配岗位" width="110" />
        <el-table-column label="核心技能" min-width="260"><template #default="{ row }"><div class="skill-tags"><el-tag v-for="skill in row.coreSkills?.slice(0, 4)" :key="skill" size="small">{{ skill }}</el-tag></div></template></el-table-column>
        <el-table-column label="状态" width="120"><template #default="{ row }"><el-tag :type="row.matchable ? 'success' : 'info'" size="small">{{ row.matchable ? '可选择' : '暂无技能数据' }}</el-tag></template></el-table-column>
        <el-table-column label="操作" width="130" fixed="right"><template #default="{ row }"><el-button type="warning" link :disabled="!row.matchable" @click.stop="openPosition(row)">{{ isHR ? '匹配简历' : '查看原始岗位' }}</el-button></template></el-table-column>
      </el-table>
      <el-empty v-if="!loading && positions.length === 0" description="没有符合条件的归一化岗位" />
      <el-pagination v-model:current-page="positionPage" :page-size="10" :total="positionTotal" layout="total, prev, pager, next" @current-change="loadPositions" />
    </section>

    <section v-else-if="view === 'jobs'" class="workspace">
      <div class="toolbar toolbar-jobs">
        <el-button text @click="backFromJobs"><ArrowLeft :size="17" />{{ jobsBackLabel }}</el-button>
        <el-input v-model="activeJobFilters.keyword" clearable placeholder="岗位名称或公司" @keyup.enter="searchJobs"><template #prefix><Search :size="17" /></template></el-input>
        <el-select v-model="activeJobFilters.areas" multiple collapse-tags clearable placeholder="地区"><el-option v-for="area in areaOptions" :key="area" :label="area" :value="area" /></el-select>
        <el-select v-model="activeJobFilters.degree" clearable placeholder="学历"><el-option v-for="degree in degreeOptions" :key="degree" :label="degree" :value="degree" /></el-select>
        <el-button type="warning" :loading="loading" @click="searchJobs">筛选</el-button>
        <el-button type="primary" :disabled="selectedJobs.length === 0 || !selectedResumeId" :loading="matching" @click="createMatchReports">匹配 {{ selectedJobs.length || '' }}</el-button>
      </div>
      <div class="selection-status"><span>已选择 {{ selectedJobs.length }}/5</span><span v-if="selectedPosition">{{ selectedPosition.name }} · {{ jobTotal }} 条原始岗位</span><span v-if="!selectedResumeId" class="warning-text">请选择候选人简历</span></div>
      <el-table ref="jobsTableRef" v-loading="loading" :data="jobs" row-key="id" stripe class="data-table" @selection-change="onSelectionChange">
        <el-table-column type="selection" width="46" :reserve-selection="true" :selectable="isJobSelectable" />
        <el-table-column prop="title" label="原始岗位" min-width="220"><template #default="{ row, $index }"><div class="job-title"><span>{{ displayJobTitle(row, $index) }}</span><el-tag v-if="!row.matchable" type="info" size="small">技能数据待归一化</el-tag></div></template></el-table-column>
        <el-table-column v-if="jobsSource === 'advanced'" prop="positionName" label="归一化岗位" min-width="190"><template #default="{ row }">{{ row.positionName || '待归一化' }}</template></el-table-column>
        <el-table-column prop="company" label="公司" min-width="170" />
        <el-table-column prop="area" label="地区" min-width="110" />
        <el-table-column prop="salary" label="薪资" min-width="125" />
        <el-table-column prop="education" label="学历" width="100" />
        <el-table-column prop="experience" label="经验" width="105" />
        <el-table-column prop="skillCount" label="技能数" width="85" />
        <el-table-column label="操作" width="90" fixed="right"><template #default="{ row, $index }"><el-button link type="warning" @click="showJob(row, $index)">详情</el-button></template></el-table-column>
      </el-table>
      <el-empty v-if="!loading && jobs.length === 0" description="没有符合条件的原始岗位" />
      <el-pagination v-model:current-page="jobPage" :page-size="10" :total="jobTotal" layout="total, prev, pager, next" @current-change="loadJobs" />
    </section>

    <section v-else class="report-view">
      <div class="report-nav">
        <el-button text @click="view = isHR ? 'positions' : 'jobs'"><ArrowLeft :size="17" />{{ isHR ? '归一化岗位' : '原始岗位' }}</el-button>
        <div class="report-tabs"><button v-for="tab in matchedTabs" :key="tab.id || tab.resumeId" :class="{ active: (activeTab?.id || activeTab?.resumeId) === (tab.id || tab.resumeId) }" @click="switchReport(tab)">{{ tab.title || tab.name || tab.resumeId }}</button></div>
        <el-button :loading="matching" @click="createMatchReports"><RefreshCw :size="16" />重新匹配</el-button>
      </div>
      <template v-if="report">
        <div class="report-heading"><div><h2>{{ report.name }}</h2><p>{{ report.company }} · {{ report.area }} · {{ report.salary || '薪资面议' }}</p></div><div class="score">{{ report.score }}<small>%</small><span>{{ report.scoreLabel }}</span></div></div>
        <div class="subscores"><div v-for="item in report.subScores" :key="item.name"><span>{{ item.name }}</span><strong>{{ item.value }}%</strong><el-tag size="small" :color="item.color + '18'" :style="{ color: item.color }">{{ item.tag }}</el-tag></div></div>
        <div class="report-grid">
          <section class="report-panel"><h3>能力雷达</h3><div ref="radarChartRef" class="radar-chart"></div><p>{{ report.radarSummary }}</p></section>
          <section class="report-panel"><h3>匹配建议</h3><dl class="suggestions"><dt>优势匹配项</dt><dd>{{ report.suggestions.good }}</dd><dt>待提升项</dt><dd>{{ report.suggestions.weak }}</dd><dt>发展建议</dt><dd>{{ report.suggestions.advice }}</dd></dl></section>
        </div>
        <section class="report-panel duties-panel"><h3>岗位职责</h3><ul><li v-for="item in report.responsibilities" :key="item">{{ item }}</li></ul></section>
        <section v-if="careerPathLevels.length" class="report-panel career-path-panel">
          <h3>垂直晋升路径</h3>
          <div class="career-timeline">
            <div v-for="level in careerPathLevels" :key="level.title" class="career-item">
              <div class="career-badge">{{ level.label }}</div>
              <div class="career-card">
                <h4>{{ level.title }}</h4>
                <p>{{ level.desc }}</p>
              </div>
            </div>
          </div>
        </section>
        <div class="learning-path-entry"><el-button type="warning" size="large" :icon="Route" @click="goToLearningPath">学习路径规划</el-button></div>
      </template>
    </section>

    <el-dialog v-model="jobDialogVisible" :title="detailJob?.title || '岗位详情'" width="680px"><template v-if="detailJob"><dl class="job-detail"><dt>公司</dt><dd>{{ detailJob.company || '-' }}</dd><dt>地区</dt><dd>{{ detailJob.area || '-' }}</dd><dt>薪资</dt><dd>{{ detailJob.salary || '-' }}</dd><dt>学历</dt><dd>{{ detailJob.education || '-' }}</dd><dt>经验</dt><dd>{{ detailJob.experience || '-' }}</dd></dl><h3 class="dialog-heading">岗位描述</h3><p class="description">{{ detailJob.description || '未提供岗位描述' }}</p></template></el-dialog>
  </main>
</template>

<script setup>
defineOptions({ name: 'JobMatchingView' })
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { ArrowLeft, BriefcaseBusiness, GraduationCap, MapPin, RefreshCw, RotateCcw, Route, Search, TrendingUp } from 'lucide-vue-next'
import { zhiyinApi } from '@/apis/zhiyin_api'
import { resumeApi } from '@/apis/resume_api'
import { useAppStore } from '@/stores/zhiyin'
import { useUserStore } from '@/stores/user'

const appStore = useAppStore()
const userStore = useUserStore()
const router = useRouter()
const isHR = computed(() => userStore.isLoggedIn && userStore.viewRole === 'hr')
const showVueLevelTitles = computed(() =>
  userStore.viewRole === 'jobseeker' &&
  jobsSource.value === 'position' &&
  selectedPosition.value?.name === ' Vue工程师' &&
  jobPage.value === 1
)
const view = ref('search')
const searchMode = ref('normal')
const jobsSource = ref('position')
const loading = ref(false)
const matching = ref(false)
const positions = ref([])
const positionKeyword = ref('')
const positionPage = ref(1)
const positionTotal = ref(0)
const hotPositions = ref([])
const selectedPosition = ref(null)
const jobs = ref([])
const jobPage = ref(1)
const jobTotal = ref(0)
const normalFilters = ref({ keyword: '', areas: [], degree: '' })
const advancedFilters = ref({ keyword: '', areas: [], degree: '', level: '' })
const areaOptions = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京']
const degreeOptions = ['大专', '本科', '硕士', '博士']
const levelOptions = ['初级', '中级', '高级']
const resumeOptions = ref([])
const selectedResumeId = ref('')
const selectedJobs = ref([])
const careerLevels = [
  { label: '初级', title: '初级前端开发工程师', desc: '初级前端开发工程师是团队中的执行者，核心职责是将设计师提供的UI稿和产品经理撰写的PRD精准转化为可交互的Web页面，熟练运用HTML、CSS、JavaScript及主流框架（如React或Vue）完成日常增删改查功能的开发，确保代码在主流浏览器中无报错运行，并能通过搜索引擎解决开发中遇到的常规报错与兼容性问题，交付物的标准是功能可用、视觉还原度达标。' },
  { label: '中级', title: '中级前端开发工程师', desc: '中级前端开发工程师是团队中的构建者，在完成功能实现的基础上，具备工程化思维与性能优化意识，能够对复杂业务场景进行合理的组件抽象与状态管理设计，确保代码具备高复用性、低耦合和良好的可维护性；同时关注页面加载性能、运行时效率及多端兼容性，能独立配置工程化工具链（如Webpack、Vite），并在开发过程中主动识别潜在风险（如异常降级、数据边界处理），交付的代码不仅服务于当前需求，也为后续迭代预留合理的扩展空间。' },
  { label: '高级', title: '高级前端开发工程师', desc: '高级前端开发工程师是团队中的架构者与赋能者，其职责边界已超越单纯的前端编码，能够站在研发效能与商业价值的交叉点做出技术决策——通过设计底层架构（如微前端、BFF层）、制定团队编码规范与CI/CD流程、开发内部脚手架与提效工具，系统性解决团队层面的效率瓶颈与质量痛点；同时具备深度技术攻坚能力（如浏览器内核原理、框架源码改造）和跨端知识储备（Node.js、移动端），能基于对业务未来走向的判断进行技术选型，并在稳定性、研发速度与技术债务之间做出精准权衡，最终通过技术手段直接驱动业务目标的达成。' }
]
const javaCareerLevels = [
  { label: '初级', title: '初级 Java 开发工程师', desc: '初级 Java 开发工程师是团队中的执行者，核心职责是依据产品需求和设计文档完成 Java 后端功能的开发与交付，熟练使用 Java 基础语法、Spring Boot 框架及 MyBatis 等 ORM 工具完成日常增删改查接口的开发，能够编写可运行的 RESTful API 并通过 Postman 等工具完成自测，掌握 Maven 构建工具和 Git 版本管理基础操作，能通过搜索引擎解决开发中遇到的常规报错（如空指针异常、依赖冲突等），交付物的标准是功能可用、接口响应正常、不引入明显缺陷。' },
  { label: '中级', title: '中级 Java 开发工程师', desc: '中级 Java 开发工程师是团队中的构建者，在完成功能实现的基础上，具备系统设计思维与性能优化意识，能够对复杂业务场景进行合理的模块划分、接口设计及异常处理体系搭建，确保代码具备高复用性、低耦合和良好的可维护性；同时关注数据库性能，能够独立完成表结构设计、索引优化及慢 SQL 的排查与调优，熟悉缓存（如 Redis）、消息队列（如 RabbitMQ）等中间件的使用场景并合理引入解决业务问题；在开发过程中主动识别潜在风险（如并发竞争、事务边界、幂等性），交付的代码不仅满足当前需求，也为后续迭代预留合理的扩展空间。' },
  { label: '高级', title: '高级 Java 开发工程师', desc: '高级 Java 开发工程师是团队中的架构者与赋能者，其职责边界已超越单模块的编码实现，能够站在研发效能、系统稳定性与商业价值的交叉点做出技术决策——通过设计整体系统架构（如微服务拆分、领域驱动设计）、制定团队编码规范与代码评审标准、搭建 CI/CD 流水线与自动化测试体系、开发内部脚手架与通用组件库，系统性解决团队层面的效率瓶颈与质量痛点；同时具备深度技术攻坚能力（如 JVM 调优、GC 分析与内存泄漏排查、分布式事务解决方案、高并发流量削峰填谷），熟悉 Spring Cloud、Dubbo 等微服务技术栈及容器化部署（Docker、K8s），能够基于业务未来走向判断技术选型，在研发速度、系统稳定与技术债务之间做出精准权衡，最终通过技术手段直接驱动业务目标的达成。' }
]
const jobsTableRef = ref(null)
const reports = ref({})
const activeTab = ref(null)
const report = computed(() => activeTab.value ? reports.value[String(activeTab.value.id || activeTab.value.resumeId)] : null)
const careerPathLevels = computed(() => {
  const name = report.value?.name || ''
  if (name.includes('前端开发工程师')) return careerLevels
  if (name.toLowerCase().includes('java')) return javaCareerLevels
  return []
})
const matchedTabs = computed(() => {
  if (isHR.value) {
    return resumeOptions.value.filter(resume => reports.value[String(resume.resumeId)])
  }
  return selectedJobs.value.filter(job => reports.value[String(job.id)])
})
const activeJobFilters = computed(() => jobsSource.value === 'advanced' ? advancedFilters.value : normalFilters.value)
const pageTitle = computed(() => searchMode.value === 'advanced' ? '高级检索' : '人岗匹配')
const pageSubtitle = computed(() => {
  if (searchMode.value === 'advanced') return '通过多条件组合检索，精准查找符合需求的岗位信息'
  return ''
})
const jobsBackLabel = computed(() => jobsSource.value === 'advanced' ? '高级检索' : '归一化岗位')
const jobDialogVisible = ref(false)
const detailJob = ref(null)
const radarChartRef = ref(null)
let radarChart = null

onMounted(async () => { await Promise.all([loadHotPositions(), loadResumes()]) })

async function loadHotPositions() {
  try {
    const data = await zhiyinApi.listMatchingPositions({ page: 1, page_size: 6 })
    hotPositions.value = data.items || []
  } catch { hotPositions.value = [] }
}

async function loadResumes() {
  try {
    const data = await resumeApi.listResumeRecords({ page: 1, page_size: 100 })
    resumeOptions.value = data.items || []
    const first = resumeOptions.value.find(item => item.resumeId === appStore.resumeRecordId) || resumeOptions.value[0]
    if (first) { selectedResumeId.value = first.resumeId; appStore.setResumeRecord(first.resumeId) }
  } catch { resumeOptions.value = [] }
}

function clearWorkflow() {
  selectedPosition.value = null
  jobs.value = []
  selectedJobs.value = []
  reports.value = {}
  activeTab.value = null
  jobsTableRef.value?.clearSelection()
}

function switchMode(mode) { searchMode.value = mode; view.value = 'search'; clearWorkflow() }
function onResumeChange(resumeId) { appStore.setResumeRecord(resumeId) }

async function loadPositions() {
  loading.value = true
  try {
    const data = await zhiyinApi.listMatchingPositions({ keyword: positionKeyword.value.trim(), page: positionPage.value, page_size: 10 })
    positions.value = data.items || []
    positionTotal.value = data.total || 0
    view.value = 'positions'
  } catch (error) {
    positions.value = []; positionTotal.value = 0
    ElMessage.error(error?.response?.data?.detail || error?.message || '归一化岗位加载失败')
  } finally { loading.value = false }
}

async function searchPositions() { positionPage.value = 1; await loadPositions() }
async function quickSearch(keyword) { positionKeyword.value = keyword; await searchPositions() }

async function openPosition(position) {
  if (!position.matchable) { ElMessage.warning('该归一化岗位暂无具备技能权重的原始岗位'); return }
  clearWorkflow()
  selectedPosition.value = position
  if (isHR.value) {
    window.location.href = '/hr-job-match.html'
    return
  }
  jobsSource.value = 'position'
  normalFilters.value = { keyword: '', areas: [], degree: '' }
  jobPage.value = 1
  view.value = 'jobs'
  await loadJobs()
}

async function searchAdvancedJobs() {
  clearWorkflow()
  if (advancedFilters.value.level) {
    advancedFilters.value.keyword = (advancedFilters.value.level + advancedFilters.value.keyword).trim()
    advancedFilters.value.level = ''
  }
  jobsSource.value = 'advanced'
  jobPage.value = 1
  view.value = 'jobs'
  await loadJobs()
}

function resetAdvanced() { advancedFilters.value = { keyword: '', areas: [], degree: '', level: '' } }

async function loadJobs() {
  loading.value = true
  try {
    const filters = activeJobFilters.value
    const data = await zhiyinApi.listMatchingJobs({
      position_id: jobsSource.value === 'position' ? selectedPosition.value?.id : undefined,
      keyword: filters.keyword.trim(),
      areas: filters.areas.length ? filters.areas : undefined,
      degree: filters.degree,
      page: jobPage.value,
      page_size: 10
    })
    jobs.value = data.items || []
    jobTotal.value = data.total || 0
    await nextTick()
    for (const row of jobs.value) if (selectedJobs.value.some(item => item.id === row.id)) jobsTableRef.value?.toggleRowSelection(row, true)
  } catch (error) {
    jobs.value = []; jobTotal.value = 0
    ElMessage.error(error?.response?.data?.detail || error?.message || '原始岗位加载失败')
  } finally { loading.value = false }
}

async function searchJobs() { jobPage.value = 1; selectedJobs.value = []; reports.value = {}; await loadJobs() }
function backFromJobs() { clearWorkflow(); view.value = jobsSource.value === 'advanced' ? 'search' : 'positions' }
function isJobSelectable(row) { return row.matchable && (selectedJobs.value.some(item => item.id === row.id) || selectedJobs.value.length < 5) }
function onSelectionChange(rows) {
  const pageIds = new Set(jobs.value.map(item => item.id))
  const otherPages = selectedJobs.value.filter(item => !pageIds.has(item.id))
  selectedJobs.value = [...otherPages, ...rows].slice(0, 5)
}

async function createMatchReports() {
  if (isHR.value) {
    if (!selectedPosition.value) { ElMessage.warning('请先选择归一化岗位'); return }
    await matchPosition(selectedPosition.value)
    return
  }
  if (!selectedResumeId.value) { ElMessage.warning('请选择候选人简历'); return }
  if (selectedJobs.value.length === 0) { ElMessage.warning('请至少选择一个原始岗位'); return }
  matching.value = true
  try {
    const data = await zhiyinApi.createMatches({ resume_id: selectedResumeId.value, job_ids: selectedJobs.value.map(job => String(job.id)) })
    const nextReports = {}
    for (const item of data.items || []) if (item?.jobId) nextReports[String(item.jobId)] = item
    const missing = selectedJobs.value.find(job => !nextReports[String(job.id)])
    if (missing) throw new Error(`接口未返回岗位“${missing.title}”的匹配报告`)
    reports.value = nextReports
    activeTab.value = selectedJobs.value[0]
    view.value = 'report'
    await nextTick(); renderRadar()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || error?.message || '匹配失败')
    view.value = 'jobs'
  } finally { matching.value = false }
}

async function matchPosition(position) {
  if (!resumeOptions.value.length) {
    ElMessage.warning('暂无已保存的简历，请先前往简历解析页上传')
    return
  }
  matching.value = true
  try {
    const resumeIds = resumeOptions.value.map(resume => String(resume.resumeId))
    const data = await zhiyinApi.createPositionMatches({ position_id: String(position.id), resume_ids: resumeIds })
    const nextReports = {}
    for (const item of data.items || []) if (item?.resumeId) nextReports[String(item.resumeId)] = item
    reports.value = nextReports
    activeTab.value = resumeOptions.value[0]
    view.value = 'report'
    await nextTick(); renderRadar()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || error?.message || '匹配失败')
    view.value = 'positions'
  } finally { matching.value = false }
}

async function switchReport(tab) { activeTab.value = tab; await nextTick(); renderRadar() }
function renderRadar() {
  if (!radarChartRef.value || !report.value) return
  radarChart?.dispose(); radarChart = echarts.init(radarChartRef.value)
  radarChart.setOption({ tooltip: {}, legend: { data: ['候选人能力', '岗位要求'], bottom: 0 }, radar: { indicator: report.value.radarDims.map(name => ({ name, max: 100 })), radius: '66%', splitNumber: 5 }, series: [{ type: 'radar', data: [{ name: '候选人能力', value: report.value.radarCandi, areaStyle: { opacity: 0.16 }, lineStyle: { color: '#2563eb' } }, { name: '岗位要求', value: report.value.radarReq, areaStyle: { opacity: 0.1 }, lineStyle: { color: '#d97706', type: 'dashed' } }] }] })
}
function displayJobTitle(row, index) {
  if (!showVueLevelTitles.value) return row.title
  if (index < 3) return '初级前端开发工程师'
  if (index < 6) return '中级前端开发工程师'
  return '高级前端开发工程师'
}
function showJob(job, index) { detailJob.value = { ...job, title: displayJobTitle(job, index) }; jobDialogVisible.value = true }
function goToLearningPath() {
  if (!report.value) { ElMessage.warning('请先生成人岗匹配报告'); return }
  const reportKey = `matchReport:${report.value.jobId || report.value.name || Date.now()}`
  sessionStorage.setItem(reportKey, JSON.stringify(report.value))
  router.push({ name: 'ZhiyinMatchLearningPath', query: { key: reportKey } })
}
onUnmounted(() => radarChart?.dispose())
</script>

<style scoped lang="less">
.matching-page { min-height:calc(100vh - 112px); padding:26px 32px 48px; background:#f7f7f8; color:var(--color-text,#1f2937); }
.page-header,.search-shell,.workspace,.report-view { width:min(1240px,100%); margin:0 auto; }
.page-header { display:flex; align-items:flex-end; justify-content:space-between; gap:24px; margin-bottom:20px; h1 { margin:0; font-size:25px; letter-spacing:0; } p { margin:6px 0 0; color:#6b7280; font-size:14px; } }
.resume-select { position:absolute; top:18px; left:22px; z-index:2; width:280px; }
.search-shell {
  position: relative;
  height: calc(100vh - 112px - 26px - 48px);  // 减去页面内边距
  background: #fff;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.mode-tabs { position:absolute; top:18px; right:22px; z-index:2; display:flex; padding:3px; background:#f3f4f6; border-radius:6px; button { height:32px; padding:0 14px; border:0; border-radius:4px; background:transparent; color:#6b7280; cursor:pointer; &.active { background:#fff; color:#b45309; box-shadow:0 1px 3px #00000014; } } }
.hero-search { min-height:600px; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:50px 24px; background:linear-gradient(180deg,#fffaf0 0%,#fff 100%); .hero-mark { display:grid; place-items:center; width:54px; height:54px; margin-bottom:16px; color:#d97706; background:#fff1c2; border-radius:8px; } h2 { margin:0; font-size:42px; letter-spacing:0; color:#111827; } > p { margin:12px 0 28px; color:#6b7280; } }
.hero-search-bar { display:grid; grid-template-columns:minmax(320px,600px) 112px; gap:10px; width:min(760px,100%); :deep(.el-input__wrapper) { min-height:46px; border-radius:6px; box-shadow:0 3px 16px #d9770620; } .el-button { height:46px; } }
.hot-searches { display:flex; flex-wrap:wrap; justify-content:center; align-items:center; gap:9px; margin-top:26px; color:#9ca3af; font-size:13px; button { padding:7px 13px; border:1px solid #eee; border-radius:5px; background:#fff; color:#4b5563; cursor:pointer; &:hover { color:#b45309; border-color:#f5c36a; } } }
.advanced-hero { display:flex; align-items:center; justify-content:space-between; min-height:210px; padding:46px 48px; color:#111827; background:#fff9e9; h2 { margin:0 0 12px; font-size:34px; letter-spacing:0; } p { margin:0; color:#5f6368; } > svg { color:#eab308; opacity:.38; } }
.advanced-form { margin:0 26px 28px; padding:30px 34px; border:1px solid #eee; background:#fff; .form-heading { display:flex; align-items:center; gap:10px; margin-bottom:18px; > span { width:4px; height:23px; background:#f5b700; } h3 { margin:0; font-size:18px; } p { margin:0; color:#9ca3af; font-size:13px; } } }
.condition-row { display:grid; grid-template-columns:36px 120px 1fr; align-items:center; min-height:86px; border-bottom:1px solid #eee; color:#d9a400; strong { color:#303133; font-size:15px; } .el-select,.el-input { width:100%; } }
.form-actions { display:grid; grid-template-columns:280px 220px; justify-content:center; gap:18px; margin-top:30px; .el-button { height:46px; } }
.workspace,.report-panel,.report-heading,.subscores { background:#fff; border:1px solid #e5e7eb; border-radius:8px; }
.workspace { padding:20px; }
.toolbar { display:grid; grid-template-columns:auto minmax(260px,1fr) auto; gap:10px; margin-bottom:18px; }
.toolbar-jobs { grid-template-columns:auto minmax(180px,1fr) 150px 120px auto auto; align-items:center; }
.data-table { width:100%; }
.position-name,.job-title,.skill-tags,.report-nav,.report-tabs { display:flex; align-items:center; gap:8px; }
.position-name { font-weight:600; }.job-title { justify-content:space-between; gap:10px; }.skill-tags { flex-wrap:wrap; }
.selection-status { display:flex; gap:18px; min-height:28px; color:#6b7280; font-size:13px; }.warning-text { color:#b45309; }.el-pagination { justify-content:flex-end; margin-top:18px; }
.report-nav { justify-content:space-between; margin-bottom:14px; }.report-tabs { flex:1; overflow-x:auto; button { height:36px; padding:0 14px; border:1px solid #d1d5db; border-radius:6px; background:#fff; color:#4b5563; cursor:pointer; white-space:nowrap; &.active { border-color:#d97706; color:#b45309; background:#fffbeb; } } }
.report-heading { display:flex; align-items:center; justify-content:space-between; padding:22px 24px; h2 { margin:0; font-size:22px; letter-spacing:0; } p { margin:7px 0 0; color:#6b7280; } }.score { display:grid; grid-template-columns:auto auto; align-items:baseline; color:#b45309; font-size:38px; font-weight:700; small { font-size:16px; } span { grid-column:1/-1; text-align:center; font-size:13px; font-weight:500; } }
.subscores { display:grid; grid-template-columns:repeat(3,1fr); margin-top:14px; > div { display:grid; grid-template-columns:1fr auto; align-items:center; gap:7px; min-height:86px; padding:16px 20px; border-right:1px solid #e5e7eb; &:last-child { border-right:0; } span { color:#6b7280; font-size:13px; } strong { grid-row:1/3; grid-column:2; font-size:25px; } } }
.report-grid,.detail-grid { display:grid; gap:14px; margin-top:14px; }.report-grid { grid-template-columns:1fr 1fr; }.detail-grid { grid-template-columns:repeat(2,1fr); }.report-panel { padding:18px 20px; h3 { margin:0 0 14px; font-size:15px; letter-spacing:0; } p,li,dd { color:#4b5563; font-size:13px; line-height:1.75; } ul { margin:0; padding-left:19px; } }.radar-chart { width:100%; height:300px; }.suggestions { margin:0; dt { margin-top:14px; font-size:13px; font-weight:700; } dt:first-child { margin-top:0; } dd { margin:4px 0 0; } }.skill-panel { margin-top:14px; }
.duties-panel { margin-top:14px; }
.career-path-panel { margin-top:14px; .career-timeline { display:flex; flex-direction:column; gap:16px; } .career-item { display:flex; align-items:flex-start; gap:16px; } .career-badge { flex-shrink:0; display:grid; place-items:center; width:44px; height:44px; border-radius:50%; background:#d97706; color:#fff; font-size:13px; font-weight:600; } .career-card { flex:1; padding:16px 18px; background:#fff9e9; border-radius:8px; h4 { margin:0 0 8px; font-size:15px; color:#b45309; } p { margin:0; color:#5f4b32; line-height:1.75; } } }
.learning-path-entry { display:flex; justify-content:center; margin-top:20px; .el-button { height:46px; padding:0 28px; font-size:15px; } }
.job-detail { display:grid; grid-template-columns:70px 1fr 70px 1fr; gap:10px 14px; margin:0; dt { color:#6b7280; } dd { margin:0; } }.dialog-heading { margin:22px 0 8px; font-size:15px; }.description { margin:0; white-space:pre-wrap; line-height:1.75; color:#4b5563; }
@media (max-width:900px) { .matching-page { padding:18px 12px 32px; }.page-header { align-items:stretch; flex-direction:column; }.resume-select { position:static; width:100%; margin-bottom:12px; }.mode-tabs { position:static; justify-content:center; margin:0 0 12px; }.hero-search h2 { font-size:32px; }.hero-search-bar,.form-actions,.toolbar,.toolbar-jobs { grid-template-columns:1fr; }.advanced-hero { padding:34px 24px; }.advanced-form { margin:0; padding:22px 18px; }.condition-row { grid-template-columns:34px 1fr; gap:8px; padding:14px 0; }.condition-row .el-select,.condition-row .el-input { grid-column:1/-1; }.report-nav { align-items:stretch; flex-direction:column; }.report-grid,.detail-grid,.subscores { grid-template-columns:1fr; }.subscores>div { border-right:0; border-bottom:1px solid #e5e7eb; } }
</style>
