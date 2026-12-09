<template>
  <div class="ds-page">
    <div class="ds-card">
      <div class="ds-toolbar">
        <el-input v-model="searchText" placeholder="请输入用户名 / 手机号 / 邮箱关键词" clearable size="default" prefix-icon="Search" class="ds-search" />
        <button class="ds-add-btn" @click="showAdd=true">+ 新增用户</button>
      </div>
      <el-table :data="pageData" stripe style="width:100%" size="default">
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column label="账号角色" width="110">
          <template #default="{row}"><span class="ds-role-tag" :class="row.role==='HR'?'hr':'user'">{{ row.role }}</span></template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="email" label="邮箱" min-width="180" show-overflow-tooltip />
        <el-table-column prop="company" label="所属公司" width="140" show-overflow-tooltip />
        <el-table-column label="注册来源" width="120">
          <template #default="{row}">{{ srcLabel(row.source) }}</template>
        </el-table-column>
        <el-table-column label="注册时间" width="140">
          <template #default="{row}">{{ fmtTime(row.registerTime) }}</template>
        </el-table-column>
        <el-table-column label="最后登录" width="140">
          <template #default="{row}">{{ demoTime(row.id) }}</template>
        </el-table-column>
        <el-table-column label="账号状态" width="110">
          <template #default="{row}"><span class="ds-status-tag" :class="row.status">{{ row.status }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="170" fixed="right">
          <template #default="{row}"><button class="ds-btn-edit" @click="handleEdit(row)">编辑</button><button class="ds-btn-del" @click="handleDelete(row)">删除</button></template>
        </el-table-column>
      </el-table>
      <div class="ds-footer"><span class="ds-total">共 {{ tableData.length }} 条</span><el-pagination v-model:current-page="pageCur" v-model:page-size="pageSize" :page-sizes="[5,10,20]" :total="tableData.length" layout="sizes, prev, pager, next" background small /></div>
    </div>
    <el-dialog v-model="showAdd" :title="editingId ? '编辑用户' : '新增用户'" :width="520" :close-on-click-modal="false" @closed="resetForm">
      <el-form :model="form" label-width="90px">
        <el-form-item label="用户名"><el-input v-model="form.username" placeholder="请输入用户名" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="form.phone" placeholder="请输入手机号" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" placeholder="请输入邮箱" /></el-form-item>
        <el-form-item label="所属公司"><el-input v-model="form.company" placeholder="请输入所属公司" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="showAdd=false">取消</el-button><el-button type="primary" @click="submitForm">确定</el-button></template>
    </el-dialog>
  </div>
</template>
<script setup>
defineOptions({ name: 'ZhiyinDataSourceUser' })
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { zhiyinApi } from '@/apis/zhiyin_api'
const sourceItems = ref([])
const searchText=ref(''); const pageCur=ref(1); const pageSize=ref(10); const showAdd=ref(false)
const editingId=ref(null); const submitting=ref(false)
const form=ref({username:'',phone:'',email:'',company:''})
const tableData=computed(()=>{const k=searchText.value.trim().toLowerCase();return !k?sourceItems.value:sourceItems.value.filter(r=>r.username.toLowerCase().includes(k)||r.phone.includes(k))})
const pageData=computed(()=>{const s=(pageCur.value-1)*pageSize.value;return tableData.value.slice(s,s+pageSize.value)})
// 注册来源统一收敛到 7 个标准采集源（历史来源名归一展示）
function srcLabel(s){const m={'智联招聘':'智联招聘','企业官网':'企业官网','学术论文':'学术论文','boss直聘':'boss直聘','牛客网':'牛客网','实习僧':'实习僧','行业报告':'行业报告','BOSS直聘':'boss直聘','猎聘':'boss直聘','拉勾网':'牛客网','GitHub招聘':'牛客网','行业标准':'行业报告','微信小程序':'牛客网','抖音':'牛客网','知乎':'学术论文','今日头条':'行业报告','邮件邀请':'企业官网'};return m[s]||s||'—'}

async function loadData() {
  try { const data = await zhiyinApi.listDataSource('user', { page:1, page_size:100 }); sourceItems.value = data.items || [] }
  catch { sourceItems.value = [] }
}
function fmtTime(t){if(!t)return '—';const d=new Date(t);if(isNaN(d.getTime()))return '—';const pad=n=>String(n).padStart(2,'0');return `${d.getFullYear()}年${pad(d.getMonth()+1)}月${pad(d.getDate())}日 ${pad(d.getHours())}:${pad(d.getMinutes())}`}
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
function resetForm() { form.value={username:'',phone:'',email:'',company:''}; editingId.value=null }

function handleEdit(r) {
  editingId.value=r.id; form.value={ username:r.username||'', phone:r.phone||'', email:r.email||'', company:r.company||'' }; showAdd.value=true
}
async function handleDelete(r) {
  try {
    await ElMessageBox.confirm(`确定删除「${r.username}」吗？`,'确认删除',{confirmButtonText:'确定',cancelButtonText:'取消',type:'warning'})
    await zhiyinApi.deleteDataSource('user', r.id); ElMessage.success('已删除'); await loadData()
  } catch { /* cancelled */ }
}
async function submitForm() {
  if (submitting.value) return; submitting.value=true
  try {
    if (editingId.value) { await zhiyinApi.updateDataSource('user', editingId.value, form.value); ElMessage.success('更新成功') }
    else { await zhiyinApi.createDataSource('user', form.value); ElMessage.success('新增成功') }
    showAdd.value=false; resetForm(); await loadData()
  } catch(e) { ElMessage.error(e?.response?.data?.detail||'操作失败') }
  finally { submitting.value=false }
}

onMounted(loadData)</script>
<style scoped>
.ds-page{padding:24px 32px 32px;background:#fff;min-height:calc(100vh - 120px)}
.ds-card{border:1px solid #F0F0F2;border-radius:12px;padding:20px 24px}
.ds-toolbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;gap:12px}
.ds-search{width:360px}.ds-search :deep(.el-input__wrapper){border-radius:8px}
.ds-add-btn{padding:8px 20px;background:#36c66c;color:#fff;border:none;border-radius:8px;font-size:13px;font-weight:500;cursor:pointer;white-space:nowrap}
.ds-add-btn:hover{opacity:0.9}
.ds-role-tag{display:inline-block;padding:2px 10px;border-radius:4px;font-size:12px;font-weight:500}
.ds-role-tag.hr{background:#FFF0E0;color:#F2A23C}
.ds-role-tag.user{background:#E8F4FD;color:#409EFF}
.ds-status-tag{display:inline-block;padding:2px 10px;border-radius:4px;font-size:12px;font-weight:500}
.ds-status-tag.正常{background:#E8F5E9;color:#67C23A}
.ds-status-tag.已禁用{background:#FFF0F0;color:#F56C6C}
.ds-btn-edit{padding:4px 14px;border:1px solid #409EFF;color:#409EFF;background:#fff;border-radius:4px;font-size:12px;cursor:pointer;margin-right:6px}
.ds-btn-edit:hover{background:#ecf5ff}
.ds-btn-del{padding:4px 14px;border:1px solid #F56C6C;color:#F56C6C;background:#fff;border-radius:4px;font-size:12px;cursor:pointer}
.ds-btn-del:hover{background:#fef0f0}
.ds-footer{display:flex;justify-content:space-between;align-items:center;padding-top:16px;margin-top:16px;border-top:1px solid #F0F0F2}
.ds-total{font-size:12px;color:#8E8E93}
</style>
