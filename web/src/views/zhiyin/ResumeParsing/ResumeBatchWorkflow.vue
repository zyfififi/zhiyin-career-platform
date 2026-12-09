<template>
  <div class="resume-batch">
    <div class="rp-header">
      <h2>简历解析</h2>
    </div>

    <div class="rp-steps">
      <div class="rp-step" :class="{ active: step === 1, done: step > 1 }"><b>{{ step > 1 ? '✓' : '1' }}</b><div><strong>上传简历</strong><span>支持多种格式文件上传</span></div></div>
      <i :class="{ done: step > 1 }" />
      <div class="rp-step" :class="{ active: step === 2, done: step > 2 }"><b>{{ step > 2 ? '✓' : '2' }}</b><div><strong>解析中</strong><span>AI 正在解析简历内容</span></div></div>
      <i :class="{ done: step > 2 }" />
      <div class="rp-step" :class="{ active: step === 3 }"><b>3</b><div><strong>解析完成</strong><span>查看解析报告</span></div></div>
    </div>

    <template v-if="step === 1">
      <section class="rp-card">
        <el-upload
          ref="uploadRef"
          v-model:file-list="pendingFiles"
          drag
          multiple
          :limit="MAX_BATCH_FILES"
          :accept="acceptTypes"
          :auto-upload="false"
          :show-file-list="false"
          :on-change="handleUploadChange"
          :on-exceed="handleExceed"
          class="rp-upload"
        >
          <div class="rp-drop">
            <Upload :size="42" />
            <strong>点击或拖拽文件到此处上传</strong>
            <span>支持 pdf、doc、docx、txt 格式，单个文件不超过 20MB</span>
            <el-button class="rp-primary" @click.stop="chooseFiles">选择文件</el-button>
            <small>或</small>
            <el-button @click.stop="chooseFolder">选择文件夹</el-button>
            <small>一次最多上传 {{ MAX_BATCH_FILES }} 份简历</small>
          </div>
        </el-upload>
        <input ref="folderInputRef" class="folder-input" type="file" multiple webkitdirectory directory :accept="acceptTypes" @change="handleFolderChange">

        <div class="table-title">
          <strong>待解析简历（{{ pendingFiles.length }} / {{ MAX_BATCH_FILES }}）</strong>
          <span v-if="!canBatchUpload">切换为企业 HR 后可提交批量解析</span>
        </div>
        <el-table :data="pendingPageRows" empty-text="请选择或拖拽简历文件">
          <el-table-column label="文件名" min-width="280"><template #default="{ row }"><div class="file-name"><FileText :size="16" />{{ row.name }}</div></template></el-table-column>
          <el-table-column label="文件大小" width="120"><template #default="{ row }">{{ formatSize(row.size) }}</template></el-table-column>
          <el-table-column label="状态" width="110"><template #default><span class="status waiting"><Clock3 :size="15" />等待解析</span></template></el-table-column>
          <el-table-column label="操作" width="80" align="right"><template #default="{ row }"><el-button link type="danger" @click="removePendingFile(row.uid)">移除</el-button></template></el-table-column>
        </el-table>
        <Pager v-if="pendingFiles.length > PAGE_SIZE" v-model="uploadPage" :total="pendingFiles.length" />
      </section>
      <div class="actions"><el-button class="rp-primary" :disabled="!canSubmitBatch" :loading="submitting" @click="startBatch">开始解析</el-button><el-button :disabled="!pendingFiles.length || submitting" @click="resetWorkflow">清空列表</el-button></div>
    </template>

    <template v-else>
      <div class="summary"><div><strong>{{ step === 3 ? '批量解析完成' : '正在解析简历' }}</strong><span>已完成 {{ successCount }} / {{ batchItems.length }} 份</span></div><el-progress :percentage="progressPercent" :show-text="false" :stroke-width="8" color="#d97706" /></div>
      <div v-if="failureCount && step === 2" class="notice error"><CircleAlert :size="18" />有 {{ failureCount }} 份简历解析失败，全部成功前不会进入解析完成状态。</div>
      <div v-if="step === 3" class="notice success"><CircleCheck :size="18" />批量解析完成！共解析 {{ batchItems.length }} 份简历，点击候选人查看详情。</div>
      <section class="rp-card">
        <el-table :data="batchPageRows" row-key="taskId" :row-class-name="rowClass" @row-click="openDetail">
          <el-table-column label="候选人 / 文件名" min-width="300"><template #default="{ row }"><div class="file-name"><FileText :size="16" /><div><strong>{{ row.data?.basicInfo?.name || '待识别候选人' }}</strong><span>{{ row.fileName }}</span></div></div></template></el-table-column>
          <el-table-column label="文件大小" width="110" prop="fileSize" />
          <el-table-column label="进度" width="90"><template #default="{ row }">{{ row.progress }}%</template></el-table-column>
          <el-table-column label="状态" width="150"><template #default="{ row }"><span class="status" :class="row.status"><LoaderCircle v-if="row.status === 'processing'" :size="16" class="spin" /><CircleCheck v-else-if="row.status === 'success'" :size="16" /><CircleAlert v-else-if="row.status === 'failed'" :size="16" /><Clock3 v-else :size="16" />{{ statusText(row) }}</span></template></el-table-column>
          <el-table-column label="操作" width="100" align="right"><template #default="{ row }"><el-button v-if="row.status === 'success'" link class="rp-link" @click.stop="openDetail(row)">查看详情</el-button><el-tooltip v-else-if="row.status === 'failed'" :content="row.error || '解析失败'"><span class="failure-link">查看原因</span></el-tooltip></template></el-table-column>
        </el-table>
        <Pager v-if="batchItems.length > PAGE_SIZE" v-model="batchPage" :total="batchItems.length" />
      </section>
      <div class="actions"><el-button @click="resetWorkflow">重新上传</el-button></div>
    </template>

    <el-drawer v-model="detailVisible" direction="rtl" size="min(680px, 100vw)" destroy-on-close>
      <template #header><div><strong>简历解析详情</strong><span class="drawer-subtitle">{{ selectedItem?.fileName }}</span></div></template>
      <template v-if="selectedData">
        <DetailSection title="基本信息"><div class="grid"><div><span>姓名</span>{{ selectedData.basicInfo.name || '—' }}</div><div><span>应聘岗位</span>{{ selectedData.basicInfo.targetPosition || '—' }}</div><div><span>所在地</span>{{ selectedData.basicInfo.city || '—' }}</div><div><span>邮箱</span>{{ selectedData.basicInfo.email || '—' }}</div></div></DetailSection>
        <DetailSection title="求职意向"><div class="grid"><div><span>期望岗位</span>{{ selectedData.basicInfo.targetPosition || '—' }}</div><div><span>期望行业</span>{{ selectedData.basicInfo.targetIndustry || '—' }}</div><div><span>期望城市</span>{{ selectedData.basicInfo.targetCity || '—' }}</div><div><span>期望薪资</span>{{ selectedData.basicInfo.targetSalary || '—' }}</div></div></DetailSection>
        <DetailSection title="教育背景"><p v-for="(item, index) in selectedData.education" :key="index">{{ [item.period, item.school, item.degree, item.major].filter(Boolean).join(' · ') }}</p><span v-if="!selectedData.education.length">—</span></DetailSection>
        <DetailSection title="工作经历"><article v-for="(item, index) in selectedData.workExperience" :key="index"><strong>{{ item.company }} {{ item.position }}</strong><span>{{ item.period }}</span><ul><li v-for="point in item.points" :key="point">{{ point }}</li></ul></article><span v-if="!selectedData.workExperience.length">—</span></DetailSection>
        <DetailSection title="技能标签"><el-tag v-for="skill in selectedData.skills" :key="skill">{{ skill }}</el-tag><span v-if="!selectedData.skills.length">—</span></DetailSection>
        <DetailSection title="项目经验"><article v-for="(item, index) in selectedData.projects" :key="index"><strong>{{ item.name }}</strong><span>{{ item.role }} {{ item.time }}</span><p>{{ item.description || item.responsibilities || item.achievement }}</p></article><span v-if="!selectedData.projects.length">—</span></DetailSection>
        <DetailSection title="自我评价"><p>{{ selectedData.selfEvaluation || '—' }}</p></DetailSection>
      </template>
      <template #footer><el-button @click="detailVisible = false">关闭</el-button><el-button v-if="!selectedItem?.cached" class="rp-primary" :loading="saving" @click="saveSelected">确认保存</el-button></template>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, defineComponent, h, onBeforeUnmount, onMounted, ref, resolveComponent, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { CircleAlert, CircleCheck, Clock3, FileText, LoaderCircle, Upload } from 'lucide-vue-next'
