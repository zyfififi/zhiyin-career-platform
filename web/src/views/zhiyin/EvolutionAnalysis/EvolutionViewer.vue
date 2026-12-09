<template>
  <div class="evolution-viewer">
    <div class="ev-layout">
      <!-- 左侧可折叠边栏：岗位定义信息 -->
      <aside
        class="ev-sidebar card"
        :class="{ collapsed: sidebarCollapsed }"
      >
        <button class="sidebar-toggle" @click="sidebarCollapsed = !sidebarCollapsed" :title="sidebarCollapsed ? '展开边栏' : '折叠边栏'">
          <el-icon><component :is="sidebarCollapsed ? Expand : Fold" /></el-icon>
        </button>
        <div v-if="!sidebarCollapsed" class="sidebar-body">
          <div class="sidebar-section">
            <span class="section-label">岗位定义信息</span>
          </div>
          <div class="sidebar-section">
            <div class="sidebar-pos-name">{{ evolutionData?.name }}</div>
          </div>
          <div class="sidebar-section">
            <h4>岗位简介</h4>
            <p class="sidebar-text">{{ evolutionData?.brief || '—' }}</p>
          </div>
          <div class="sidebar-section">
            <h4>岗位职责</h4>
            <ul class="duty-list">
              <li v-for="(item, idx) in (evolutionData?.responsibilitiesList || [])" :key="idx">{{ item }}</li>
            </ul>
          </div>
          <div class="sidebar-section">
            <h4>核心技能</h4>
            <div class="tag-group">
              <span v-for="s in (evolutionData?.coreSkills || [])" :key="s" class="tag tag-core">{{ s }}</span>
            </div>
          </div>
          <div class="sidebar-section">
            <h4>加分技能</h4>
            <div class="tag-group">
              <span v-for="s in (evolutionData?.plusSkills || [])" :key="s" class="tag tag-plus">{{ s }}</span>
            </div>
          </div>
          <div class="sidebar-section" style="border-bottom:none;margin-bottom:0;padding-bottom:0;">
            <h4>行业应用</h4>
            <div class="tag-group">
              <span v-for="i in (evolutionData?.industries || [])" :key="i" class="tag tag-industry">{{ i }}</span>
            </div>
          </div>
        </div>
      </aside>

      <!-- 右侧主区域 -->
      <div class="ev-main">
        <div class="sankey-container card">
          <!-- 顶部工具栏 + 图例 -->
          <div class="ea-toolbar" :class="{ 'is-hidden': topHidden }">
            <div class="tb-row">
              <div class="tb-left">
                <h2 class="ea-title">
                  <template v-if="isSkillMode">
                    岗位技能演化分析 <span class="ea-en-title">Skill Evolution · 2023-2026</span>
                  </template>
                  <template v-else>
                    岗位演化路径分析 <span class="ea-en-title">Evolution Path Analysis</span>
                  </template>
                </h2>
                <span class="ea-subtitle">
                  {{ isSkillMode
                      ? '按年度展示该岗位技能清单的演化轨迹'
                      : '从传统岗位到新兴岗位的能力融合演化路径' }}
                </span>
              </div>
              <div class="tb-right">
                <span class="ea-date">{{ evolutionData?.stats?.startDate || '' }} - {{ evolutionData?.stats?.endDate || '' }}</span>
                <button
                  v-if="triggered"
                  class="toolbar-toggle"
                  :title="topHidden ? '展开工具栏' : '折叠工具栏'"
                  @click="topHidden = !topHidden"
                >
                  <el-icon><component :is="topHidden ? ArrowDown : ArrowUp" /></el-icon>
                </button>
              </div>
            </div>
            <!-- 图例：技能模式 4 列 / 岗位模式 3 列 -->
            <div class="legend-bar" v-if="isSkillMode">
              <span class="legend-item"><span class="legend-dot" style="background:#67C23A"></span>新增</span>
              <span class="legend-item"><span class="legend-dot" style="background:#409EFF"></span>保持</span>
              <span class="legend-item"><span class="legend-dot" style="background:#9B59B6"></span>修改</span>
              <span class="legend-item"><span class="legend-dot" style="background:#F56C6C"></span>删除</span>
            </div>
            <div class="legend-bar" v-else>
              <span class="legend-item"><span class="legend-dot" style="background:#409EFF"></span>传统岗位</span>
              <span class="legend-item"><span class="legend-dot" style="background:#67C23A"></span>核心技能</span>
              <span class="legend-item"><span class="legend-dot" style="background:#F56C2D"></span>新兴岗位</span>
            </div>
          </div>

          <div v-if="loading" class="ev-loading">
            <p>正在加载{{ isSkillMode ? '技能' : '岗位' }}演化数据…</p>
          </div>

          <!-- 岗位模式：桑基图 -->
          <template v-else-if="!isSkillMode">
            <div
              v-if="!evolutionData?.sankeyData?.nodes?.length"
              class="sankey-empty"
            >
              <el-icon :size="40" color="#C0C4CC"><InfoFilled /></el-icon>
              <p>该岗位暂无关联的前置岗位技能数据</p>
              <span>请确认岗位是否已配置核心技能，或联系管理员补充 skill-clustering 数据</span>
            </div>
            <div v-else ref="chartWrapRef" class="chart-wrap">
              <EvolutionSankey
                ref="sankeyRef"
                :data="evolutionData"
                height="100%"
                @interact="onChartInteract"
              />
              <button class="sankey-reset" title="还原商机图" @click="sankeyRef?.restore?.()">
                <el-icon><RefreshLeft /></el-icon>
                <span>还原</span>
              </button>
            </div>
          </template>

          <!-- 技能模式：年份大框图 -->
          <template v-else>
            <div
              v-if="!skillEvolutionData || !(skillEvolutionData.timeline || []).length"
              class="sankey-empty"
            >
              <el-icon :size="40" color="#C0C4CC"><InfoFilled /></el-icon>
              <p>该岗位暂无 2023-2026 技能演化数据</p>
              <span>请确认该岗位是否已配置 evolution.timeline</span>
            </div>
            <div v-else ref="chartWrapRef" class="chart-wrap">
              <SkillEvolutionChart
                ref="skillChartRef"
                :timeline="skillEvolutionData.timeline"
                :skills="skillEvolutionData.skills"
                :links="skillEvolutionData.links || []"
                :add-nodes="skillEvolutionData.addNodes || {}"
                :delete-nodes="skillEvolutionData.deleteNodes || {}"
                @interact="onChartInteract"
              />
              <button class="sankey-reset" title="还原布局" @click="skillChartRef?.reset?.()">
                <el-icon><RefreshLeft /></el-icon>
                <span>还原</span>
              </button>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 边角拉手 -->
    <button
      v-show="sidebarCollapsed"
      class="peek-handle peek-left"
      @mouseenter="sidebarCollapsed = false"
      title="展开岗位定义信息"
    >
      <el-icon><Expand /></el-icon>
      <span>岗位定义</span>
    </button>
    <button
      v-show="topHidden"
      class="peek-handle peek-top"
      @mouseenter="topHidden = false"
      :title="isSkillMode ? '展开岗位技能演化分析' : '展开岗位演化路径分析'"
    >
      <el-icon><ArrowDown /></el-icon>
      <span>{{ isSkillMode ? '技能演化' : '路径分析' }}</span>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  InfoFilled, Expand, Fold, ArrowDown, ArrowUp, RefreshLeft
} from '@element-plus/icons-vue'
import { zhiyinApi } from '@/apis/zhiyin_api'
import EvolutionSankey from '@/components/EvolutionSankey.vue'
import SkillEvolutionChart from '@/components/SkillEvolutionChart.vue'

