<template>
  <div class="evolution-search-page" ref="pageRootRef">
    <!-- ===== 技能演化分析视图（全屏替换核心内容区） ===== -->
    <template v-if="showSkill">
      <div class="sk-full">
        <div class="sk-header">
          <div class="skh-left">
            <el-button text size="small" @click="backToSearch" style="margin-right:8px;">‹ 返回</el-button>
            <span class="skh-tag">{{ searchKeyword }}</span>
            <el-select v-model="timeRange" size="small" style="width:130px;margin-left:12px;">
              <el-option label="2023-2026" value="2023-2026" /><el-option label="2024-2026" value="2024-2026" />
            </el-select>
            <el-select v-model="timeGranularity" size="small" style="width:110px;margin-left:8px;">
              <el-option label="年度" value="year" /><el-option label="半年度" value="half" />
            </el-select>
          </div>
          <el-button v-if="skillData" type="primary" round size="small" @click="showExport=true">导出演化报告</el-button>
        </div>
        <!-- 数据匹配 → 渲染卡片 -->
        <template v-if="skillData">
          <div class="sk-title">
            <span class="skt-main">{{ skillData.positionName }} · 岗位技能动态演化</span>
            <span class="skt-desc">每个年度容器展示该岗位当年的完整技能要求</span>
            <span class="skt-tag">当前岗位：{{ skillData.positionName }}</span>
          </div>
          <div class="sk-cols" ref="skColsRef">
            <div v-for="(year, yi) in skillData.timeline" :key="year" class="sk-col-wrap">
              <div class="sk-col card">
                <div class="sk-col-hd"><span class="sky">{{ year }}</span><span class="sks">技能清单</span></div>
                <div class="sk-col-body">
                  <div v-for="s in skillData.skills[year]" :key="s.name" class="sk-item" :class="'si-' + s.status">
                    <div class="sk-bar" :class="'skb-' + s.status"></div>
                    <span class="skn">{{ s.name }}</span>
                    <span class="skt" :class="'skt-' + s.status">{{ statusLabel(s.status) }}</span>
                  </div>
                </div>
              </div>
            </div>
            <svg class="sk-svg" ref="skSvgRef"></svg>
          </div>
          <div class="sk-legend card">
            <div class="skl-r"><span class="skl-i"><span class="skl-d" style="background:#F56C2D"></span>新增</span>
              <span class="skl-i"><span class="skl-d" style="background:#67C23A"></span>修改</span>
              <span class="skl-i"><span class="skl-d" style="background:#409EFF"></span>保持</span>
              <span class="skl-i"><span class="skl-d" style="background:#F56C6C"></span>删除</span>
            </div>
            <p class="skl-n">新增仅指历史未出现且无语义等价项；名称变化但语义一致统一归为保持。</p>
          </div>
        </template>
        <!-- 无年度数据 → 空白提示 -->
        <div v-if="skillData && (!skillData.timeline || skillData.timeline.length === 0)" class="sk-empty card">
          <p>暂无该岗位的年度技能演化数据，可切换「岗位演化分析」查看技能来源桑基图</p>
        </div>
        <!-- 无匹配 → 空白提示 -->
        <div v-if="skillNotFound" class="sk-empty card">
          <p>未找到与「{{ searchKeyword }}」匹配的岗位技能数据，请尝试其他关键词</p>
        </div>
      </div>
    </template>

    <!-- ===== 首页内容（技能演化不显示时） ===== -->
    <template v-if="!showSkill">
      <h1 class="page-title">岗位技能演化查询</h1>
      <p class="page-subtitle">选择分析模式，输入关键词查询岗位或技能演化路径</p>
      <div class="search-wrapper">
        <div class="search-box">
          <el-dropdown @command="handleModeCmd" trigger="click">
            <div class="mode-chip">
              <span class="mode-chip-text">{{ modeLabel(searchMode) }}</span>
              <el-icon class="mode-caret"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu class="mode-dropdown-menu">
                <el-dropdown-item command="skill">
                  <div class="mode-opt" :class="{ active: searchMode === 'skill' }">
                    <span>技能演化分析</span>
                    <el-icon v-if="searchMode === 'skill'" class="mode-check"><Check /></el-icon>
                  </div>
                </el-dropdown-item>
                <el-dropdown-item command="position">
                  <div class="mode-opt" :class="{ active: searchMode === 'position' }">
                    <span>岗位演化分析</span>
                    <el-icon v-if="searchMode === 'position'" class="mode-check"><Check /></el-icon>
                  </div>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <div class="search-divider"></div>
          <el-icon class="search-icon"><Search /></el-icon>
          <el-input v-model="searchKeyword" placeholder="搜索岗位，例如：智能体应用工程师" clearable @keyup.enter="handleSearch" class="search-input" />
        </div>
        <el-button type="primary" round class="search-btn" @click="handleSearch">查询演化</el-button>
      </div>
      <div class="status-tags">
        <div class="st-card st-card-blue" :class="{ active: activeCard === 0 }" @click="activeCard = activeCard === 0 ? -1 : 0" @mouseenter="hoverCard = 0" @mouseleave="hoverCard = -1">
          <div class="stc-num">268</div>
          <div class="stc-label">已定义岗位</div>
        </div>
        <div class="st-card st-card-green" :class="{ active: activeCard === 1 }" @click="activeCard = activeCard === 1 ? -1 : 1" @mouseenter="hoverCard = 1" @mouseleave="hoverCard = -1">
          <div class="stc-num">5,842</div>
          <div class="stc-label">可追溯技能点</div>
        </div>
        <div class="st-card st-card-orange" :class="{ active: activeCard === 2 }" @click="activeCard = activeCard === 2 ? -1 : 2" @mouseenter="hoverCard = 2" @mouseleave="hoverCard = -1">
          <div class="stc-num">2026-07-21</div>
          <div class="stc-label">数据更新时间</div>
        </div>
      </div>
      <template v-if="!hasSearched">
        <div class="timeline-bar">
          <!-- 灰底轨 + 橙色通电延伸线（进度条） -->
          <svg class="tl-track-svg" viewBox="0 0 800 4" preserveAspectRatio="none">
            <line x1="0" y1="2" x2="800" y2="2" stroke="#EBEEF5" stroke-width="2" stroke-linecap="round" />
            <line class="tl-lit" :x1="0" :y1="2" :x2="(tlSpark / 100) * 800" y2="2" stroke="#F56C2D" stroke-width="2.5" stroke-linecap="round" />
          </svg>
          <!-- 节点：默认全暗，进度条扫过时点亮；点击触发扩散动效 -->
          <div v-for="(y, i) in timelineYears" :key="y" class="tl-node"
               :style="{ left: (12.5 + i * 25) + '%' }"
               :class="{ active: isNodeActive(i), clicked: clickedNode === i }"
               @click="onNodeClick(i)">
            <div class="tl-dot"><div class="tl-pulse"></div></div>
            <div class="tl-year">{{ y }}</div>
          </div>
        </div>
      </template>
    </template>

    <el-dialog v-model="showExport" width="580px" :close-on-click-modal="true" destroy-on-close class="export-dialog">
      <template #header>
        <div class="ed-header">
          <div class="edh-left">
            <div class="edh-title">导出演化报告</div>
            <div class="edh-sub">{{ skillData?.positionName }}-{{ timeRange }}</div>
          </div>
          <div class="edh-right">
            <span class="edh-opt" :class="{ active: exportFormat === 'PDF' }" @click="exportFormat='PDF'">PDF</span>
            <span class="edh-div">|</span>
            <span class="edh-opt" :class="{ active: exportFormat === 'Word' }" @click="exportFormat='Word'">Word</span>
          </div>
        </div>
      </template>
      <div class="ed-body">
        <div class="ed-section-title">报告内容</div>
        <div class="ed-items">
          <div v-for="item in exportItems" :key="item.key" class="ed-item">
            <label class="ed-check-wrap">
              <span class="ed-checkbox" :class="{ checked: item.checked }" @click="item.checked = !item.checked">
                <span v-if="item.checked" class="ed-check-icon">✓</span>
              </span>
              <span class="ed-item-label">{{ item.label }}</span>
            </label>
            <p class="ed-item-desc">{{ item.desc }}</p>
          </div>
        </div>
        <div class="ed-section-title">导出格式</div>
        <el-select v-model="exportFormat" class="ed-select" popper-class="ed-select-popper">
          <el-option label="PDF报告" value="PDF" />
          <el-option label="Word报告" value="Word" />
        </el-select>
      </div>
      <template #footer>
        <div class="ed-footer">
          <el-button @click="showExport=false" plain round class="ed-btn-cancel">取消</el-button>
          <el-button type="primary" round class="ed-btn-confirm" @click="handleExport">生成并导出</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onUnmounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, ArrowDown, Check } from '@element-plus/icons-vue'
