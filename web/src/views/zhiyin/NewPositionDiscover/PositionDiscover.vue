<template>
  <div class="position-discover">
    <!-- 顶部操作条：「重新分析」按钮右对齐、位于卡片上方文档流内，不会被右侧内容覆盖 -->
    <div class="page-header">
      <el-button class="header-btn" type="primary" round :icon="Refresh" @click="refreshList">重新分析</el-button>
    </div>

    <!-- 岗位卡片列表（单列纵向） -->
    <div class="card-list">
      <div
        v-for="pos in paginatedData"
        :key="pos.id"
        class="position-card"
        @click="goEvolution(pos)"
      >
        <!-- 左侧：岗位名 + 3 个标签 + 简要说明 -->
        <div class="card-left">
          <h3 class="card-name">{{ pos.name }}</h3>
          <div class="card-tags">
            <span
              v-for="(tag, idx) in getTags(pos)"
              :key="idx"
              class="card-tag"
              :class="['tag-style-' + idx]"
            >{{ tag }}</span>
          </div>
          <p class="card-desc">{{ pos.brief || pos.description || '—' }}</p>
        </div>

        <!-- 中间 4 列信息区 -->
        <div class="card-cols">
          <div class="cols-header">
            <span class="ch-item ch-heat">热度</span>
            <span class="ch-item ch-time">发现时间</span>
            <span class="ch-item ch-source">来源数据</span>
            <span class="ch-item ch-skills">核心技能</span>
          </div>
          <div class="cols-body">
            <div class="cb-item cb-heat">
              <el-rate
                :model-value="pos.stars || 0"
                disabled
                allow-half
                show-score
                :score-template="String(pos.stars || 0)"
                text-color="#FF8C00"
              />
            </div>
            <div class="cb-item cb-time">
              <span class="time-val">{{ pos.developYear || 2026 }}</span>
            </div>
            <div class="cb-item cb-source">
              <div class="source-grid">
                <div class="source-block">
                  <el-icon class="source-icon" :size="18" color="#F56C2D"><OfficeBuilding /></el-icon>
                  <div class="source-text">
                    <span class="source-num">{{ pos.sourceCount ?? 0 }}</span>
                    <span class="source-desc">招聘平台</span>
                  </div>
                </div>
                <div class="source-block">
                  <el-icon class="source-icon" :size="18" color="#F56C2D"><User /></el-icon>
                  <div class="source-text">
                    <span class="source-num">{{ pos.companyCount ?? 0 }}</span>
                    <span class="source-desc">相关企业</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="cb-item cb-skills">
              <div class="skill-tags">
                <span
                  v-for="skill in (pos.coreSkills || []).slice(0, 8)"
                  :key="skill"
                  class="skill-tag"
                  :class="skillTagClass(skill)"
                >{{ skill }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧箭头 -->
        <el-icon class="card-arrow" color="#C0C4CC" :size="20"><ArrowRight /></el-icon>
      </div>
    </div>

    <!-- 底部分页 -->
    <div class="list-footer">
      <span class="total-text">共发现 {{ totalCount || newPositions.length }} 个新岗位</span>
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="totalCount || newPositions.length"
        background
        small
        layout="prev, pager, next"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  Refresh, ArrowRight, OfficeBuilding, User
} from '@element-plus/icons-vue'
import { storeToRefs } from 'pinia'
import { useAppStore } from '@/stores/zhiyin'

const router = useRouter()
const appStore = useAppStore()
// 直接从 store 拿岗位列表 — AppLayout 已并行预加载，进入页面应已就绪
const { positions: newPositions, positionsTotal: totalCount } = storeToRefs(appStore)

const currentPage = ref(1)
const pageSize = ref(5)

const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return newPositions.value.slice(start, end)
})

// 点击卡片：直接跳到该岗位的「岗位演化分析」页（明确 mode）
function goEvolution(pos) {
  router.push({
    path: '/zhiyin/evolution-viewer',
    query: { id: pos.id, name: pos.name, mode: 'position' }
  })
}

// 手动刷新：强制重新拉一次（重新分析按钮）
function refreshList() {
  appStore.loadPositions(true)
}