const route = useRoute()
// mode=skill → 技能演化分析；否则岗位演化分析
const isSkillMode = computed(() => route.query.mode === 'skill')

const evolutionData = ref(null)              // 岗位模式数据（getPositionEvolution）
const skillEvolutionData = ref(null)         // 技能模式数据（getSkillEvolution）
const loading = ref(true)
const chartWrapRef = ref(null)
const sankeyRef = ref(null)
const skillChartRef = ref(null)

// 「进入页面只触发一次」的让位动效
const sidebarCollapsed = ref(false)
const topHidden = ref(false)
const triggered = ref(false)

function resizeActive() {
  if (isSkillMode.value) skillChartRef.value?.resize?.()
  else sankeyRef.value?.resize?.()
}

function onChartInteract() {
  if (triggered.value) return
  triggered.value = true
  sidebarCollapsed.value = true
  topHidden.value = true
  nextTick(() => resizeActive())
}

// 每次进入 viewer（无论是首次还是从其他岗位跳转）都进入"让位后"状态
// 让桑基图（尤其是最左侧「演化相似度」老岗位卡片）一渲染即完整可见，
// 避免"先展开 sidebar/toolbar → 再让位"的卡顿
function resetAutoCollapse() {
  sidebarCollapsed.value = true
  topHidden.value = true
  triggered.value = true
  nextTick(() => resizeActive())
}
// 路由 query 变化时，重置动效 + 重新加载数据
// （vue-router 对同一路由复用组件实例，仅靠 onMounted 不会重新请求）
watch(() => [route.query.id, route.query.name, route.query.mode], () => {
  resetAutoCollapse()
  loadEvolution()
})