import { zhiyinApi } from '@/apis/zhiyin_api'

const router = useRouter()
const route = useRoute()

const searchMode = ref('skill')
const searchKeyword = ref('')
const hasSearched = ref(false)
const showSkill = ref(false)
const showExport = ref(false)
const timeRange = ref('2023-2026')
const timeGranularity = ref('year')
const timelineYears = ['2023', '2024', '2025', '2026']
const skillData = ref(null)
const skillNotFound = ref(false)
const exportFormat = ref('PDF')
const pageRootRef = ref(null)
const skColsRef = ref(null)
const skSvgRef = ref(null)
const activeCard = ref(-1)
const hoverCard = ref(-1)

// ===== 电流火花：从 -10% 起步向右突进，触发经过节点的点亮 =====
// tlSpark 单位是 %（占 .timeline-bar 宽），同时映射到 SVG 通电线的 x2
const tlSpark = ref(12.5)
const clickedNode = ref(-1)
let sparkTimer = null
let clickTimer = null

function isNodeActive(i) {
  // 节点在 12.5/37.5/62.5/87.5% 处，电流稍微越过即点亮
  const nodeX = 12.5 + i * 25
  return tlSpark.value >= nodeX - 2
}

function onNodeClick(i) {
  if (clickTimer) clearTimeout(clickTimer)
  clickedNode.value = -1
  nextTick(() => { clickedNode.value = i })
  clickTimer = setTimeout(() => { clickedNode.value = -1 }, 750)
}