// ---------- 标签生成（前端逻辑，不读 DB tags 字段） ----------
// 第一个标签固定为 "新兴岗位"
// 第二个标签按岗位类别动态分配 (AI驱动 / 数据驱动 / 硬件融合 / 业务驱动 / 多模态)
// 第三个标签是 "核心特质词"（岗位定义短描述）
function getTags(pos) {
  const tags = ['新兴岗位']
  // 标签 2：按岗位名关键词推断类别
  tags.push(inferCategory(pos.name, pos.industry, pos.coreSkills))
  // 标签 3：核心特质词（基于岗位名/技能推断的岗位定义短描述）
  tags.push(inferTrait(pos))
  return tags
}

function inferCategory(name = '', industry = '', skills = []) {
  const blob = `${name} ${industry} ${(skills || []).join(' ')}`
  if (/安全|合规|对齐|红队|脱敏/.test(blob)) return '安全合规'
  if (/机器人|具身|SLAM|ROS/.test(blob)) return '硬件融合'
  if (/数据|分析|BI|可视化|风控|标注/.test(blob)) return '数据驱动'
  if (/产品|运营|营销|咨询|架构|顾问/.test(blob)) return '业务驱动'
  if (/视频|图像|语音|多模态|数字人|3D/.test(blob)) return '多模态'
  if (/算力|GPU|推理|训练|MLOps|部署/.test(blob)) return 'AI基础设施'
  if (/前端|后端|数据库|向量/.test(blob)) return 'AI工程'
  if (/医疗|金融|驾驶|工业|教育/.test(blob)) return '行业落地'
  return 'AI驱动'
}

function inferTrait(pos) {
  const blob = `${pos.name} ${(pos.coreSkills || []).join(' ')}`
  // 简单关键词 → 特质短描述映射
  const traits = [
    [/Agent|智能体/,        '任务自动化编排'],
    [/RAG|向量|检索/,       '知识库问答'],
    [/训练|微调|RLHF/,      '模型定制训练'],
    [/推理|量化|TensorRT|vLLM/, '推理性能优化'],
    [/数据合成|数据增强/,    '合成数据生成'],
    [/评测|评估|Benchmark/, '效果评估体系'],
    [/产品经理|产品设计/,    '需求拆解与设计'],
    [/运营|内容运营/,       '内容生产运营'],
    [/机器人训练师|示教|遥操作/, '机器人示范训练'],
    [/具身|强化学习/,       '决策动作一体化'],
    [/ROS|运动控制|SLAM/,   '运动控制开发'],
    [/安全|注入|红队/,      '风险评估防御'],
    [/对齐|Constitutional|偏好/, '人类偏好对齐'],
    [/语音|ASR|TTS/,        '语音交互模型'],
    [/多模态|CLIP|VL/,      '跨模态理解生成'],
    [/视频生成|DiT|扩散/,    '视频生成研究'],
    [/数字人|NeRF|3D/,      '数字人研发'],
    [/合成数据|标注/,       '高质量数据制备'],
    [/知识图谱|本体/,       '结构化知识建模'],
    [/医疗|医学影像|DICOM/, '医疗场景落地'],
    [/风控|信贷|反欺诈/,    '金融风控建模'],
    [/智能驾驶|自动驾驶|BEV/, '端到端自动驾驶'],
    [/工业|缺陷|预测维护/,  '工业智能落地'],
    [/AI前端|流式渲染/,     'AI原生界面'],
    [/AI后端|FastAPI|gRPC/, 'AI原生服务'],
    [/向量数据库|Milvus|Qdrant/, '向量检索系统'],
    [/解决方案|架构师/,     '企业级架构设计'],
    [/咨询/,               '业务咨询陪伴'],
    [/训练师|微调|LoRA/,    '场景化模型微调'],
    [/教育|自适应/,         '自适应学习'],
    [/AIGC.*设计|Midjourney|ComfyUI/, 'AIGC设计'],
    [/具身数据|动捕|VR/,     '示范数据采集'],
    [/营销|案例包装/,       'B端市场推广'],
  ]
  for (const [re, trait] of traits) {
    if (re.test(blob)) return trait
  }
  return '新兴岗位实践'
}

