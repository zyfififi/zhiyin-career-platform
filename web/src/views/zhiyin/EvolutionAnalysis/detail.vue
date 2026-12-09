<template>
  <div class="evolution-detail">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">岗位演化路径分析</h1>
        <span class="page-subtitle">Evolution Path Analysis</span>
      </div>
      <div class="header-right">
        <el-button type="warning" round @click="showExport = true">导出报告</el-button>
      </div>
    </div>

    <!-- Main Content: Sidebar + Chart -->
    <div class="main-content">
      <!-- Left Sidebar -->
      <aside class="sidebar">
        <!-- Position Name -->
        <h2 class="position-name">{{ evolutionPosition.name }}</h2>

        <!-- Brief -->
        <p class="brief">{{ evolutionPosition.brief }}</p>

        <!-- Responsibilities -->
        <div class="section">
          <h3 class="section-title">岗位职责</h3>
          <p class="section-content">{{ evolutionPosition.responsibilities }}</p>
        </div>

        <!-- Core Skills -->
        <div class="section">
          <h3 class="section-title">核心技能</h3>
          <div class="tags">
            <el-tag
              v-for="skill in evolutionPosition.coreSkills"
              :key="skill"
              type="danger"
              class="skill-tag"
            >
              {{ skill }}
            </el-tag>
          </div>
        </div>

        <!-- Plus / Optional Skills -->
        <div class="section">
          <h3 class="section-title">进阶/可选项</h3>
          <div class="tags">
            <el-tag
              v-for="skill in evolutionPosition.plusSkills"
              :key="skill"
              type="warning"
              class="skill-tag"
            >
              {{ skill }}
            </el-tag>
          </div>
        </div>

        <!-- Applicable Industries -->
        <div class="section">
          <h3 class="section-title">适用行业</h3>
          <div class="tags">
            <el-tag
              v-for="industry in evolutionPosition.applicableIndustries"
              :key="industry"
              type="success"
              class="skill-tag"
            >
              {{ industry }}
            </el-tag>
          </div>
        </div>

        <!-- Bottom Stats Row -->
        <div class="stats-row">
          <div class="stat-item">
            <span class="stat-value">2.8年</span>
            <span class="stat-label">演化时长</span>
          </div>
          <div class="stat-divider" />
          <div class="stat-item">
            <span class="stat-value">128,456条</span>
            <span class="stat-label">历史数据</span>
          </div>
          <div class="stat-divider" />
          <div class="stat-item">
            <span class="stat-value">15个</span>
            <span class="stat-label">能力阶段</span>
          </div>
          <div class="stat-divider" />
          <div class="stat-item">
            <span class="stat-value">8个</span>
            <span class="stat-label">关键技能</span>
          </div>
          <div class="stat-divider" />
          <div class="stat-item">
            <span class="stat-value">92.4%</span>
            <span class="stat-label">演化完整度</span>
          </div>
        </div>
      </aside>

      <!-- Central Chart Area -->
      <section class="chart-area">
        <div ref="chartRef" class="sankey-chart" />
      </section>
    </div>

    <!-- Export Dialog -->
    <ExportDialog v-model:visible="showExport" />
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { evolutionPosition } from '@/utils/mockData'
import ExportDialog from '@/components/ExportDialog.vue'

const showExport = ref(false)
const chartRef = ref(null)
let chartInstance = null

const categoryColors = ['#909399', '#409EFF', '#67C23A', '#E6A23C', '#F56C2D']

function initChart() {
  if (!chartRef.value) return

  // Destroy any existing instance
  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(chartRef.value)

  const { nodes, links: rawLinks } = evolutionPosition.sankeyData
  const links = rawLinks.map(l => ({...l, lineWidth: Math.max(1, Math.round(Math.sqrt(l.value) * 1.5))}))

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}'
    },
    series: [
      {
        type: 'sankey',
        layout: 'none',
        layoutIterations: 32,
        nodeAlign: 'left',
        data: nodes.map((n) => ({
          ...n,
          itemStyle: {
            color: categoryColors[n.category]
          }
        })),
        links,
        label: {
          show: true,
          fontSize: 11
        },
        lineStyle: {
          color: 'gradient',
          opacity: 0.5
        }
      }
    ]
  }

  chartInstance.setOption(option)

  // Resize handler
  chartInstance.on('finished', () => {
    window.addEventListener('resize', handleResize)
  })
}

function handleResize() {
  if (chartInstance) {
    chartInstance.resize()
  }
}

onMounted(() => {
  nextTick(() => {
    initChart()
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})
</script>

<style scoped>
.evolution-detail {
  padding: 24px;
  min-height: 100%;
  background: #f5f7fa;
}

/* ---- Page Header ---- */
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.page-subtitle {
  font-size: 14px;
  color: #909399;
  letter-spacing: 0.5px;
}

/* ---- Main Content Layout ---- */
.main-content {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

/* ---- Sidebar ---- */
.sidebar {
  width: 280px;
  flex-shrink: 0;
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.position-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px;
}

.brief {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin: 0 0 16px;
}

.section {
  margin-bottom: 16px;
}

.section-title {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}

.section-content {
  font-size: 12px;
  color: #606266;
  line-height: 1.7;
  margin: 0;
  white-space: pre-line;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.skill-tag {
  font-size: 12px;
}

/* ---- Stats Row ---- */
.stats-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  min-width: 0;
}

.stat-value {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  white-space: nowrap;
}

.stat-label {
  font-size: 11px;
  color: #909399;
  margin-top: 2px;
  white-space: nowrap;
}

.stat-divider {
  width: 1px;
  height: 28px;
  background: #ebeef5;
  flex-shrink: 0;
}

/* ---- Chart Area ---- */
.chart-area {
  flex: 1;
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  min-height: 600px;
}

.sankey-chart {
  width: 100%;
  height: 600px;
}
</style>
