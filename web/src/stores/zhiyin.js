import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { zhiyinApi } from '@/apis/zhiyin_api'

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const currentTime = ref(new Date().toLocaleString('zh-CN'))

  // 模拟用户角色: 'hr' 或 'candidate'
  const userRole = ref('hr')

  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  const updateTime = () => {
    currentTime.value = new Date().toLocaleString('zh-CN')
  }

  // 定时更新时间
  let timer = null
  const startTimer = () => {
    timer = setInterval(updateTime, 60000)
  }
  const stopTimer = () => {
    if (timer) {
      clearInterval(timer)
      timer = null
    }
  }

  const isHR = computed(() => userRole.value === 'hr')

  // 简历缓存 — 仅存后端真实解析结果，无解析时为空
  const resumeCache = ref(null)
  const resumeId = ref('')

  function setResumeCache(data) { resumeCache.value = data; resumeId.value = data?.id || '' }
  function clearResumeCache() { resumeCache.value = null; resumeId.value = '' }
  const hasResume = computed(() => !!resumeCache.value)

  // 已保存到数据库的简历记录 ID（zhiyin_resumes.resume_id），供人岗匹配读取
  const resumeRecordId = ref('')
  function setResumeRecord(id) { resumeRecordId.value = id || '' }

  // ========== 岗位缓存 ==========
  // 共享给 position-discovery / position-definition / 等页面，
  // 在 AppLayout 启动时一次性预加载，避免进入页面再等 1~2 秒的"空骨架"
  const positions = ref([])
  const positionsLoaded = ref(false)
  const positionsTotal = ref(0)
  // 并发去重：多个页面同时触发时只发一次请求
  let loadPositionsPromise = null

  async function loadPositions(force = false) {
    if (loadPositionsPromise && !force) return loadPositionsPromise
    loadPositionsPromise = (async () => {
      try {
        const data = await zhiyinApi.listPositions({ page: 1, page_size: 100 })
        positions.value = data.items || []
        positionsTotal.value = data.total || positions.value.length
        positionsLoaded.value = true
      } catch (error) {
        // 失败不覆盖已有缓存；只在从没成功过的情况下保证 positionsLoaded 仍为 false
        console.warn('[zhiyin store] loadPositions 失败:', error)
      } finally {
        loadPositionsPromise = null
      }
    })()
    return loadPositionsPromise
  }

  // 给岗位定义页用的"热门搜索"列表（按 heat 倒序取前 8）
  const topHotPositions = computed(() => {
    return [...positions.value]
      .filter(p => typeof p.heat === 'number' || (typeof p.heat === 'string' && p.heat))
      .sort((a, b) => (b.heat || 0) - (a.heat || 0))
      .slice(0, 8)
  })

  return {
    sidebarCollapsed,
    currentTime,
    userRole,
    toggleSidebar,
    updateTime,
    startTimer,
    stopTimer,
    isHR,
    resumeCache,
    resumeId,
    hasResume,
    setResumeCache,
    clearResumeCache,
    resumeRecordId,
    setResumeRecord,
    // 岗位缓存
    positions,
    positionsLoaded,
    positionsTotal,
    topHotPositions,
    loadPositions
  }
})