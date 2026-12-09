<template>
  <div class="ds-page">
    <div class="ds-card">
      <div class="ds-toolbar">
        <el-input v-model="searchText" placeholder="请输入岗位名称关键词" clearable size="default" prefix-icon="Search" class="ds-search" />
        <button class="ds-add-btn" @click="showAdd = true">+ 新增岗位</button>
      </div>

      <el-table :data="pageData" stripe style="width:100%" size="default">
        <el-table-column prop="name" label="岗位名称" min-width="180" />
        <el-table-column prop="definition" label="岗位定义" min-width="260" show-overflow-tooltip />
        <el-table-column prop="industry" label="所属行业" width="120" />
        <el-table-column label="数据来源" width="140">
          <template #default="{ row }"><span class="ds-source"><span class="ds-src-icon" :class="srcIcon(row.source)"></span>{{ srcLabel(row.source) }}</span></template>
        </el-table-column>
        <el-table-column label="更新时间" width="140">
          <template #default="{ row }">{{ demoTime(row.id) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="170" fixed="right">
          <template #default="{ row }">
            <button class="ds-btn-edit" @click="handleEdit(row)">编辑</button>
            <button class="ds-btn-del" @click="handleDelete(row)">删除</button>
          </template>
        </el-table-column>
      </el-table>

      <div class="ds-footer">
        <span class="ds-total">共 {{ tableData.length }} 条</span>
        <el-pagination v-model:current-page="pageCur" v-model:page-size="pageSize" :page-sizes="[5,10,20]" :total="tableData.length" layout="sizes, prev, pager, next" background small />
      </div>
    </div>

    <el-dialog v-model="showAdd" :title="editingId ? '编辑岗位' : '新增岗位'" :width="520" :close-on-click-modal="false" @closed="resetForm">
      <el-form :model="form" label-width="90px">
        <el-form-item label="岗位名称"><el-input v-model="form.name" placeholder="请输入岗位名称" /></el-form-item>
        <el-form-item label="岗位定义"><el-input v-model="form.definition" placeholder="请输入岗位定义" /></el-form-item>
        <el-form-item label="所属行业"><el-input v-model="form.industry" placeholder="请输入所属行业" /></el-form-item>
        <el-form-item label="数据来源"><el-input v-model="form.source" placeholder="请输入数据来源" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="showAdd=false">取消</el-button><el-button type="primary" @click="submitForm">确定</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
defineOptions({ name: 'ZhiyinDataSourcePosition' })
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { zhiyinApi } from '@/apis/zhiyin_api'

const sourceItems = ref([])
const searchText = ref('')
const pageCur = ref(1)
const pageSize = ref(10)
const showAdd = ref(false)
const editingId = ref(null)
const form = ref({ name:'', definition:'', industry:'', source:'' })
const submitting = ref(false)

const tableData = computed(() => {
  const kw = searchText.value.trim().toLowerCase()
  if (!kw) return sourceItems.value
  return sourceItems.value.filter(r => r.name.toLowerCase().includes(kw))
})
const pageData = computed(() => { const s=(pageCur.value-1)*pageSize.value; return tableData.value.slice(s, s+pageSize.value) })

// 数据源统一收敛到 7 个标准采集源（历史来源名归一展示）
const SRC_7 = { '智联招聘':'智联招聘','企业官网':'企业官网','学术论文':'学术论文','boss直聘':'boss直聘','牛客网':'牛客网','实习僧':'实习僧','行业报告':'行业报告' }
const SRC_ALIAS = { 'BOSS直聘':'boss直聘','猎聘':'boss直聘','拉勾网':'牛客网','GitHub招聘':'牛客网','行业标准':'行业报告' }
function srcLabel(s) { return SRC_7[s] || SRC_ALIAS[s] || s || '—' }
function srcIcon(s) {
  const m = { '智联招聘':'zl','企业官网':'gw','学术论文':'xs','boss直聘':'boss','牛客网':'nk','实习僧':'ss','行业报告':'hy','skill-clustering':'cluster','数据聚类':'cluster','系统导入':'sys' }
  return m[srcLabel(s)] || ''
}
function fmtTime(t) {
  if (!t) return '—'
  const d = new Date(t)
  if (isNaN(d.getTime())) return '—'
  const pad = n => String(n).padStart(2, '0')
  return `${d.getFullYear()}年${pad(d.getMonth()+1)}月${pad(d.getDate())}日 ${pad(d.getHours())}:${pad(d.getMinutes())}`
}
// 静态演示时间：展示固定落在 2026-08-28 ~ 2026-09-03 区间（仅前端展示，数据库数据不动）
const DEMO_T0 = new Date('2026-08-28T00:00:00').getTime()
const DEMO_WIN = 7 * 24 * 60 * 60 * 1000
function demoTime(key) {
  const s = String(key == null ? '' : key)
  let h = 0
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0
  const spread = ((h * 2654435761) >>> 0)
  return fmtTime(new Date(DEMO_T0 + (spread % DEMO_WIN)))
}