import { resumeApi } from '@/apis/resume_api'
import { useAppStore } from '@/stores/zhiyin'
import { useUserStore } from '@/stores/user'

const MAX_BATCH_FILES = 20
const PAGE_SIZE = 5
const MAX_EMPTY_BATCH_RETRIES = 3
const acceptTypes = '.pdf,.doc,.docx,.txt'
const extractTypes = ['basic_info', 'work_experience', 'education', 'projects', 'self_evaluation', 'skills', 'certifications', 'languages']
const emit = defineEmits(['workflow-active'])
const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()
const uploadRef = ref(null)
const folderInputRef = ref(null)
const pendingFiles = ref([])
const batchItems = ref([])
const activeBatchId = ref(String(route.query.batchId || ''))
const step = ref(activeBatchId.value ? 2 : 1)
const uploadPage = ref(1)
const batchPage = ref(1)
const submitting = ref(false)
const detailVisible = ref(false)
const selectedItem = ref(null)
const saving = ref(false)
let pollTimer = null
let emptyBatchRetries = 0

const Pager = defineComponent({
  props: { modelValue: Number, total: Number },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const Pagination = resolveComponent('el-pagination')
    return () => h('div', { class: 'pager' }, [h(Pagination, { background: true, layout: 'prev, pager, next', pageSize: PAGE_SIZE, total: props.total, currentPage: props.modelValue, 'onUpdate:currentPage': (value) => emit('update:modelValue', value) })])
  }
})
const DetailSection = defineComponent({ props: { title: String }, setup(props, { slots }) { return () => h('section', { class: 'detail-section' }, [h('h3', props.title), slots.default?.()]) } })
const canBatchUpload = computed(() => userStore.isLoggedIn && userStore.viewRole === 'hr')
const canSubmitBatch = computed(() => canBatchUpload.value && pendingFiles.value.length > 0)
const pendingPageRows = computed(() => paginate(pendingFiles.value, uploadPage.value))
const batchPageRows = computed(() => paginate(batchItems.value, batchPage.value))
const successCount = computed(() => batchItems.value.filter((item) => item.status === 'success').length)
const failureCount = computed(() => batchItems.value.filter((item) => item.status === 'failed').length)
const progressPercent = computed(() => batchItems.value.length ? Math.round(successCount.value / batchItems.value.length * 100) : 0)
const selectedData = computed(() => selectedItem.value?.data || null)

