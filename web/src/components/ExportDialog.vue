<template>
  <el-dialog
    v-model="visible"
    title="导出赛题报告"
    width="520px"
    :close-on-click-modal="false"
  >
    <div class="export-body">
      <div class="format-switch">
        <span class="format-label">导出格式：</span>
        <el-radio-group v-model="exportFormat">
          <el-radio-button value="PDF">PDF</el-radio-button>
          <el-radio-button value="Word">Word</el-radio-button>
        </el-radio-group>
      </div>
      <div class="export-items">
        <el-checkbox v-model="checkAll" :indeterminate="isIndeterminate" @change="handleCheckAllChange">
          全选
        </el-checkbox>
        <el-divider />
        <el-checkbox-group v-model="checkedItems" @change="handleCheckedChange">
          <el-checkbox v-for="item in exportOptions" :key="item.value" :value="item.value" class="export-checkbox">
            {{ item.label }}
          </el-checkbox>
        </el-checkbox-group>
      </div>
    </div>
    <template #footer>
      <el-button @click="visible = false" round>取消</el-button>
      <el-button type="primary" @click="handleExport" round>生成并导出</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

const visible = defineModel('visible', { type: Boolean, default: false })

const exportFormat = ref('PDF')
const exportOptions = [
  { label: '岗位技能来源演化图', value: 'evolution' },
  { label: '薪酬、供求、能力热力图', value: 'heatmap' },
  { label: '原始数据与维度索引', value: 'data' },
  { label: '时序、概率与加权对比记录', value: 'timeline' },
  { label: '多岗交叉竞争人才画像记录', value: 'talent' }
]
const checkedItems = ref(exportOptions.map(o => o.value))
const checkAll = ref(true)
const isIndeterminate = ref(false)

const handleCheckAllChange = (val) => {
  checkedItems.value = val ? exportOptions.map(o => o.value) : []
  isIndeterminate.value = false
}

const handleCheckedChange = (value) => {
  const checkedCount = value.length
  checkAll.value = checkedCount === exportOptions.length
  isIndeterminate.value = checkedCount > 0 && checkedCount < exportOptions.length
}

const handleExport = () => {
  if (checkedItems.value.length === 0) {
    ElMessage.warning('请至少选择一项导出内容')
    return
  }
  ElMessage.success(`报告正在生成，格式：${exportFormat.value}，共${checkedItems.value.length}项内容`)
  visible.value = false
}
</script>

<style scoped>
.export-body {
  padding: 0 4px;
}
.format-switch {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}
.format-label {
  font-size: 14px;
  color: #606266;
  white-space: nowrap;
}
.export-items {
  padding: 4px 0;
}
.export-checkbox {
  display: flex;
  margin-bottom: 12px;
  margin-left: 0 !important;
  width: 100%;
}
.export-checkbox:last-child {
  margin-bottom: 0;
}
.el-divider {
  margin: 12px 0;
}
</style>
