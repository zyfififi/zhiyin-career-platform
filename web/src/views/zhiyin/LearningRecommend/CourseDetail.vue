<template>
  <div class="cd-page">
    <button class="cd-back" @click="goBack">← 返回课程列表</button>

    <div v-if="loading" class="cd-state">加载中...</div>
    <div v-else-if="!course" class="cd-state">课程不存在或已下架</div>

    <template v-else>
      <!-- ===== 课程头部 ===== -->
      <div class="cd-header">
        <div class="cd-cover" :style="{ background: CATEGORY_COLORS[course.courseCategory] || '#EEF2F7' }">
          <img v-if="course.cover" :src="course.cover" alt="" class="cd-cover-img" />
          <component :is="categoryIcon(course.courseCategory)" v-else class="cd-cover-icon" size="44" />
        </div>
        <div class="cd-info">
          <h1 class="cd-title">{{ course.title }}</h1>
          <div class="cd-meta">
            <span v-if="course.courseCategory" class="cd-tag">{{ course.courseCategory }}</span>
            <span class="cd-tag cd-level" :class="levelClass(course.level)">{{ course.level }}</span>
            <span class="cd-stars">
              <template v-for="i in 5" :key="i">
                <span class="cd-star" :class="{ on: i <= Math.round(course.rating || 0) }">★</span>
              </template>
              <b class="cd-star-value">{{ (course.rating || 0).toFixed(1) }}</b>
            </span>
            <span class="cd-heat">{{ course.heat || 0 }} 人学习</span>
            <span v-if="course.sourcePlatform" class="cd-platform">{{ course.sourcePlatform }}</span>
          </div>
          <p class="cd-desc">{{ course.description || '暂无课程介绍' }}</p>
          <div class="cd-extra">
            <span>时长：{{ course.duration || '待定' }}</span>
            <span v-if="course.provider">提供方：{{ course.provider }}</span>
            <span v-if="course.quizAvailable" class="cd-quiz-badge">该课程可刷题</span>
          </div>
        </div>
      </div>

      <!-- ===== 视频 / 测试 Tab ===== -->
      <div class="cd-tabs-card">
        <el-tabs v-model="activeTab" class="cd-tabs">
          <el-tab-pane label="视频" name="video">
            <div class="cd-pane">
              <template v-if="course.url">
                <div class="cd-video-ready">
                  <PlayCircle size="40" :stroke-width="1.5" class="cd-pane-icon" />
                  <p class="cd-pane-title">视频资源已就绪</p>
                  <p class="cd-pane-desc">
                    该课程来自「{{ course.sourcePlatform || '外部平台' }}」，点击前往观看完整视频
                  </p>
                  <button class="cd-btn-primary" @click="openVideo">前往学习</button>
                </div>
              </template>
              <template v-else>
                <div class="cd-video-ready">
                  <Film size="40" :stroke-width="1.5" class="cd-pane-icon" />
                  <p class="cd-pane-title">视频资源待提供</p>
                  <p class="cd-pane-desc">课程链接正在整理中，敬请期待</p>
                </div>
              </template>
            </div>
          </el-tab-pane>

          <el-tab-pane label="测试" name="quiz">
            <div class="cd-pane">
              <template v-if="course.quizAvailable">
                <div class="cd-video-ready">
                  <FileQuestion size="40" :stroke-width="1.5" class="cd-pane-icon" />
                  <p class="cd-pane-title">该课程支持刷题</p>
                  <p class="cd-pane-desc">刷题功能开发中，后续可在此完成章节测验</p>
                </div>
              </template>
              <template v-else>
                <div class="cd-video-ready">
                  <CircleSlash size="40" :stroke-width="1.5" class="cd-pane-icon" />
                  <p class="cd-pane-title">该课程暂不支持刷题</p>
                  <p class="cd-pane-desc">观看视频即可完成本课程学习</p>
                </div>
              </template>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Brain, Bug, CircleSlash, Cloud, Code2, Cpu, Database, FileQuestion,
  Film, Globe, GraduationCap, PlayCircle, Server, Smartphone
} from 'lucide-vue-next'
import { zhiyinApi } from '@/apis/zhiyin_api'

const route = useRoute()
const router = useRouter()

const course = ref(null)
const loading = ref(true)
const activeTab = ref('video')