// ---------- 技能标签分类 ----------
// 按技能名称分桶，返回对应的 class
function skillTagClass(skill) {
  const langs = /^(Python|Java|JavaScript|TypeScript|C\+\+|C#|Go|Rust|SQL|C\b|Shell|Ruby|PHP|Scala|Kotlin|Swift|Matlab|HTML|CSS)$/i
  const stacks = /(PyTorch|TensorFlow|Keras|Scikit|Pandas|NumPy|CUDA|TensorRT|vLLM|Kubernetes|Docker|Kubeflow|MLflow|Hadoop|Spark|Ray|DeepSpeed|Megatron|LangChain|LlamaIndex|HuggingFace|Transformers|FastAPI|gRPC|Flask|Django|Spring|React|Vue|Angular|Node\.js|Nginx|Prometheus|Grafana|Redis|Kafka|RabbitMQ|Elasticsearch|MongoDB|PostgreSQL|MySQL|Oracle|SQLite|Milvus|Qdrant|Weaviate|Pinecone|Neo4j|Faiss|LangGraph|MCP|ComfyUI|Stable Diffusion|Midjourney)/
  const methods = /(RAG|LLM|LangChain|Agent|MLOps|RLHF|LoRA|Prompt|Embedding|微调|对齐|推理|训练|评测|向量检索|微调|提示词|Agent编排|MCP协议|模型评估|业务建模|数据可视化|项目管理|用户研究|沟通|协作|团队|演讲|写作|英语|文档|学习方法)/
  if (langs.test(skill)) return 'tag-lang'
  if (stacks.test(skill)) return 'tag-stack'
  if (methods.test(skill)) return 'tag-method'
  return 'tag-default'
}

// ---------- 卡片配色已统一在 CSS 中处理（浅橙卡片 + 橙色按钮） ----------
// 不再需要 JS 端的 getCardColor()

// 兜底：如果 store 还没加载完（极端网络慢场景），这里再触发一次，store 内部会并发去重
onMounted(() => {
  if (!appStore.positionsLoaded) appStore.loadPositions()
})
</script>

<style scoped>
.position-discover {
  max-width: 1200px;
  margin: 0 auto;
  padding: 12px 3px 32px;  /* 顶距由 24px 缩到 12px，让卡片更贴近横栏 */
  box-sizing: border-box;
  /* 页面背景纯白 */
  background: #FFFFFF;
  min-height: 100vh;
  position: relative;  /* 让 .page-header 能 absolute 到容器外右侧 */
}

/* 页面顶部操作条：「重新分析」按钮右对齐、位于卡片上方文档流内，不被右侧内容覆盖 */
.page-header {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin: 0 0 14px;
}

.header-btn {
  /* 默认按钮尺寸，可通过 size 或 padding 调整 */
  font-size: 13px;
  padding: 8px 18px;
}
.page-title {
  font-size: 22px;
  font-weight: 700;
  color: #303133;
  margin: 0 0 4px 0;
}
.page-subtitle {
  font-size: 14px;
  color: #909399;
}

/* ===== 卡片列表 ===== */
.card-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-bottom: 20px;
}

.position-card {
  display: flex;
  align-items: stretch;
  border-radius: 14px;
  padding: 22px 24px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  border: 1px solid rgba(245, 108, 45, 0.12);
  gap: 24px;
  min-width: 0;
  overflow: hidden;
  /* 卡片浅橙色背景 */
  background: #FFF8F2;
  box-shadow: 0 2px 8px rgba(245, 108, 45, 0.06);
  width: 100%;
  box-sizing: border-box;
}
.position-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 108, 45, 0.15);
}

