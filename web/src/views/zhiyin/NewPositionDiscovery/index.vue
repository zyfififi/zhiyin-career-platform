<template>
  <div class="new-position-discovery">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">新岗位发现</h1>
        <span class="page-subtitle">基于海量招聘数据智能识别未来新兴岗位</span>
      </div>
      <div class="header-right">
        <span class="update-time">数据更新时间 2026-07-18</span>
        <el-button type="warning" round size="default">
          <el-icon class="btn-icon"><Refresh /></el-icon>
          重新分析
        </el-button>
      </div>
    </div>

    <!-- Position Card Grid -->
    <el-row :gutter="16">
      <el-col
        v-for="item in paginatedData"
        :key="item.id"
        :span="12"
        class="card-col"
      >
        <div class="position-card card" @click="goToDetail(item)">
          <div class="card-icon-wrapper">
            <el-icon :size="40" class="card-icon">
              <component :is="iconMap[item.icon]" />
            </el-icon>
          </div>
          <div class="card-body">
            <h3 class="position-name">{{ item.name }}</h3>
            <div class="star-row">
              <el-rate
                v-model="item.stars"
                disabled
                show-score
                text-color="#ff9900"
                score-template="{value}"
                class="position-stars"
              />
            </div>
            <div class="card-meta">
              <span class="develop-year">发展时间 {{ item.developYear }}</span>
              <span class="data-count">{{ item.dataCount }}条</span>
            </div>
            <div class="core-skills">
              <el-tag
                v-for="skill in item.coreSkills"
                :key="skill"
                type="warning"
                plain
                size="small"
                class="skill-tag"
              >
                {{ skill }}
              </el-tag>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- Pagination Section -->
    <div class="pagination-wrapper">
      <span class="total-text">共发现 {{ totalCount }} 个新岗位</span>
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="totalCount"
        layout="prev, pager, next"
        background
        small
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, markRaw, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { zhiyinApi } from '@/apis/zhiyin_api'
import {
  Cpu,
  Operation,
  EditPen,
  DataBoard,
  Monitor,
  Link,
  Iphone,
  TrendCharts,
  Lock,
  Cloudy,
  MagicStick,
  Search,
  Refresh
} from '@element-plus/icons-vue'

const router = useRouter()

// Icon mapping: string -> Element Plus icon component
const iconMap = {
  Cpu: markRaw(Cpu),
  Operation: markRaw(Operation),
  EditPen: markRaw(EditPen),
  DataBoard: markRaw(DataBoard),
  Monitor: markRaw(Monitor),
  Link: markRaw(Link),
  Iphone: markRaw(Iphone),
  TrendCharts: markRaw(TrendCharts),
  Lock: markRaw(Lock),
  Cloudy: markRaw(Cloudy),
  MagicStick: markRaw(MagicStick),
  Search: markRaw(Search)
}

const allPositions = ref([])
const iconList = Object.keys(iconMap)
const currentPage = ref(1)
const pageSize = ref(6)
const totalCount = computed(() => allPositions.value.length)

function enrichPosition(pos, idx) {
  const heat = pos.heat || 0
  return { ...pos, icon: iconList[idx % iconList.length], stars: Math.min(5, Math.round(heat / 20)), developYear: pos.discoverTime ? pos.discoverTime.slice(0,4) : '2026', dataCount: heat * 10, coreSkills: (pos.coreSkills || []).slice(0,4) }
}

const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return allPositions.value.slice(start, start + pageSize.value)
})

const goToDetail = (row) => {
  router.push({ path: '/evolution-detail', query: { id: row.id } })
}

onMounted(async () => {
  try {
    const data = await zhiyinApi.listPositions({ page: 1, page_size: 100 })
    allPositions.value = (data.items || []).map((p, i) => enrichPosition(p, i))
  } catch { allPositions.value = [] }
})
</script>

<style scoped>
.new-position-discovery {
  max-width: 1400px;
  margin: 0 auto;
  padding-bottom: 40px;
}

/* ===== Page Header ===== */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 12px;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: #303133;
  margin: 0;
  line-height: 1.4;
}

.page-subtitle {
  font-size: 13px;
  color: #909399;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.update-time {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
}

.btn-icon {
  margin-right: 4px;
}

/* ===== Card Grid ===== */
.card-col {
  margin-bottom: 16px;
}

.position-card {
  display: flex;
  gap: 20px;
  padding: 24px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.position-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.card-icon-wrapper {
  width: 72px;
  height: 72px;
  border-radius: 16px;
  background: linear-gradient(135deg, #FFF0E8 0%, #FFE4D6 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.card-icon {
  color: #F56C2D;
}

.card-body {
  flex: 1;
  min-width: 0;
}

.position-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px 0;
  line-height: 1.4;
}

.star-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.position-stars {
  :deep(.el-rate__icon) {
    font-size: 14px;
    margin-right: 2px;
  }
  :deep(.el-rate__text) {
    font-size: 12px;
    margin-left: 4px;
  }
}

.card-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 10px;
}

.develop-year {
  font-size: 12px;
  color: #909399;
  background: #F5F7FA;
  padding: 2px 10px;
  border-radius: 4px;
}

.data-count {
  font-size: 13px;
  color: #F56C2D;
  font-weight: 600;
}

.core-skills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.skill-tag {
  font-size: 11px;
}

/* ===== Pagination ===== */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 8px;
  padding: 20px 0;
}

.total-text {
  font-size: 13px;
  color: #606266;
  white-space: nowrap;
}
</style>