function startSpark() {
  if (sparkTimer) return
  let pct = 12.5   // 从 2023 节点位置起步
  const tick = () => {
    pct += 0.6   // 加快：0.6%/18ms ≈ 33%/s → 一轮 ≈ 2.3s
    if (pct > 90) pct = 12.5   // 越过 2026 后回到 2023 重启
    tlSpark.value = pct
  }
  tick()
  sparkTimer = setInterval(tick, 18)
}
function stopSpark() {
  if (sparkTimer) { clearInterval(sparkTimer); sparkTimer = null }
}

watch([showSkill, hasSearched], ([sk, hs]) => {
  if (!sk && !hs) startSpark()
  else stopSpark()
}, { immediate: true })

const handleModeCmd = (cmd) => { searchMode.value = cmd }
// chip 文字：随选择实时变化（CNKI 风格：选啥显示啥）
const modeLabel = (m) => ({ skill: '技能演化分析', position: '岗位演化分析' }[m] || '演化分析')

// 路由参数自动加载：仅当 URL 显式带 mode 时才自动搜索；不带 mode 时只把关键词填进去，由用户自己决定
const routePositionName = computed(() => route.query.name || '')
const routeMode = computed(() => route.query.mode || '')
watch([routePositionName, routeMode], ([name, m]) => {
  if (!name) return
  searchKeyword.value = name
  // 仅当 URL 显式带了 mode 时才自动跳转（从岗位发现 / viewer 返回时不会自动重搜）
  if (m === 'position' || m === 'skill') {
    searchMode.value = m
    handleSearch()
  }
})

const exportItems = reactive([
  { key:'evolution', label:'岗位技能年度演化图', checked:true, desc:'说明年度容器、技能节点、语义归一和关系线的含义' },
  { key:'changes', label:'新增、修改、删除能力清单', checked:true, desc:'新增指历史未出现且无语义等价项；名称变化但语义一致标记为保持' },
  { key:'source', label:'原始数据源与证据索引', checked:true, desc:'附招聘ID、项目文档、课程标准和专家意见' },
  { key:'processing', label:'时滞、噪声与重复JD处理记录', checked:true, desc:'解释采集时间、去重规则和异常数据处置' },
  { key:'verify', label:'多源交叉验证与人工复核记录', checked:true, desc:'记录证据冲突、接受、编辑和驳回操作' }
])

const statusLabel = (s) => ({ new:'新增', keep:'保持', modify:'修改', delete:'删除' }[s] || '保持')

function clearSkillContent() {
  // 清空 SVG 连线
  const svg = skSvgRef.value
  if (svg) svg.innerHTML = ''
  skillData.value = null
  skillNotFound.value = false
}