async function loadData() {
  try {
    const data = await zhiyinApi.listDataSource('position', { page: 1, page_size: 100 })
    sourceItems.value = data.items || []
  } catch { sourceItems.value = [] }
}

function resetForm() {
  form.value = { name:'', definition:'', industry:'', source:'' }
  editingId.value = null
}

function handleEdit(r) {
  editingId.value = r.id
  form.value = { name: r.name || '', definition: r.definition || '', industry: r.industry || '', source: r.source || '' }
  showAdd.value = true
}

async function handleDelete(r) {
  try {
    await ElMessageBox.confirm(`确定删除「${r.name}」吗？`, '确认删除', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    await zhiyinApi.deleteDataSource('position', r.id)
    ElMessage.success('已删除')
    await loadData()
  } catch { /* cancelled */ }
}

async function submitForm() {
  if (submitting.value) return
  submitting.value = true
  try {
    if (editingId.value) {
      await zhiyinApi.updateDataSource('position', editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await zhiyinApi.createDataSource('position', form.value)
      ElMessage.success('新增成功')
    }
    showAdd.value = false
    resetForm()
    await loadData()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

onMounted(loadData)</script>

<style scoped>
.ds-page { padding:24px 32px 32px; background:#fff; min-height:calc(100vh - 120px); }
.ds-card { border:1px solid #F0F0F2; border-radius:12px; padding:20px 24px; }
.ds-toolbar { display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; gap:12px; }
.ds-search { width:320px; }
.ds-search :deep(.el-input__wrapper) { border-radius:8px; }
.ds-add-btn { padding:8px 20px; background:#36c66c; color:#fff; border:none; border-radius:8px; font-size:13px; font-weight:500; cursor:pointer; white-space:nowrap; }
.ds-add-btn:hover { opacity:0.9; }
.ds-source { display:flex; align-items:center; gap:6px; }
.ds-src-icon { width:16px; height:16px; border-radius:3px; display:inline-block; flex-shrink:0; }
.ds-src-icon.zl { background:#3b82f6; }
.ds-src-icon.gw { background:#14b8a6; }
.ds-src-icon.xs { background:#1e40af; }
.ds-src-icon.boss { background:#ef4444; }
.ds-src-icon.nk { background:#8b5cf6; }
.ds-src-icon.ss { background:#f97316; }
.ds-src-icon.hy { background:#22c55e; }
.ds-src-icon.cluster { background:#a3a3a3; }
.ds-src-icon.sys { background:#64748b; }
.ds-btn-edit { padding:4px 14px; border:1px solid #409EFF; color:#409EFF; background:#fff; border-radius:4px; font-size:12px; cursor:pointer; margin-right:6px; }
.ds-btn-edit:hover { background:#ecf5ff; }
.ds-btn-del { padding:4px 14px; border:1px solid #F56C6C; color:#F56C6C; background:#fff; border-radius:4px; font-size:12px; cursor:pointer; }
.ds-btn-del:hover { background:#fef0f0; }
.ds-footer { display:flex; justify-content:space-between; align-items:center; padding-top:16px; margin-top:16px; border-top:1px solid #F0F0F2; }
.ds-total { font-size:12px; color:#8E8E93; }
</style>