function paginate(items, page) { return items.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE) }
function formatSize(size) { return size < 1024 * 1024 ? Math.ceil(size / 1024) + ' KB' : (size / 1024 / 1024).toFixed(1) + ' MB' }
function validFile(file) { return ['pdf', 'doc', 'docx', 'txt'].includes((file.name || '').split('.').pop()?.toLowerCase()) && file.size <= 20 * 1024 * 1024 }
function setPending(files) {
  const valid = files.filter((file) => validFile(file.raw || file))
  if (valid.length !== files.length) ElMessage.warning('仅支持 pdf、doc、docx、txt 格式，且单个文件不超过 20MB')
  pendingFiles.value = valid.slice(0, MAX_BATCH_FILES)
  if (valid.length > MAX_BATCH_FILES) ElMessage.warning('一次最多选择 20 份简历')
  uploadPage.value = 1
  emit('workflow-active', pendingFiles.value.length > 0)
}
function handleUploadChange(_, files) { setPending(files) }
function handleExceed() { ElMessage.warning('一次最多选择 20 份简历') }
function chooseFiles() { uploadRef.value?.$el.querySelector('input')?.click() }
function chooseFolder() {
  if (!('webkitdirectory' in document.createElement('input'))) { ElMessage.warning('当前浏览器不支持文件夹选择，请使用多文件选择'); return }
  folderInputRef.value?.click()
}
function handleFolderChange(event) {
  const added = Array.from(event.target.files || []).map((raw, index) => ({ name: raw.name, raw, size: raw.size, uid: 'folder-' + Date.now() + '-' + index, status: 'ready' }))
  setPending([...pendingFiles.value, ...added])
  event.target.value = ''
}
function removePendingFile(uid) { pendingFiles.value = pendingFiles.value.filter((file) => file.uid !== uid); emit('workflow-active', pendingFiles.value.length > 0) }
async function startBatch() {
  if (!canBatchUpload.value) { ElMessage.warning('请切换为企业 HR 身份后再提交批量解析'); return }
  submitting.value = true
  try {
    const body = new FormData()
    pendingFiles.value.forEach((file) => body.append('files', file.raw || file))
    const response = await resumeApi.analyzeResumeBatch(body, null, extractTypes)
    activeBatchId.value = response.batch_id
    emptyBatchRetries = 0
    batchItems.value = (response.items || []).map((item, index) => ({
      taskId: item.task_id || '',
      resumeId: item.resume_id,
      fileName: item.filename,
      fileSize: formatSize(pendingFiles.value[index]?.size || 0),
      status: item.cached ? 'success' : 'waiting',
      progress: item.cached ? 100 : 0,
      error: '',
      data: null,
      cached: !!item.cached
    }))
    await Promise.all(batchItems.value.filter((item) => item.cached).map(loadCachedResult))
    await router.replace({ query: { ...route.query, batchId: activeBatchId.value } })
    step.value = 2
    await refreshBatch()
    const cachedTip = response.cached_count > 0 ? `（${response.cached_count} 份命中缓存）` : ''
    ElMessage.success(`批量解析任务已提交${cachedTip}`)
  } catch (error) { ElMessage.error(error?.message || '批量提交失败') } finally { submitting.value = false }
}
async function refreshBatch() {
  if (!activeBatchId.value) return
  try {
    const response = await resumeApi.listResumeTasks({ batchId: activeBatchId.value, limit: MAX_BATCH_FILES })
    const tasks = response.tasks || []
    if (!tasks.length) {
      emptyBatchRetries += 1
      if (emptyBatchRetries <= MAX_EMPTY_BATCH_RETRIES) {
        ensurePolling()
        return
      }
      clearPolling()
      ElMessage.warning('Batch not found or access denied')
      return
    }
    emptyBatchRetries = 0
    const cachedItems = batchItems.value.filter((item) => item.cached)
    const previous = new Map(batchItems.value.filter((item) => !item.cached).map((item) => [item.taskId, item]))
    const taskItems = tasks.map((task) => {
      const old = previous.get(task.id)
      return { taskId: task.id, resumeId: task.resume_id || old?.resumeId || '', fileName: task.filename || old?.fileName || '未命名简历', fileSize: old?.fileSize || '—', status: task.status === 'running' ? 'processing' : task.status === 'success' ? 'success' : ['failed', 'cancelled'].includes(task.status) ? 'failed' : 'waiting', progress: Math.round(task.progress || 0), error: task.error || '', data: old?.data || null, cached: false }
    })
    batchItems.value = [...cachedItems, ...taskItems]
    if (!batchItems.value.length) { clearPolling(); ElMessage.warning('未找到当前批次或无访问权限'); return }
    await Promise.all(batchItems.value.filter((item) => item.status === 'success' && !item.data && !item.cached).map(loadResult))
    if (batchItems.value.every((item) => item.status === 'success')) { step.value = 3; clearPolling() } else if (batchItems.value.some((item) => ['waiting', 'processing'].includes(item.status))) { step.value = 2; ensurePolling() } else { step.value = 2; clearPolling() }
  } catch (error) { clearPolling(); ElMessage.error(error?.message || '获取批量解析进度失败') }
}
async function loadResult(item) { const response = await resumeApi.getResumeTask(item.taskId); item.data = transformData((response.task || response).result) }
async function loadCachedResult(item) {
  try {
    const response = await resumeApi.getResumeRecord(item.resumeId)
    item.data = transformData(response.record?.fullData)
  } catch (error) {
    item.status = 'failed'
    item.error = error?.message || '读取缓存简历失败'
  }
}
function ensurePolling() { if (!pollTimer) pollTimer = window.setInterval(() => { void refreshBatch() }, 2000) }
function clearPolling() { if (pollTimer) window.clearInterval(pollTimer); pollTimer = null }
function statusText(item) { return item.cached ? '已缓存' : item.status === 'processing' ? '解析中' : item.status === 'success' ? '已完成' : item.status === 'failed' ? '解析失败' : '等待中' }
function rowClass({ row }) { return row.status === 'success' ? 'clickable' : '' }
async function openDetail(item) { if (item.status !== 'success') return; if (!item.data) await loadResult(item); selectedItem.value = item; detailVisible.value = true }
async function saveSelected() {
  if (!selectedItem.value?.data) return
  saving.value = true
  try {
    const response = await resumeApi.saveResumeRecord({ taskId: selectedItem.value.taskId, basicInfo: selectedItem.value.data.basicInfo, fullData: selectedItem.value.data })
    appStore.setResumeCache(selectedItem.value.data)
    appStore.setResumeRecord(response?.record?.resumeId)
    ElMessage.success('简历已保存')
  } catch (error) { ElMessage.error(error?.message || '保存失败') } finally { saving.value = false }
}
async function resetWorkflow() {
  clearPolling(); emptyBatchRetries = 0; pendingFiles.value = []; batchItems.value = []; activeBatchId.value = ''; step.value = 1; uploadPage.value = 1; batchPage.value = 1; detailVisible.value = false
  await router.replace({ query: { ...route.query, batchId: undefined } })
  emit('workflow-active', false)
}
function value(source, keys) { for (const key of keys) { const result = source?.[key]; if (result !== null && result !== undefined && result !== '') return result } return '' }
function list(source) { return Array.isArray(source) ? source : source ? [source] : [] }
function text(source) { return source === null || source === undefined ? '' : String(source).trim() }
function period(source) { return typeof source === 'string' ? source : [value(source, ['startDate', 'start_date', 'start']), value(source, ['endDate', 'end_date', 'end'])].filter(Boolean).join(' - ') }
function transformData(payload) {
  const data = payload?.result || payload?.data || payload || {}
  const basic = data.basicInfo || data.basic_info || data.personalInfo || {}
  return {
    basicInfo: { name: text(value(basic, ['name', 'fullName', 'full_name'])), email: text(value(basic, ['personalEmail', 'email'])), city: text(value(basic, ['currentLocation', 'current_location'])), targetPosition: text(value(basic, ['targetPosition', 'desiredPosition', 'desired_position'])), targetIndustry: text(value(basic, ['targetIndustry', 'desiredIndustry', 'desired_industry'])), targetCity: text(list(value(basic, ['desiredLocation', 'desired_location']))[0]), targetSalary: text(value(basic, ['targetSalary', 'desiredSalary', 'desired_salary'])) },
    education: list(data.education || data.educationExperience).map((item) => ({ period: period(item.period || item.educationPeriod), school: text(value(item, ['school', 'schoolName'])), degree: text(value(item, ['degreeLevel', 'degree'])), major: text(value(item, ['major', 'specialty'])) })),
    workExperience: list(data.workExperience || data.work_experience).map((item) => ({ period: period(item.employmentPeriod || item.period), company: text(value(item, ['companyName', 'company'])), position: text(value(item, ['position', 'title'])), points: text(value(item, ['jobDescription', 'description', 'responsibilities'])).split('\n').filter(Boolean) })),
    skills: list(data.skills || data.skillList).map((item) => typeof item === 'object' ? text(value(item, ['name', 'skill', 'title'])) : text(item)).filter(Boolean),
    projects: list(data.projects || data.projectExperience).map((item) => ({ name: text(value(item, ['name', 'projectName'])), role: text(value(item, ['role', 'position'])), time: text(value(item, ['time', 'period'])), description: text(item.description), responsibilities: text(item.responsibilities), achievement: text(item.achievement) })),
    selfEvaluation: text(value(data, ['selfEvaluation', 'self_evaluation', 'summary']))
  }
}
onMounted(() => { if (activeBatchId.value) void refreshBatch() })
watch(() => route.query.batchId, (id) => { const batchId = String(id || ''); if (batchId && batchId !== activeBatchId.value) { activeBatchId.value = batchId; step.value = 2; void refreshBatch() } })
watch(canBatchUpload, (enabled) => { if (!enabled && step.value === 1 && pendingFiles.value.length > 1) ElMessage.info('已保留待解析列表，切回企业 HR 后可继续提交') })
onBeforeUnmount(clearPolling)
</script>