const CATEGORY_COLORS = {
  大数据: '#E3F2FD', 人工智能: '#F3E5F5', 后端: '#E8F5E9', 前端开发: '#FFF8E1',
  移动开发: '#E8EAF6', 运维: '#FFEBEE', 云计算: '#E0F7FA', 软件测试: '#FCE4EC', 物联网嵌入式: '#E0F2F1'
}
const CATEGORY_ICONS = {
  大数据: Database, 人工智能: Brain, 后端: Code2, 前端开发: Globe,
  移动开发: Smartphone, 运维: Server, 云计算: Cloud, 软件测试: Bug, 物联网嵌入式: Cpu
}

function categoryIcon(cat) { return CATEGORY_ICONS[cat] || GraduationCap }
function levelClass(level) {
  return { 新手入门: 'lv-1', 初级: 'lv-2', 中级: 'lv-3', 高级: 'lv-4' }[level] || 'lv-0'
}

onMounted(async () => {
  const id = route.query.id
  if (!id) {
    loading.value = false
    return
  }
  try {
    course.value = await zhiyinApi.getLearningResource(id)
  } catch (error) {
    course.value = null
  } finally {
    loading.value = false
  }
})

function openVideo() {
  if (course.value?.url) window.open(course.value.url, '_blank', 'noopener,noreferrer')
}
function goBack() { router.back() }
</script>

<style scoped>
.cd-page { padding: 8px 32px 40px; background: #F7F9FC; min-height: calc(100vh - 120px); }
.cd-back { font-size: 13px; color: #409EFF; background: none; border: none; cursor: pointer; padding: 0 0 16px; }
.cd-state { padding: 80px 0; text-align: center; color: var(--gray-500); font-size: 14px; }

/* ===== 头部 ===== */
.cd-header {
  display: flex; gap: 28px; padding: 28px 32px; background: #fff; border-radius: 14px;
  border: 1px solid #F0F0F2; margin-bottom: 20px;
}
.cd-cover {
  width: 200px; height: 130px; border-radius: 12px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}
.cd-cover-img { width: 100%; height: 100%; object-fit: cover; }
.cd-cover-icon { color: rgba(0, 0, 0, 0.35); }
.cd-info { flex: 1; min-width: 0; }
.cd-title { font-size: 22px; font-weight: 700; color: var(--gray-1000); margin: 0 0 12px; }
.cd-meta { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
.cd-tag { font-size: 12px; padding: 2px 10px; border-radius: 6px; background: #F0F2F5; color: #606266; font-weight: 500; }
.cd-level.lv-1 { background: #E8F5E9; color: #388E3C; }
.cd-level.lv-2 { background: #E3F2FD; color: #1976D2; }
.cd-level.lv-3 { background: #FFF3E0; color: #E65100; }
.cd-level.lv-4 { background: #FCE4EC; color: #C2185B; }
.cd-stars { display: flex; align-items: center; gap: 1px; font-size: 15px; }
.cd-star { color: #E0E0E5; }
.cd-star.on { color: #F2A23C; }
.cd-star-value { font-size: 13px; color: #E8962E; margin-left: 3px; }
.cd-heat { font-size: 12px; color: var(--gray-500); }
.cd-platform { font-size: 12px; padding: 2px 8px; border-radius: 4px; background: #FFF4E3; color: #E8962E; }
.cd-desc { font-size: 14px; line-height: 1.7; color: #606266; margin: 0 0 14px; }
.cd-extra { display: flex; gap: 20px; font-size: 12px; color: var(--gray-500); }
.cd-quiz-badge { padding: 1px 8px; border-radius: 4px; background: #E8F5E9; color: #388E3C; }

/* ===== Tab ===== */
.cd-tabs-card { background: #fff; border-radius: 14px; border: 1px solid #F0F0F2; padding: 20px 32px 28px; }
.cd-tabs :deep(.el-tabs__item) { font-size: 15px; font-weight: 500; color: var(--gray-600); }
.cd-tabs :deep(.el-tabs__item.is-active) { color: #E8962E; font-weight: 600; }
.cd-tabs :deep(.el-tabs__active-bar) { background: #F2A23C; }
.cd-pane { display: flex; justify-content: center; padding: 48px 0; }
.cd-video-ready { display: flex; flex-direction: column; align-items: center; text-align: center; }
.cd-pane-icon { color: var(--gray-400); margin-bottom: 12px; }
.cd-pane-title { font-size: 16px; font-weight: 600; color: var(--gray-800); margin: 0 0 6px; }
.cd-pane-desc { font-size: 13px; color: var(--gray-500); margin: 0 0 18px; }
.cd-btn-primary {
  padding: 9px 30px; background: #F2A23C; border: none; border-radius: 8px; color: #fff;
  font-size: 14px; font-weight: 500; cursor: pointer; transition: background 0.2s;
}
.cd-btn-primary:hover { background: #E8962E; }
</style>
