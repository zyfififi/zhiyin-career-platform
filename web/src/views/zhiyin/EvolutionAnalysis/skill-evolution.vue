<template>
  <div class="skill-evolution">
    <!-- 空态 -->
    <div v-if="!hasData" class="empty-page">
      <h3>暂无数据</h3>
      <p>请从「岗位发现」页面选择具体岗位查看技能演化</p>
      <el-button type="primary" round @click="$router.push('/zhiyin/position-discovery')">前往岗位发现</el-button>
    </div>

    <template v-else>
      <!-- Page Header -->
      <div class="page-header">
        <div class="header-left">
          <h1 class="page-title">{{ skillData.positionName }} · 岗位技能动态演化</h1>
          <span class="page-subtitle">Skill Evolution Sankey</span>
        </div>
        <div class="header-right">
          <div class="time-filter">
            <span class="filter-label">时间范围：</span>
            <span class="filter-value">{{ skillData.timeline[0] }} - {{ skillData.timeline[skillData.timeline.length - 1] }}</span>
          </div>
          <el-button type="warning" round @click="showExport = true">导出报告</el-button>
        </div>
      </div>

      <!-- Chart Card -->
      <div class="chart-card">
        <EvolutionSankey
          ref="sankeyRef"
          mode="skill"
          :data="skillData"
          height="780px"
        />

        <!-- Custom Legend -->
        <div class="chart-legend">
          <div class="legend-item">
            <span class="legend-dot dot-new" />
            <span class="legend-label">新增技能</span>
          </div>
          <div class="legend-item">
            <span class="legend-dot dot-kept" />
            <span class="legend-label">保持技能</span>
          </div>
          <div class="legend-item">
            <span class="legend-dot dot-deleted" />
            <span class="legend-label">衰退技能</span>
          </div>
          <div class="legend-item">
            <span class="legend-band" />
            <span class="legend-label">技能演化路径</span>
          </div>
        </div>
      </div>

      <!-- Export Dialog -->
      <ExportDialog v-model:visible="showExport" />
    </template>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { zhiyinApi } from '@/apis/zhiyin_api'
import EvolutionSankey from '@/components/EvolutionSankey.vue'
import ExportDialog from '@/components/ExportDialog.vue'

const route = useRoute()
const showExport = ref(false)
const sankeyRef = ref(null)
const skillData = ref(null)

async function loadSkillData() {
  const name = route.query.name
  if (!name) { skillData.value = null; return }
  try {
    const positions = await zhiyinApi.listPositions({ keyword: name, page: 1, page_size: 100 })
    const position = (positions.items || []).find(item => item.name === name) || positions.items?.[0]
    skillData.value = position ? await zhiyinApi.getSkillEvolution(position.id) : null
  } catch {
    skillData.value = null
  }
}

const hasData = computed(() => skillData.value !== null)

function handleResize() { sankeyRef.value?.resize?.() }

onMounted(async () => {
  await loadSkillData()
  window.addEventListener('resize', handleResize)
})

watch(() => route.query, async () => { await loadSkillData() }, { deep: true })
</script>

<style scoped>
.skill-evolution { padding: 24px; min-height: 100%; background: #f5f7fa; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.header-left { display: flex; align-items: baseline; gap: 12px; }
.page-title { font-size: 24px; font-weight: 600; color: #303133; margin: 0; }
.page-subtitle { font-size: 14px; color: #909399; letter-spacing: 0.5px; }
.header-right { display: flex; align-items: center; gap: 20px; }
.time-filter { display: flex; align-items: center; gap: 6px; }
.filter-label { font-size: 13px; color: #909399; }
.filter-value { font-size: 14px; font-weight: 600; color: #303133; }
.chart-card { background: #fff; border-radius: 8px; padding: 24px 20px 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.chart-legend { display: flex; align-items: center; justify-content: center; gap: 28px; padding-top: 14px; margin-top: 4px; border-top: 1px solid #f2f3f5; }
.legend-item { display: flex; align-items: center; gap: 6px; }
.legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dot-new { background: #7DAF82; }
.dot-kept { background: #8BA8B7; }
.dot-deleted { background: #C4918A; }
.legend-band { display: inline-block; width: 28px; height: 6px; border-radius: 3px; background: linear-gradient(90deg, #8BA8B7, #9CB8A0); flex-shrink: 0; }
.legend-label { font-size: 13px; color: #606266; white-space: nowrap; }
.empty-page { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 80px 20px; text-align: center; }
.empty-page h3 { font-size: 18px; color: #303133; margin: 16px 0 8px; }
.empty-page p { font-size: 14px; color: #909399; margin: 0 0 24px; }
</style>