<style scoped>
.resume-batch{max-width:1200px;min-height:calc(100vh - 120px);margin:0 auto;padding:8px 32px 40px;background:var(--gray-10,#f7f9fc)}.rp-header{margin-bottom:24px}.rp-header h2{margin:0 0 6px;font-size:22px}.rp-header p{margin:0;color:var(--color-text-secondary,#8e8e93)}.rp-steps{display:flex;align-items:flex-start;margin-bottom:28px}.rp-step{display:flex;align-items:center;gap:10px;flex-shrink:0}.rp-step b{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--gray-100,#f0f0f0);color:var(--gray-400,#b0b0b8)}.rp-step.active b{background:#d97706;color:#fff}.rp-step.done b{background:var(--color-success-600,#67c23a);color:#fff}.rp-step span{display:block;color:var(--color-text-tertiary,#98a2b3);font-size:12px}.rp-steps>i{align-self:center;flex:1;min-width:40px;height:1px;margin:0 18px;background:var(--gray-150,#e8e8ed)}.rp-steps>i.done{background:var(--color-success-600,#67c23a)}.rp-card{margin-bottom:20px;padding:28px 32px;border:1px solid var(--gray-150,#edf0f4);border-radius:8px;background:var(--gray-0,#fff)}.rp-upload{width:100%}.rp-upload :deep(.el-upload-dragger){display:flex;min-height:280px;align-items:center;justify-content:center;border:2px dashed var(--gray-200,#d0d5dd);border-radius:8px;background:var(--gray-0,#fff);transition:border-color .2s}.rp-upload :deep(.el-upload-dragger):hover{border-color:#d97706}.rp-drop{display:flex;flex-direction:column;align-items:center;gap:10px}.rp-drop>svg{color:#d97706}.rp-drop>span,.rp-drop small{color:var(--color-text-tertiary,#98a2b3)}.folder-input{display:none}.rp-primary{border-color:#d97706;background:#d97706;color:#fff}.rp-primary:hover,.rp-primary:focus{background:#b45309;border-color:#b45309}.table-title,.actions,.summary,.notice{display:flex;align-items:center;gap:12px}.table-title{justify-content:space-between;padding:18px 0 12px}.table-title span,.drawer-subtitle{color:#d97706;font-size:12px}.actions{justify-content:center;padding-top:8px}.pager{display:flex;justify-content:center;padding-top:14px}.summary{justify-content:space-between;margin-bottom:18px}.summary div{display:flex;flex-direction:column;gap:4px}.summary span{color:var(--color-text-secondary,#667085);font-size:12px}.summary :deep(.el-progress){width:min(360px,44vw)}.notice{margin-bottom:18px;padding:12px 16px;border:1px solid;border-radius:8px;font-size:13px}.notice.success{border-color:var(--color-success-200,#abefc6);background:var(--color-success-50,#ecfdf3);color:var(--color-success-700,#067647)}.notice.error{border-color:var(--color-error-200,#fecdca);background:var(--color-error-50,#fff1f0);color:var(--color-error-700,#b42318)}.file-name{display:flex;align-items:center;gap:8px}.file-name>div{min-width:0}.file-name span{display:block;overflow:hidden;color:var(--color-text-tertiary,#98a2b3);font-size:12px;text-overflow:ellipsis;white-space:nowrap}.status{display:inline-flex;align-items:center;gap:6px;font-size:12px}.status.waiting{color:var(--color-text-tertiary,#98a2b3)}.status.processing{color:#d97706}.status.success{color:var(--color-success-700,#067647)}.status.failed,.failure-link{color:var(--color-error-700,#b42318)}.rp-link{color:#d97706}.rp-link:hover{color:#b45309}.spin{animation:spin 1s linear infinite}.rp-card :deep(.clickable){cursor:pointer}.rp-card :deep(.clickable:hover>td){background:var(--gray-25,#fafafa)}.detail-section{padding:18px 0;border-bottom:1px solid var(--gray-150,#eef1f5)}.detail-section h3{margin:0 0 14px;font-size:15px}.detail-section article{display:flex;flex-direction:column;gap:5px;margin-bottom:14px}.detail-section article span,.grid span{color:var(--color-text-tertiary,#98a2b3);font-size:12px}.detail-section p{margin:0}.detail-section ul{margin:0;padding-left:18px}.detail-section :deep(.el-tag){margin:0 6px 6px 0}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 22px}.grid div{display:flex;flex-direction:column;gap:3px}@keyframes spin{to{transform:rotate(360deg)}}@media(max-width:760px){.resume-batch{padding:8px 16px 32px}.rp-steps{flex-direction:column;gap:10px}.rp-steps>i{display:none}.rp-card{padding:18px 16px}.rp-upload :deep(.el-upload-dragger){min-height:250px}.summary{align-items:stretch;flex-direction:column}.summary :deep(.el-progress){width:100%}.grid{grid-template-columns:1fr}.table-title{align-items:flex-start;flex-direction:column}.rp-card{overflow-x:auto}}
</style>
