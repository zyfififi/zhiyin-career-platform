<template>
  <main class="learning-path-page">
    <header class="page-header">
      <div>
        <button class="back-btn" @click="goBack">
          <ArrowLeft :size="18" />
          返回匹配报告
        </button>
        <h1>学习路径规划</h1>
        <p>基于人岗匹配报告，为您生成循序渐进的技能提升方案</p>
      </div>
    </header>

    <section v-loading="loading" class="path-container">
      <template v-if="!loading">
        <template v-if="error">
          <el-empty description="无法生成学习路径">
            <template #description>
              <p class="error-text">{{ error }}</p>
            </template>
            <el-button type="warning" @click="loadPath">重新生成</el-button>
          </el-empty>
        </template>

        <template v-else-if="path">
          <div class="path-overview">
            <div class="path-title-row">
              <div>
                <h2>{{ path.pathName }}</h2>
                <p v-if="path.summary" class="path-summary">{{ path.summary }}</p>
              </div>
              <div class="path-meta">
                <div v-if="report.name" class="meta-item">
                  <span class="meta-label">目标岗位</span>
                  <span class="meta-value">{{ report.name }}</span>
                </div>
                <div v-if="report.score != null" class="meta-item">
                  <span class="meta-label">当前匹配度</span>
                  <span class="meta-value score">{{ report.score }}%</span>
                </div>
              </div>
            </div>
          </div>

          <div class="steps-section">
            <h3 class="section-title">
              <Target :size="18" />
              学习阶段
            </h3>
            <div class="steps-track">
              <div v-for="(step, index) in path.steps" :key="index" class="step-card">
                <div class="step-number">{{ index + 1 }}</div>
                <div class="step-body">
                  <div class="step-header">
                    <h4>{{ step.name }}</h4>
                    <span v-if="step.duration" class="step-duration">
                      <Clock :size="14" />
                      {{ step.duration }}
                    </span>
                  </div>
                  <p v-if="step.description" class="step-desc">{{ step.description }}</p>
                  <button
                    v-if="step.searchKeyword"
                    class="step-keyword"
                    @click="goToResources(step.searchKeyword)"
                  >
                    <BookOpen :size="14" />
                    学习资源：{{ step.searchKeyword }}
                    <ChevronRight :size="14" />
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div v-if="gapSkills.length" class="skills-section">
            <h3 class="section-title">
              <Lightbulb :size="18" />
              待提升技能
            </h3>
            <p class="section-desc">点击技能可跳转到学习资源推荐页，查看相关课程</p>
            <div class="skill-tags">
              <div
                v-for="skill in gapSkills"
                :key="skill.name"
                class="skill-tag"
                @click="goToResources(skill.name)"
              >
                <GraduationCap :size="14" />
                <span>{{ skill.name }}</span>
                <span v-if="skill.matchRate != null" class="skill-gap">满足度 {{ skill.matchRate }}%</span>
              </div>
            </div>
          </div>
        </template>

        <el-empty v-else description="暂无学习路径数据" />
      </template>
    </section>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft, BookOpen, ChevronRight, Clock, GraduationCap, Lightbulb, Target
} from 'lucide-vue-next'
import { zhiyinApi } from '@/apis/zhiyin_api'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const error = ref('')
const report = ref({})
const path = ref(null)

const gapSkills = computed(() => {
  const details = report.value?.skillDetails || []
  return details.filter(
    item => item.candidateWeight === 0 || (item.matchRate != null && item.matchRate < 80)
  )
})

function goBack() {
  router.back()
}

function goToResources(keyword) {
  if (!keyword) return
  router.push({ path: '/zhiyin/learning-recommend', query: { focusSkill: keyword } })
}