function backToSearch() {
  clearSkillContent()
  showSkill.value = false; hasSearched.value = false
}

async function handleSearch() {
  const kw = searchKeyword.value.trim()
  if (!kw) return
  showSkill.value = false; hasSearched.value = false
  clearSkillContent()

  // 两种模式都跳到 viewer，按 mode 区分图表（统一入口）
  const positions = await zhiyinApi.listPositions({ keyword: kw, page: 1, page_size: 100 })
  const position = (positions.items || []).find(item => item.name === kw) || positions.items?.[0]
  if (!position) {
    ElMessage.warning('未找到该岗位的演化数据')
    return
  }
  router.push({
    path: '/zhiyin/evolution-viewer',
    query: { id: position.id, name: position.name, mode: searchMode.value }
  })
}

// ========== 间隙连线绘制 ==========
function drawLines() {
  const svg = skSvgRef.value
  const container = skColsRef.value
  if (!svg || !container) return
  const cols = container.querySelectorAll('.sk-col')
  if (cols.length < 2) return

  const cr = container.getBoundingClientRect()
  svg.setAttribute('viewBox', `0 0 ${cr.width} ${cr.height}`)
  svg.setAttribute('width', cr.width)
  svg.setAttribute('height', cr.height)

  const colData = []
  cols.forEach(col => {
    const map = {}
    col.querySelectorAll('.sk-item').forEach(el => {
      const name = el.querySelector('.skn')?.textContent?.trim()
      if (!name) return
      const r = el.getBoundingClientRect()
      map[name] = { r: r.right, l: r.left, cy: r.top + r.height / 2 }
    })
    colData.push(map)
  })

  const paths = []
  for (let ci = 0; ci < colData.length - 1; ci++) {
    const left = colData[ci], right = colData[ci + 1]
    Object.keys(left).forEach(name => {
      if (!right[name]) return
      const fr = left[name], to = right[name]
      const x1 = fr.r - cr.left, y1 = fr.cy - cr.top
      const x2 = to.l - cr.left, y2 = to.cy - cr.top
      const dx = Math.abs(x2 - x1) * 0.4
      paths.push(`<path d="M${x1},${y1} C${x1+dx},${y1} ${x2-dx},${y2} ${x2},${y2}" stroke="#90CAF9" stroke-width="1.8" fill="none" opacity="0.35" />`)
    })
  }
  svg.innerHTML = paths.join('')
}

function handleExport() {
  const checked = exportItems.filter(i => i.checked)
  if (!checked.length) { ElMessage.warning('请至少选择一项导出内容'); return }
  ElMessage.success(`正在生成${exportFormat.value}报告，包含${checked.length}项内容`)
  showExport.value = false
}

onUnmounted(() => {
  stopSpark()
})
</script>