// 左侧栏 / 顶部工具栏折叠状态变化时，让图表重新适配宽度，避免右侧白框
watch([sidebarCollapsed, topHidden], () => {
  setTimeout(() => resizeActive(), 320)
})

async function loadEvolution() {
  loading.value = true
  const id = route.query.id
  const name = route.query.name
  if (!id && !name) {
    loading.value = false
    ElMessage.warning('请先在岗位演化搜索页选择岗位')
    return
  }
  try {
    // 统一用 id/name 解析出 positionId
    let positionId = id
    if (!positionId) {
      const data = await zhiyinApi.listPositions({ keyword: name, page: 1, page_size: 100 })
      const pos = (data.items || []).find(p => p.name === name) || (data.items || [])[0]
      if (!pos) throw new Error('未找到岗位')
      positionId = pos.id
    }

    if (isSkillMode.value) {
      skillEvolutionData.value = await zhiyinApi.getSkillEvolution(positionId)
      // 用 evolution 接口再补一次岗位定义（brief / responsibilitiesList / industries），
      // 确保 sidebar 任何时候都有数据，不依赖单一接口字段差异
      try {
        evolutionData.value = await zhiyinApi.getPositionEvolution(positionId)
      } catch {
        evolutionData.value = { name: skillEvolutionData.value.positionName || name }
      }
    } else {
      evolutionData.value = await zhiyinApi.getPositionEvolution(positionId)
      skillEvolutionData.value = null
    }
    // 进入页面直接进入"让位后"状态：sidebar 折叠 + 顶部工具栏折叠
    // 这样桑基图（尤其是最左侧「演化相似度」老岗位卡片）一渲染出来就有完整横向空间，
    // 不会被 sidebar/toolbar 挡住；用户需要看岗位定义 / 工具栏时可点边角拉手展开。
    sidebarCollapsed.value = true
    topHidden.value = true
    triggered.value = true
  } catch (e) {
    ElMessage.error(`${isSkillMode.value ? '技能' : '岗位'}演化数据加载失败`)
  } finally {
    loading.value = false
  }
}

let resizeObserver = null
onMounted(() => {
  loadEvolution()
  if (chartWrapRef.value && typeof ResizeObserver !== 'undefined') {
    resizeObserver = new ResizeObserver(() => resizeActive())
    resizeObserver.observe(chartWrapRef.value)
  }
})
onUnmounted(() => { resizeObserver?.disconnect() })
</script>