/* ===== 左侧：岗位名 + 标签 + 简要说明 ===== */
.card-left {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 280px;
  flex-shrink: 0;
  min-width: 0;
  padding-top: 2px;
}
.card-name {
  font-size: 17px;
  font-weight: 700;
  color: #303133;
  margin: 0;
  line-height: 1.3;
}
.card-tags {
  display: flex;
  flex-wrap: nowrap;  /* 强制一行 */
  gap: 6px;
  overflow: hidden;
}
/* 标签 chip：白底 + 浅橙边框 + 浅橙文字（淡一点）*/
.card-tag {
  font-size: 12px;
  padding: 4px 14px;
  border-radius: 16px;
  white-space: nowrap;
  font-weight: 500;
  background: #FFFFFF;
  color: #F8A178;  /* 淡橙文字 */
  border: 1px solid rgba(245, 108, 45, 0.18);
}
/* 第一个标签主橙淡一点（不饱和）*/
.tag-style-0 {
  background: #FFE0CC;
  color: #F56C2D;
  border-color: rgba(245, 108, 45, 0.18);
}
/* 第二、三个标签更淡 */
.tag-style-1, .tag-style-2 {
  background: #FFFFFF;
  color: #F8A178;
  border-color: rgba(245, 108, 45, 0.16);
}
.card-desc {
  font-size: 12px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* ===== 4 列信息区 ===== */
.card-cols {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
  min-width: 0;
  justify-content: center;
}

.cols-header {
  display: flex;
  align-items: center;
}
.ch-item {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
  letter-spacing: 0.5px;
}

.cols-body {
  display: flex;
  align-items: center;
}

/* 四列宽度 — 核心技能列加 margin-left 拉开距离 */
.ch-heat, .cb-heat    { width: 130px; flex-shrink: 0; }
.ch-time, .cb-time    { width: 90px;  flex-shrink: 0; }
.ch-source, .cb-source { width: 220px; flex-shrink: 0; margin-right: 24px; }
.ch-skills, .cb-skills { flex: 1; min-width: 0; }

.cb-heat :deep(.el-rate__icon) {
  font-size: 16px;
  margin-right: 2px;
}
.cb-heat :deep(.el-rate__text) {
  font-size: 12px;
  color: #F56C2D;
  font-weight: 600;
}

.time-val {
  font-size: 22px;
  font-weight: 700;
  color: #303133;
}

/* 来源数据：两个浅橙色大方块按钮（颜色淡一点） */
.source-grid {
  display: flex;
  gap: 10px;
}
.source-block {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #FFF5EC;  /* 更浅的橙底 */
  border-radius: 10px;
  padding: 8px 14px;
  flex: 1;
  min-width: 0;
  border: 1px solid rgba(245, 108, 45, 0.14);
}
.source-icon {
  flex-shrink: 0;
}
.source-text {
  display: flex;
  flex-direction: column;
  gap: 0;
  min-width: 0;
}
.source-num {
  font-size: 16px;
  font-weight: 700;
  color: #F56C2D;
  line-height: 1.1;
}
.source-desc {
  font-size: 11px;
  color: #B07B5E;
  white-space: nowrap;
}

/* 核心技能标签：全部走橙色系（更淡） */
.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.skill-tag {
  font-size: 12px;
  padding: 5px 14px;
  border-radius: 14px;
  white-space: nowrap;
  font-weight: 500;
  background: #FFFFFF;
  color: #F8A178;  /* 默认淡橙文字 */
  border: 1px solid rgba(245, 108, 45, 0.16);
}
/* 编程语言 */
.tag-lang {
  background: #FFFFFF;
  color: #F8A178;
  border-color: rgba(245, 108, 45, 0.22);
}
/* 技术栈/框架 */
.tag-stack {
  background: #FFFFFF;
  color: #F8A178;
  border-color: rgba(245, 108, 45, 0.18);
}
/* 方法论/沟通 */
.tag-method {
  background: #FFFFFF;
  color: #F8A178;
  border-color: rgba(245, 108, 45, 0.14);
}
/* 默认 */
.tag-default {
  background: #FFFFFF;
  color: #909399;
  border-color: rgba(96, 98, 102, 0.12);
}

/* 右侧箭头 */
.card-arrow {
  flex-shrink: 0;
  align-self: center;
  opacity: 0.45;
  color: #909399 !important;
}

/* 底部分页 */
.list-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
}
.total-text {
  font-size: 14px;
  color: #909399;
}
</style>