async function loadPath() {
  const key = route.query.key
  if (!key) {
    error.value = '缺少报告标识，请从人岗匹配报告页进入'
    return
  }

  const stored = sessionStorage.getItem(key)
  if (!stored) {
    error.value = '报告数据已过期，请重新生成匹配报告'
    return
  }

  try {
    report.value = JSON.parse(stored)
  } catch {
    error.value = '报告数据解析失败'
    return
  }

  loading.value = true
  error.value = ''
  path.value = null

  try {
    const res = await zhiyinApi.generateLearningPath({ report: report.value })
    if (res?.steps?.length) {
      path.value = res
    } else {
      error.value = '生成结果为空'
    }
  } catch (err) {
    error.value = err?.response?.data?.detail || err?.message || '生成学习路径失败'
    ElMessage.error(error.value)
  } finally {
    loading.value = false
  }
}

onMounted(loadPath)
</script>

<style scoped lang="less">
.learning-path-page {
  min-height: calc(100vh - 112px);
  padding: 26px 32px 48px;
  background: #f7f7f8;
  color: var(--color-text, #1f2937);
}

.page-header,
.path-container {
  width: min(1240px, 100%);
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 20px;

  h1 {
    margin: 12px 0 0;
    font-size: 25px;
    letter-spacing: 0;
  }

  p {
    margin: 6px 0 0;
    color: #6b7280;
    font-size: 14px;
  }
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--main-600, #24839a);
  font-size: 13px;
  cursor: pointer;

  &:hover {
    color: var(--main-700, #046a82);
  }
}

.path-container {
  min-height: 200px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.error-text {
  color: var(--color-error-700, #cf1322);
  margin: 0 0 16px;
}

.path-overview {
  padding: 24px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

.path-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;

  h2 {
    margin: 0;
    font-size: 20px;
    letter-spacing: 0;
  }
}

.path-summary {
  margin: 8px 0 0;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
}

.path-meta {
  display: flex;
  gap: 24px;
  flex-shrink: 0;
}

.meta-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 100px;
}

.meta-label {
  color: #9ca3af;
  font-size: 12px;
}

.meta-value {
  color: var(--gray-1000, #151616);
  font-size: 15px;
  font-weight: 600;

  &.score {
    color: #b45309;
  }
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 14px;
  font-size: 16px;
  color: var(--gray-1000, #151616);
}

.section-desc {
  margin: -8px 0 14px;
  color: #6b7280;
  font-size: 13px;
}

.steps-section,
.skills-section {
  padding: 22px 24px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

.steps-track {
  display: flex;
  gap: 16px;
}

.step-card {
  position: relative;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 18px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 8px;
}

.step-number {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #d97706;
  color: #fff;
  font-size: 14px;
  font-weight: 700;
}

.step-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.step-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;

  h4 {
    margin: 0;
    font-size: 15px;
    color: var(--gray-1000, #151616);
  }
}

.step-duration {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
  padding: 2px 8px;
  background: #fff;
  border-radius: 4px;
  color: #b45309;
  font-size: 12px;
}

.step-desc {
  margin: 0;
  color: #6b7280;
  font-size: 13px;
  line-height: 1.7;
}

.step-keyword {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-top: auto;
  padding: 6px 10px;
  border: 1px solid #f5c36a;
  border-radius: 6px;
  background: #fff;
  color: #b45309;
  font-size: 12px;
  cursor: pointer;

  &:hover {
    background: #fff7ed;
  }
}

.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.skill-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 999px;
  color: var(--gray-1000, #151616);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    border-color: #f2a23c;
    color: #b45309;
  }
}

.skill-gap {
  padding-left: 8px;
  border-left: 1px solid #e5e7eb;
  color: #ef4444;
  font-size: 12px;
}

@media (max-width: 900px) {
  .learning-path-page {
    padding: 18px 12px 32px;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
  }

  .path-title-row {
    flex-direction: column;
    gap: 16px;
  }

  .path-meta {
    width: 100%;
    justify-content: space-between;
  }

  .steps-track {
    flex-direction: column;
  }

  .step-card {
    flex: none;
  }
}
</style>