<style scoped>
.evolution-viewer {
  width: 100%;
  height: 100%;
  min-height: 100%;
  padding: 0 12px;
  box-sizing: border-box;
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 进入页面后的让位动效 */
.ev-sidebar {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: saturate(140%) blur(14px);
  -webkit-backdrop-filter: saturate(140%) blur(14px);
  border: 1px solid rgba(235, 238, 245, 0.7);
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.04),
    0 8px 24px rgba(15, 23, 42, 0.06);
  transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1), width 0.5s cubic-bezier(0.22, 1, 0.36, 1), padding 0.5s ease, box-shadow 0.3s ease;
}
.ev-sidebar:hover {
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.04),
    0 12px 32px rgba(15, 23, 42, 0.08);
}
.ev-sidebar.collapsed { background: rgba(255, 255, 255, 0.92); }

.ea-toolbar {
  overflow: hidden;
  max-height: 200px;
  transition: max-height 0.5s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.4s ease, padding 0.5s ease, margin 0.5s ease;
  transform-origin: top center;
}
.ea-toolbar.is-hidden {
  max-height: 0;
  opacity: 0;
  padding-top: 0;
  padding-bottom: 0;
  margin: 0;
  pointer-events: none;
}

/* 边角拉手 */
.peek-handle {
  position: absolute;
  z-index: 5;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: saturate(160%) blur(12px);
  -webkit-backdrop-filter: saturate(160%) blur(12px);
  border: 1px solid rgba(235, 238, 245, 0.8);
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.06),
    0 8px 20px rgba(15, 23, 42, 0.08);
  color: #606266;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  padding: 8px 12px;
  border-radius: 999px;
  transition: transform 0.25s ease, box-shadow 0.25s ease, color 0.2s ease, border-color 0.2s ease;
}
.peek-handle:hover {
  color: #F56C2D;
  border-color: rgba(245, 108, 45, 0.5);
  box-shadow:
    0 2px 4px rgba(245, 108, 45, 0.12),
    0 12px 28px rgba(245, 108, 45, 0.2);
  transform: translateY(-1px);
}
.peek-handle span { white-space: nowrap; }
.peek-left {
  left: 10px;
  top: 50%;
  transform: translateY(-50%);
  writing-mode: vertical-rl;
  padding: 14px 8px;
}
.peek-left:hover { transform: translateY(-50%) translateX(2px); }
.peek-left span { writing-mode: vertical-rl; }
.peek-top {
  top: 10px;
  left: 50%;
  transform: translateX(-50%);
}
.peek-top:hover { transform: translateX(-50%) translateY(2px); }

/* 布局 */
.ev-layout { flex: 1; display: flex; gap: 10px; min-height: 0; align-items: stretch; }
.ev-main { flex: 1; display: flex; flex-direction: column; min-width: 0; min-height: 0; height: 100%; }