<style scoped>
.evolution-search-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 80px 0 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
}
.page-title { font-size:34px; font-weight:700; color:#303133; margin:0 0 12px; text-align:center; letter-spacing:0.5px; }
.page-subtitle { font-size:16px; color:#909399; margin:0 0 44px; text-align:center; }

/* 搜索框居中：与页面标题"岗位技能演化查询"对齐 */
.search-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  width: 100%;
  max-width: 920px;
  margin: 0 0 36px;
}
/* pill 形搜索框（内置 mode-chip + 分隔线 + icon + input） */
.search-box {
  flex: 1;
  display: flex;
  align-items: center;
  background: #fff;
  border: 1px solid #DCDFE6;
  border-radius: 32px;
  padding: 0 12px 0 6px;
  height: 56px;
  box-shadow: 0 4px 16px rgba(245, 108, 45, 0.06);
  transition: border-color 0.2s, box-shadow 0.2s;
  position: relative;
}
.search-box:focus-within { border-color:#F56C2D; box-shadow: 0 4px 20px rgba(245, 108, 45, 0.14); }
/* 内嵌模式选择小标签（pill 内左侧，CNKI 风格：选啥显示啥） */
.mode-chip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0 18px;
  height: 44px;
  border-radius: 28px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  flex-shrink: 0;
  user-select: none;
  outline: none;
  white-space: nowrap;
  min-width: 142px;   /* 至少容下「岗位演化分析」6 字 + caret */
}
.mode-chip:hover,
.mode-chip:focus { background: #FFF4EC; color: #F56C2D; }
.mode-chip-text { white-space: nowrap; }
.mode-caret { font-size: 13px; color: #909399; transition: transform 0.2s, color 0.2s; }
.mode-chip:hover .mode-caret { color: #F56C2D; }
.search-divider {
  width: 1px;
  height: 22px;
  background: #DCDFE6;
  margin: 0 10px 0 6px;
  flex-shrink: 0;
}
.search-icon { font-size:22px; color:#C0C4CC; margin-right:12px; flex-shrink:0; }
.search-input { flex:1; }
.search-input :deep(.el-input__wrapper) { border:none!important; box-shadow:none!important; padding:0; background:transparent; }
.search-input :deep(.el-input__inner) { font-size:17px; height:52px; }
.search-btn {
  flex-shrink:0;
  padding: 14px 40px;
  font-size: 16px;
  border-radius: 32px;
  height: 56px;
}
/* 下拉菜单样式（覆盖 Element Plus 默认） */
:deep(.mode-dropdown-menu) {
  padding: 6px 0;
  border-radius: 10px;
  box-shadow: 0 6px 24px rgba(0,0,0,0.12);
  min-width: 180px;
}
:deep(.mode-dropdown-menu .el-dropdown-menu__item) {
  padding: 0;
  line-height: normal;
}
:deep(.mode-dropdown-menu .el-dropdown-menu__item:hover) { background: transparent; }
.mode-opt {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 18px;
  height: 44px;
  font-size: 15px;
  font-weight: 500;
  color: #303133;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.mode-opt:hover { background: #FFF8F2; color: #F56C2D; }
.mode-opt.active { color: #F56C2D; font-weight: 600; background: #FFF8F2; }
.mode-check { font-size: 14px; color: #F56C2D; }
.status-tags {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin-bottom: 56px;
  width: 100%;
}
.st-card {
  background: #fff;
  border-radius: 10px;
  padding: 10px 18px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  cursor: pointer;
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.25s ease, border-color 0.2s ease;
  border: 2px solid transparent;
  user-select: none;
  min-width: 112px;
  text-align: center;
}
.st-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(245, 108, 45, 0.14);
}
.st-card.active {
  transform: translateY(-3px) scale(1.03);
  box-shadow: 0 8px 24px rgba(245, 108, 45, 0.20);
}
.st-card-blue { border-color: #E3F2FD; }
.st-card-blue:hover, .st-card-blue.active { border-color: #1976D2; }
.st-card-green { border-color: #E8F5E9; }
.st-card-green:hover, .st-card-green.active { border-color: #388E3C; }
.st-card-orange { border-color: #FFE8DA; }
.st-card-orange:hover, .st-card-orange.active { border-color: #F56C2D; }
.stc-num {
  font-size: 17px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0.5px;
}
.stc-label {
  font-size: 11px;
  color: #909399;
  margin-top: 3px;
  font-weight: 500;
}
.st-card-blue .stc-num { color: #1976D2; }
.st-card-green .stc-num { color: #388E3C; }
.st-card-orange .stc-num { color: #F56C2D; }

.timeline-bar {
  position: relative;
  width: 100%;
  max-width: 880px;
  height: 130px;
  margin: 70px auto 0;
  padding: 0 40px;
  box-sizing: border-box;
}
/* 灰底轨 + 橙色通电延伸线（同一根 SVG 里的两条 line） */
.tl-track-svg {
  position: absolute;
  top: 62px;             /* 轨道中线 y=2（viewBox 0 0 800 4），渲染高度 4 → 中线 62 */
  left: 40px;
  right: 40px;
  width: calc(100% - 80px);
  height: 4px;
  display: block;
  overflow: visible;
}
.tl-lit {
  filter: drop-shadow(0 0 4px rgba(245,108,45,0.7));
}
/* 移动的电流火花（一小团不规则锯齿几何体） */
/*（已移除：现在只保留进度条，不显示 spark 头）*/

/* 节点：默认全暗（灰边 + 灰字 + 白填充）；被电流经过才点亮 */
.tl-node {
  position: absolute;
  top: 51px;             /* dot 22px 中心 11 → top=62-11=51 */
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}
.tl-dot {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #fff;
  border: 4px solid #C0C4CC;
  position: relative;
  flex-shrink: 0;
  transition: border-color 0.4s ease, background 0.4s ease, box-shadow 0.4s ease, transform 0.3s ease;
  z-index: 1;
}
.tl-pulse {
  position: absolute;
  inset: -6px;
  border-radius: 50%;
  border: 2px solid #F56C2D;
  opacity: 0;
  transition: opacity 0.3s ease;
}
.tl-year {
  font-size: 19px;
  font-weight: 700;
  color: #909399;
  letter-spacing: 0.5px;
  line-height: 1.2;
  transition: color 0.4s ease, transform 0.3s ease;
}
/* 节点被电流激活：统一样式，不区分哪一年 */
.tl-node.active .tl-dot {
  border-color: #F56C2D;
  background: #F56C2D;
  box-shadow: 0 0 0 4px rgba(245,108,45,0.18);
}
.tl-node.active .tl-pulse {
  opacity: 0.85;
  animation: tl-pulse 1.6s ease-out infinite;
}
.tl-node.active .tl-year { color: #F56C2D; }

/* 点击节点：短暂缩放扩散动效，无弹框 */
.tl-node.clicked .tl-dot {
  animation: node-click 0.7s ease-out;
}
.tl-node.clicked .tl-year {
  animation: year-click 0.7s ease-out;
}
@keyframes node-click {
  0%   { transform: scale(1);   box-shadow: 0 0 0 0   rgba(245,108,45,0.6); }
  35%  { transform: scale(1.5); box-shadow: 0 0 0 14px rgba(245,108,45,0);   }
  100% { transform: scale(1);   box-shadow: 0 0 0 0   rgba(245,108,45,0);   }
}
@keyframes year-click {
  0%, 100% { transform: translateY(0);    }
  35%      { transform: translateY(-5px); }
}
@keyframes tl-pulse {
  0%   { opacity: 0;    transform: scale(0.6); }
  20%  { opacity: 0.85;                      }
  100% { opacity: 0;    transform: scale(1.8); }
}
.content-area {
  width: 100%;
  max-width: 920px;
  min-height: 280px;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px 24px;
}
.empty-hint { font-size:16px; color:#C0C4CC; }
/* 桑基图结果区：加大 + 居中展示 */
.sankey-result { width:100%; max-width:1400px; padding:16px 12px; margin:0 auto 18px; }
.sankey-head { display:flex; align-items:center; gap:12px; margin:0 auto 12px; max-width:1400px; width:100%; justify-content:center; }
.sh-tag { font-size:12px; color:#F56C2D; background:#FFF0E8; padding:4px 14px; border-radius:16px; font-weight:500; flex-shrink:0; }
.sh-name { font-size:20px; font-weight:700; color:#303133; }
.sh-desc { font-size:12px; color:#909399; }
.card { background:#fff; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.06); }

/* ===== 技能演化全屏替换视图 ===== */
.sk-full { width:100%; min-height:calc(100vh - 140px); }
.sk-header { display:flex; align-items:center; justify-content:space-between; margin-bottom:14px; }
.skh-left { display:flex; align-items:center; }
.skh-tag { font-size:13px; font-weight:500; color:#F56C2D; background:#FFF0E8; padding:4px 14px; border-radius:16px; }
.sk-title { display:flex; align-items:center; gap:12px; margin-bottom:16px; flex-wrap:wrap; }
.skt-main { font-size:17px; font-weight:700; color:#303133; }
.skt-desc { font-size:12px; color:#909399; }
.skt-tag { margin-left:auto; font-size:12px; color:#F56C2D; background:#FFF0E8; padding:3px 12px; border-radius:12px; font-weight:500; }

/* 列容器 + SVG 覆盖层 */
.sk-cols { display:flex; gap:32px; position:relative; margin-bottom:14px; }
.sk-col-wrap { flex:1; min-width:0; }
.sk-col { display:flex; flex-direction:column; }
.sk-col-hd { display:flex; justify-content:space-between; align-items:center; padding:14px 14px 10px; border-bottom:1px solid #F0F0F0; }
.sky { font-size:16px; font-weight:700; color:#303133; }
.sks { font-size:11px; color:#909399; }
.sk-col-body { flex:1; padding:10px 14px 8px; display:flex; flex-direction:column; gap:6px; }
.sk-item { display:flex; align-items:center; gap:6px; padding:5px 8px; border-radius:6px; font-size:12px; }
.sk-bar { width:3px; height:20px; border-radius:2px; flex-shrink:0; }
.skb-new { background:#F56C2D; } .skb-keep { background:#409EFF; } .skb-modify { background:#67C23A; } .skb-delete { background:#F56C6C; }
.si-new { background:#FFF8F5; } .si-keep { background:#F5F8FF; } .si-modify { background:#F5FFF8; } .si-delete { background:#FFF5F5; }
.skn { flex:1; min-width:0; color:#303133; font-weight:500; }
.skt { font-size:10px; padding:2px 8px; border-radius:8px; font-weight:500; flex-shrink:0; }
.skt-new { background:#FFF0E8; color:#F56C2D; } .skt-keep { background:#E3F2FD; color:#409EFF; }
.skt-modify { background:#E8F5E9; color:#67C23A; } .skt-delete { background:#FFEBEE; color:#F56C6C; }
.sk-col-ft { text-align:center; font-size:11px; color:#909399; padding:8px 14px 12px; border-top:1px solid #F0F0F0; }

/* SVG 连线覆盖层 */
.sk-svg { position:absolute; left:0; top:0; width:100%; height:100%; pointer-events:none; }

/* 空状态 */
.sk-empty { width:100%; padding:60px 20px; text-align:center; }
.sk-empty p { font-size:14px; color:#909399; margin:0; }

/* 图例 */
.sk-legend { width:100%; padding:14px 20px; }
.skl-r { display:flex; gap:20px; justify-content:center; margin-bottom:6px; }
.skl-i { display:flex; align-items:center; gap:6px; font-size:12px; color:#606266; }
.skl-d { width:10px; height:10px; border-radius:50%; flex-shrink:0; }
.skl-n { font-size:11px; color:#C0C4CC; text-align:center; margin:0; }

/* ===== 导出弹窗 ===== */
.export-dialog { --el-dialog-bg-color:#F7F8FA; }
.export-dialog :deep(.el-dialog__header) { padding:20px 24px 0; border-bottom:none; }
.export-dialog :deep(.el-dialog__body) { padding:16px 24px 20px; background:#F7F8FA; }
.export-dialog :deep(.el-dialog__footer) { padding:0 24px 20px; background:#F7F8FA; }

/* 顶部标题区 */
.ed-header { display:flex; align-items:flex-start; justify-content:space-between; }
.edh-left { display:flex; flex-direction:column; gap:4px; }
.edh-title { font-size:17px; font-weight:700; color:#303133; line-height:1.3; }
.edh-sub { font-size:12px; color:#909399; }
.edh-right { display:flex; align-items:center; gap:6px; font-size:13px; flex-shrink:0; padding-top:2px; }
.edh-opt { color:#909399; cursor:pointer; font-weight:500; padding:0 2px; }
.edh-opt.active { color:#F56C2D; font-weight:600; }
.edh-div { color:#DCDFE6; }

/* 主体 */
.ed-body { background:#fff; border-radius:8px; padding:20px; }
.ed-section-title { font-size:14px; font-weight:600; color:#303133; margin-bottom:12px; }
.ed-items { margin-bottom:24px; }
.ed-item { margin-bottom:16px; }
.ed-item:last-child { margin-bottom:0; }
.ed-check-wrap { display:flex; align-items:center; gap:8px; cursor:pointer; }
.ed-checkbox {
  width:18px; height:18px; border-radius:4px; border:1.5px solid #DCDFE6;
  display:flex; align-items:center; justify-content:center; flex-shrink:0;
  transition:all 0.2s; background:#fff;
}
.ed-checkbox.checked { border-color:#F56C2D; background:#F56C2D; }
.ed-check-icon { color:#fff; font-size:12px; font-weight:700; line-height:1; }
.ed-item-label { font-size:13px; font-weight:500; color:#303133; }
.ed-item-desc { font-size:12px; color:#909399; margin:4px 0 0 26px; line-height:1.5; }

/* 下拉框 */
.ed-select { width:100%; }
.ed-select :deep(.el-input__wrapper) { background:#F5F7FA; border-radius:6px; box-shadow:inset 0 0 0 1px #EBEEF5; }
.ed-select :deep(.el-input__inner) { font-size:13px; color:#303133; }

/* 底部按钮 */
.ed-footer { display:flex; justify-content:flex-end; gap:10px; }
.ed-btn-cancel { padding:8px 20px; font-size:13px; border-radius:20px; color:#606266; border-color:#DCDFE6; }
.ed-btn-confirm { padding:8px 24px; font-size:13px; border-radius:20px; }
</style>