/* 左侧边栏 */
.ev-sidebar {
  width: 260px;
  flex-shrink: 0;
  padding: 0;
  margin-top: 0;
  display: flex;
  flex-direction: column;
  transition: width 0.5s cubic-bezier(0.22, 1, 0.36, 1), padding 0.5s ease;
  height: 100%;
  max-height: 100%;
  min-height: 0;
  overflow: hidden;
}
.ev-sidebar.collapsed { width: 14px; padding: 0; }
.ev-sidebar.collapsed .sidebar-toggle { display: none; }
.sidebar-toggle {
  position: absolute;
  top: 12px;
  right: 8px;
  background: #fff;
  border: 1px solid #EBEEF5;
  border-radius: 6px;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #909399;
  z-index: 2;
}
.sidebar-toggle:hover { color: #F56C2D; border-color: #F56C2D; }
.ev-sidebar.collapsed .sidebar-toggle { position: static; }
.sidebar-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px;
  box-sizing: border-box;
  scrollbar-width: thin;
}
.sidebar-body::-webkit-scrollbar { width: 6px; }
.sidebar-body::-webkit-scrollbar-thumb { background: #DCDFE6; border-radius: 3px; }
.sidebar-body::-webkit-scrollbar-thumb:hover { background: #C0C4CC; }

.sidebar-section { margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1px solid #F5F5F5; }
.section-label { font-size: 13px; color: #F56C2D; background: #FFF0E8; padding: 3px 12px; border-radius: 8px; font-weight: 500; display: inline-block; }
.sidebar-pos-name { font-size: 28px; font-weight: 800; color: #F56C2D; margin-top: 10px; line-height: 1.2; }
.sidebar-section h4 { font-size: 15px; font-weight: 600; color: #303133; margin: 0 0 8px 0; }
.sidebar-text { font-size: 15px; color: #606266; line-height: 1.7; margin: 0; }
.duty-list { margin: 0; padding-left: 18px; font-size: 15px; color: #606266; line-height: 1.8; }
.duty-list li { list-style: disc; margin-bottom: 4px; }
.tag-group { display: flex; flex-wrap: wrap; gap: 6px; }
.tag { font-size: 13px; padding: 4px 12px; border-radius: 12px; white-space: nowrap; font-weight: 500; }
.tag-core { background: #FFF0E8; color: #F56C2D; }
.tag-plus { background: #E8F5E9; color: #67C23A; }
.tag-industry { background: #E3F2FD; color: #409EFF; }

/* 右侧主区 */
.card { background: #fff; border-radius: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04), 0 6px 18px rgba(15, 23, 42, 0.05); }

.sankey-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 0;
  margin-bottom: 0;
  overflow: hidden;
}
.ea-toolbar { padding: 20px 24px 0; }
.tb-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.tb-left { display: flex; flex-direction: column; gap: 2px; }
.ea-title { font-size: 24px; font-weight: 700; color: #303133; margin: 0; }
.ea-en-title { font-size: 13px; color: #909399; font-weight: 400; letter-spacing: 0.3px; margin-left: 6px; }
.ea-subtitle { font-size: 15px; color: #909399; margin-top: 4px; }
.tb-right { display: flex; align-items: center; gap: 10px; }
.ea-date { font-size: 14px; color: #909399; }
.toolbar-toggle {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid #EBEEF5;
  background: rgba(255, 255, 255, 0.9);
  color: #909399;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  flex-shrink: 0;
}
.toolbar-toggle:hover { color: #F56C2D; border-color: #F56C2D; }
.legend-bar { display: flex; gap: 24px; padding: 12px 0 16px; border-bottom: 1px solid #F0F0F0; margin-bottom: 10px; }
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 14px; color: #606266; }
.legend-dot { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; }
.chart-wrap { flex: 1; min-height: 0; padding: 4px 8px 8px; position: relative; }
.sankey-reset {
  position: absolute;
  top: 14px;
  right: 18px;
  z-index: 6;
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 7px 14px;
  border-radius: 999px;
  border: 1px solid rgba(235, 238, 245, 0.85);
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: saturate(160%) blur(12px);
  -webkit-backdrop-filter: saturate(160%) blur(12px);
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06), 0 8px 20px rgba(15, 23, 42, 0.08);
  color: #606266;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}
.sankey-reset:hover { color: #F56C2D; border-color: rgba(245, 108, 45, 0.5); box-shadow: 0 4px 10px rgba(245, 108, 45, 0.16), 0 12px 26px rgba(245, 108, 45, 0.2); }

.ev-loading, .sankey-empty {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 80px 20px; gap: 8px; min-height: 360px;
}
.ev-loading p, .sankey-empty p { font-size: 16px; color: #606266; margin: 0; font-weight: 500; }
.sankey-empty span { font-size: 14px; color: #909399; }
</style>