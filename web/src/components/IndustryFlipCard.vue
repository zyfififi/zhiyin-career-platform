<template>
  <div class="flip-card" :class="{ 'is-flipped': flipped }" @click="flipped = !flipped">
    <div class="flip-inner">
      <!-- 正面：行业配图（Pexels 统一高端图）+ 行业名 + 应用案例 + 岗位价值 -->
      <div class="flip-face flip-front">
        <div class="flip-image" :style="imageStyle">
          <img
            v-if="effectiveImageUrl"
            :src="effectiveImageUrl"
            :alt="scenario.name"
            class="flip-image-photo"
            loading="lazy"
            referrerpolicy="no-referrer"
            @error="onImgError"
          />
          <component v-else :is="iconComponent" class="flip-image-svg" />
          <div class="flip-image-tag">{{ industryName }}</div>
        </div>
        <div class="flip-content">
          <div class="flip-block">
            <div class="flip-block-label">应用案例</div>
            <div class="flip-block-text">{{ scenario.case }}</div>
          </div>
          <div class="flip-block">
            <div class="flip-block-label">岗位价值</div>
            <div class="flip-block-text">{{ scenario.value }}</div>
          </div>
        </div>
        <div class="flip-hint">点击翻转查看该岗位在此行业的具体实践 →</div>
      </div>

      <!-- 反面：岗位 × 行业 的实践路径 -->
      <div class="flip-face flip-back">
        <div class="flip-back-hd">
          <el-icon :size="18" color="#F56C2D"><Aim /></el-icon>
          <span class="flip-back-title">{{ scenario.name }} · 岗位落地路径</span>
        </div>
        <ul class="flip-steps">
          <li v-for="(step, idx) in steps" :key="idx">
            <span class="step-no">{{ idx + 1 }}</span>
            <span class="step-text">{{ step }}</span>
          </li>
        </ul>
        <div class="flip-hint flip-hint-back">← 点击翻转回正面</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { Aim } from '@element-plus/icons-vue'
import financeIndustryImg from '@/assets/R-C.jpg'
import medicalIndustryImg from '@/assets/medical.jpg'
import ecommerceIndustryImg from '@/assets/ecommerce.jpg'
import educationIndustryImg from '@/assets/education.jpg'

const props = defineProps({
  scenario: { type: Object, required: true },   // { name, case, value } 或 { case, industry }
  index: { type: Number, default: 0 },          // 行业卡片序号，决定取第几张配图
})

const flipped = ref(false)

// ---------------------------------------------------------------------------
// 行业配图：3 张已核验可访问的 Pexels 高端摄影作品，按卡片序号轮流取图。
// 加载失败回退到 inline SVG。
// ---------------------------------------------------------------------------
const SCENARIO_IMAGES = [
  'https://images.pexels.com/photos/373543/pexels-photo-373543.jpeg?auto=compress&cs=tinysrgb&w=800',
  'https://images.pexels.com/photos/318236/pexels-photo-318236.jpeg?auto=compress&cs=tinysrgb&w=800',
  'https://images.pexels.com/photos/844124/pexels-photo-844124.jpeg?auto=compress&cs=tinysrgb&w=800',
]

// 行业名：兼容 {case, industry} 与 {case, name, value} 两种场景结构，去掉"行业"后缀
const industryName = computed(() =>
  String(props.scenario?.industry || props.scenario?.name || props.scenario?.case || '').replace(/行业$/, '')
)

const imageFailed = ref(false)
const effectiveImageUrl = computed(() => {
  if (imageFailed.value || !props.scenario) return ''
  // 金融/医疗/电商/教育行业使用专属本地贴图，其余行业按序号轮换 3 张 Pexels 高端图
  if (industryName.value === '金融') return financeIndustryImg
  if (industryName.value === '医疗') return medicalIndustryImg
  if (industryName.value === '电商') return ecommerceIndustryImg
  if (industryName.value === '教育') return educationIndustryImg
  return SCENARIO_IMAGES[props.index % SCENARIO_IMAGES.length]
})

// 图片加载失败时回退到 SVG（hide <img>，模板里 v-if 会重新渲染 SVG）
function onImgError() {
  imageFailed.value = true
}

// ---------------------------------------------------------------------------
// 行业图标库：按 `scenario.name` 映射 inline SVG。
// 关键规则：同一行业跨岗位完全一致（同一 path / 同一色板），只换 `name` 文字。
// ---------------------------------------------------------------------------
const ICONS = {
  // 金融：钱币 / 银行 / 涨跌
  '金融': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 22, fill: '#FDE9CF', stroke: '#F56C2D', 'stroke-width': 3 }),
      h('path', { d: 'M32 14 V50 M24 22 H40 M22 30 H42 M24 40 H40', stroke: '#F56C2D', 'stroke-width': 3, 'stroke-linecap': 'round', fill: 'none' }),
      h('circle', { cx: 32, cy: 32, r: 4, fill: '#F56C2D' }),
    ])
  ),
  // 医疗：红十字 / 听诊器
  '医疗': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 24, fill: '#FFE3E3', stroke: '#E5454D', 'stroke-width': 3 }),
      h('path', { d: 'M32 16 V48 M16 32 H48', stroke: '#E5454D', 'stroke-width': 6, 'stroke-linecap': 'round' }),
    ])
  ),
  // 教育：黑板 / 书本
  '教育': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 8, y: 14, width: 48, height: 32, rx: 3, fill: '#2F4756', stroke: '#1F2D3A', 'stroke-width': 2 }),
      h('path', { d: 'M14 22 H46 M14 30 H40 M14 38 H32', stroke: '#FFE0A8', 'stroke-width': 2.5, 'stroke-linecap': 'round' }),
      h('rect', { x: 24, y: 48, width: 16, height: 4, rx: 1.5, fill: '#7A4A2B' }),
    ])
  ),
  // 法律：天平衡量 / 法槌
  '法律': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 30, y: 12, width: 4, height: 40, fill: '#5C6BC0' }),
      h('rect', { x: 18, y: 50, width: 28, height: 4, rx: 1, fill: '#5C6BC0' }),
      h('path', { d: 'M32 18 L18 32 L46 32 Z', fill: 'none', stroke: '#5C6BC0', 'stroke-width': 3, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 32, cy: 22, r: 3, fill: '#FFB74D' }),
    ])
  ),
  // 制造：齿轮 / 工厂
  '制造': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', {
        d: 'M32 8 L36 16 L44 14 L42 22 L50 26 L44 32 L50 38 L42 42 L44 50 L36 48 L32 56 L28 48 L20 50 L22 42 L14 38 L20 32 L14 26 L22 22 L20 14 L28 16 Z',
        fill: '#FFB74D', stroke: '#E69100', 'stroke-width': 2, 'stroke-linejoin': 'round',
      }),
      h('circle', { cx: 32, cy: 32, r: 8, fill: '#FFFFFF', stroke: '#E69100', 'stroke-width': 2 }),
    ])
  ),
  // 汽车：方向盘 / 车形
  '汽车': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 22, fill: '#E3F2FD', stroke: '#1976D2', 'stroke-width': 3 }),
      h('circle', { cx: 32, cy: 32, r: 6, fill: '#1976D2' }),
      h('path', { d: 'M32 14 V26 M32 38 V50 M14 32 H26 M38 32 H50', stroke: '#1976D2', 'stroke-width': 3, 'stroke-linecap': 'round' }),
    ])
  ),
  // 机器人：机器人头
  '机器人': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 14, y: 18, width: 36, height: 30, rx: 6, fill: '#CFD8DC', stroke: '#455A64', 'stroke-width': 2 }),
      h('circle', { cx: 24, cy: 30, r: 4, fill: '#00BCD4' }),
      h('circle', { cx: 40, cy: 30, r: 4, fill: '#00BCD4' }),
      h('rect', { x: 24, y: 38, width: 16, height: 4, rx: 1, fill: '#455A64' }),
      h('line', { x1: 32, y1: 18, x2: 32, y2: 10, stroke: '#455A64', 'stroke-width': 3 }),
      h('circle', { cx: 32, cy: 8, r: 3, fill: '#00BCD4' }),
    ])
  ),
  // 网络安全：盾牌
  '网络安全': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M32 8 L52 16 V32 C52 44 42 52 32 56 C22 52 12 44 12 32 V16 Z', fill: '#E8F5E9', stroke: '#2E7D32', 'stroke-width': 3, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M22 32 L30 40 L44 24', stroke: '#2E7D32', 'stroke-width': 4, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
    ])
  ),
  // 物流：卡车 / 包裹
  '物流': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 6, y: 22, width: 32, height: 22, rx: 2, fill: '#FFCCBC', stroke: '#D84315', 'stroke-width': 2 }),
      h('path', { d: 'M38 28 H50 L58 36 V44 H38 Z', fill: '#FFAB91', stroke: '#D84315', 'stroke-width': 2, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 18, cy: 48, r: 5, fill: '#37474F' }),
      h('circle', { cx: 46, cy: 48, r: 5, fill: '#37474F' }),
    ])
  ),
  // 零售：购物袋
  '零售': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M14 22 H50 L46 54 H18 Z', fill: '#F8BBD0', stroke: '#AD1457', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M24 22 V16 C24 12 28 10 32 10 C36 10 40 12 40 16 V22', fill: 'none', stroke: '#AD1457', 'stroke-width': 2.5, 'stroke-linecap': 'round' }),
    ])
  ),
  // 文娱传媒：播放 / 摄像机
  '文娱传媒': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 8, y: 20, width: 48, height: 28, rx: 4, fill: '#D1C4E9', stroke: '#4527A0', 'stroke-width': 2 }),
      h('path', { d: 'M26 28 L42 34 L26 40 Z', fill: '#4527A0' }),
    ])
  ),
  // 电商：购物车
  '电商': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M10 14 H18 L24 44 H48 L54 22 H22', stroke: '#FB8C00', 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('circle', { cx: 28, cy: 52, r: 4, fill: '#FB8C00' }),
      h('circle', { cx: 46, cy: 52, r: 4, fill: '#FB8C00' }),
    ])
  ),
  // 营销：扩音器
  '营销': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M12 24 H22 L44 14 V50 L22 40 H12 Z', fill: '#FFE082', stroke: '#F57F17', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M48 22 C52 26 52 38 48 42', stroke: '#F57F17', 'stroke-width': 2.5, fill: 'none', 'stroke-linecap': 'round' }),
      h('line', { x1: 18, y1: 40, x2: 18, y2: 52, stroke: '#F57F17', 'stroke-width': 3, 'stroke-linecap': 'round' }),
    ])
  ),
  // 农业：麦穗 / 树
  '农业': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M32 10 C20 18 18 30 22 40 C26 50 32 56 32 56 C32 56 38 50 42 40 C46 30 44 18 32 10 Z', fill: '#C5E1A5', stroke: '#558B2F', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('line', { x1: 32, y1: 18, x2: 32, y2: 56, stroke: '#558B2F', 'stroke-width': 2.5 }),
    ])
  ),
  // 能源：闪电
  '能源': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 22, fill: '#FFF59D', stroke: '#F9A825', 'stroke-width': 3 }),
      h('path', { d: 'M34 12 L20 36 H30 L26 52 L42 28 H32 L36 12 Z', fill: '#F9A825', stroke: '#F9A825', 'stroke-width': 1, 'stroke-linejoin': 'round' }),
    ])
  ),
  // 环保：叶子
  '环保': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M52 12 C32 12 14 22 14 42 C14 50 22 52 28 50 C44 46 52 28 52 12 Z', fill: '#A5D6A7', stroke: '#2E7D32', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M20 48 C28 38 38 28 50 18', stroke: '#2E7D32', 'stroke-width': 2, fill: 'none', 'stroke-linecap': 'round' }),
    ])
  ),
  // 出行：车辆
  '出行': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M8 38 L12 26 C13 22 16 20 20 20 H44 C48 20 51 22 52 26 L56 38 V46 H8 Z', fill: '#BBDEFB', stroke: '#1565C0', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 20, cy: 46, r: 5, fill: '#37474F' }),
      h('circle', { cx: 44, cy: 46, r: 5, fill: '#37474F' }),
    ])
  ),
  // 航天：火箭 / 卫星
  '航天': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M32 6 C40 14 42 24 42 36 H22 C22 24 24 14 32 6 Z', fill: '#CFD8DC', stroke: '#37474F', 'stroke-width': 2, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 32, cy: 22, r: 4, fill: '#42A5F5' }),
      h('path', { d: 'M22 36 L16 50 L24 46 L28 50 L32 40 Z', fill: '#F44336', stroke: '#37474F', 'stroke-width': 1.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M42 36 L48 50 L40 46 L36 50 L32 40 Z', fill: '#F44336', stroke: '#37474F', 'stroke-width': 1.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M28 50 H36 V58 H28 Z', fill: '#FBC02D' }),
    ])
  ),
  // 无人机：四旋翼
  '无人机': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 14, cy: 14, r: 8, fill: 'none', stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('circle', { cx: 50, cy: 14, r: 8, fill: 'none', stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('circle', { cx: 14, cy: 50, r: 8, fill: 'none', stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('circle', { cx: 50, cy: 50, r: 8, fill: 'none', stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('rect', { x: 26, y: 26, width: 12, height: 12, rx: 2, fill: '#7B1FA2' }),
      h('line', { x1: 22, y1: 14, x2: 26, y2: 26, stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('line', { x1: 42, y1: 14, x2: 38, y2: 26, stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('line', { x1: 22, y1: 50, x2: 26, y2: 38, stroke: '#7B1FA2', 'stroke-width': 2 }),
      h('line', { x1: 42, y1: 50, x2: 38, y2: 38, stroke: '#7B1FA2', 'stroke-width': 2 }),
    ])
  ),
  // 游戏：手柄
  '游戏': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M8 28 C8 20 14 16 22 16 H42 C50 16 56 20 56 28 C56 38 50 48 42 48 C36 48 34 42 32 42 C30 42 28 48 22 48 C14 48 8 38 8 28 Z', fill: '#B39DDB', stroke: '#4527A0', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 20, cy: 26, r: 3, fill: '#FFFFFF' }),
      h('circle', { cx: 44, cy: 26, r: 3, fill: '#FFFFFF' }),
    ])
  ),
  // 餐饮：刀叉
  '餐饮': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M18 12 V52 M14 12 V20 C14 24 18 24 22 20 V12', stroke: '#E64A19', 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round' }),
      h('path', { d: 'M44 12 V32 C44 40 48 44 50 44 V12', stroke: '#E64A19', 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round' }),
    ])
  ),
  // 通信：信号塔
  '通信': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M32 52 V20', stroke: '#00838F', 'stroke-width': 3, 'stroke-linecap': 'round' }),
      h('path', { d: 'M16 52 L48 52', stroke: '#00838F', 'stroke-width': 3, 'stroke-linecap': 'round' }),
      h('path', { d: 'M22 20 C18 16 18 12 22 10 M42 20 C46 16 46 12 42 10', stroke: '#00838F', 'stroke-width': 2.5, fill: 'none', 'stroke-linecap': 'round' }),
      h('circle', { cx: 32, cy: 16, r: 4, fill: '#00838F' }),
    ])
  ),
  // 政务：政府大楼
  '政务': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M8 28 L32 12 L56 28', fill: '#FFCDD2', stroke: '#C62828', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('rect', { x: 12, y: 28, width: 40, height: 24, fill: '#FFEBEE', stroke: '#C62828', 'stroke-width': 2 }),
      h('line', { x1: 22, y1: 28, x2: 22, y2: 52, stroke: '#C62828', 'stroke-width': 2 }),
      h('line', { x1: 32, y1: 28, x2: 32, y2: 52, stroke: '#C62828', 'stroke-width': 2 }),
      h('line', { x1: 42, y1: 28, x2: 42, y2: 52, stroke: '#C62828', 'stroke-width': 2 }),
      h('rect', { x: 28, y: 42, width: 8, height: 10, fill: '#C62828' }),
    ])
  ),
  // 气象：云 + 闪电
  '气象': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M16 32 C12 32 8 28 8 24 C8 18 14 14 20 16 C22 10 28 8 34 10 C40 8 46 12 48 18 C54 18 58 22 58 28 C58 32 54 34 50 34 H18 C16 34 16 32 16 32 Z', fill: '#B3E5FC', stroke: '#0277BD', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M28 38 L24 48 H30 L26 56 L36 44 H30 L34 38 Z', fill: '#FBC02D', stroke: '#F57F17', 'stroke-width': 1, 'stroke-linejoin': 'round' }),
    ])
  ),
  // 信息技术：电脑 / 服务器
  '信息技术': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 10, y: 14, width: 44, height: 30, rx: 3, fill: '#C5CAE9', stroke: '#283593', 'stroke-width': 2.5 }),
      h('rect', { x: 16, y: 20, width: 32, height: 18, fill: '#FFFFFF' }),
      h('line', { x1: 22, y1: 26, x2: 34, y2: 26, stroke: '#283593', 'stroke-width': 2, 'stroke-linecap': 'round' }),
      h('line', { x1: 22, y1: 32, x2: 38, y2: 32, stroke: '#283593', 'stroke-width': 2, 'stroke-linecap': 'round' }),
      h('path', { d: 'M20 50 H44 L40 56 H24 Z', fill: '#9FA8DA', stroke: '#283593', 'stroke-width': 2, 'stroke-linejoin': 'round' }),
    ])
  ),
  // 数据：柱状图
  '数据': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 12, y: 36, width: 8, height: 16, fill: '#90CAF9' }),
      h('rect', { x: 24, y: 26, width: 8, height: 26, fill: '#42A5F5' }),
      h('rect', { x: 36, y: 18, width: 8, height: 34, fill: '#1976D2' }),
      h('rect', { x: 48, y: 30, width: 8, height: 22, fill: '#1565C0' }),
      h('line', { x1: 8, y1: 52, x2: 58, y2: 52, stroke: '#37474F', 'stroke-width': 2, 'stroke-linecap': 'round' }),
    ])
  ),
  // 硬件：芯片
  '硬件': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 16, y: 16, width: 32, height: 32, rx: 3, fill: '#B0BEC5', stroke: '#37474F', 'stroke-width': 2.5 }),
      h('rect', { x: 24, y: 24, width: 16, height: 16, rx: 2, fill: '#546E7A', stroke: '#37474F', 'stroke-width': 2 }),
      h('g', { stroke: '#37474F', 'stroke-width': 2 }, [
        h('line', { x1: 22, y1: 12, x2: 22, y2: 16 }),
        h('line', { x1: 30, y1: 12, x2: 30, y2: 16 }),
        h('line', { x1: 38, y1: 12, x2: 38, y2: 16 }),
        h('line', { x1: 22, y1: 48, x2: 22, y2: 52 }),
        h('line', { x1: 30, y1: 48, x2: 30, y2: 52 }),
        h('line', { x1: 38, y1: 48, x2: 38, y2: 52 }),
        h('line', { x1: 12, y1: 22, x2: 16, y2: 22 }),
        h('line', { x1: 12, y1: 30, x2: 16, y2: 30 }),
        h('line', { x1: 12, y1: 38, x2: 16, y2: 38 }),
        h('line', { x1: 48, y1: 22, x2: 52, y2: 22 }),
        h('line', { x1: 48, y1: 30, x2: 52, y2: 30 }),
        h('line', { x1: 48, y1: 38, x2: 52, y2: 38 }),
      ]),
    ])
  ),
  // 设计：调色板
  '设计': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M32 10 C18 10 8 20 8 32 C8 42 16 50 26 50 C30 50 30 46 32 44 C34 42 38 42 42 42 C50 42 56 36 56 28 C56 16 46 10 32 10 Z', fill: '#F8BBD0', stroke: '#AD1457', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 20, cy: 24, r: 4, fill: '#FFEB3B' }),
      h('circle', { cx: 32, cy: 18, r: 4, fill: '#03A9F4' }),
      h('circle', { cx: 44, cy: 24, r: 4, fill: '#4CAF50' }),
      h('circle', { cx: 22, cy: 36, r: 4, fill: '#FF5722' }),
    ])
  ),
  // 互联网：地球 / 网络
  '互联网': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 22, fill: '#E1F5FE', stroke: '#0277BD', 'stroke-width': 3 }),
      h('ellipse', { cx: 32, cy: 32, rx: 22, ry: 8, fill: 'none', stroke: '#0277BD', 'stroke-width': 2 }),
      h('ellipse', { cx: 32, cy: 32, rx: 8, ry: 22, fill: 'none', stroke: '#0277BD', 'stroke-width': 2 }),
      h('line', { x1: 10, y1: 32, x2: 54, y2: 32, stroke: '#0277BD', 'stroke-width': 2 }),
    ])
  ),
  // 人工智能：大脑
  '人工智能': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M22 18 C16 18 12 22 12 28 C10 28 8 30 8 34 C8 38 10 40 14 40 C14 46 18 50 24 50 H40 C46 50 50 46 50 40 C54 40 56 38 56 34 C56 30 54 28 52 28 C52 22 48 18 42 18 C40 14 36 12 32 12 C28 12 24 14 22 18 Z', fill: '#D1C4E9', stroke: '#4527A0', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 24, cy: 30, r: 2.5, fill: '#4527A0' }),
      h('circle', { cx: 40, cy: 30, r: 2.5, fill: '#4527A0' }),
      h('circle', { cx: 32, cy: 40, r: 2.5, fill: '#4527A0' }),
    ])
  ),
  // AIGC：调色板+AI
  'AIGC': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 8, y: 14, width: 48, height: 36, rx: 4, fill: '#E1BEE7', stroke: '#6A1B9A', 'stroke-width': 2.5 }),
      h('circle', { cx: 22, cy: 24, r: 3, fill: '#FFEB3B' }),
      h('circle', { cx: 32, cy: 24, r: 3, fill: '#03A9F4' }),
      h('circle', { cx: 42, cy: 24, r: 3, fill: '#4CAF50' }),
      h('path', { d: 'M16 36 H48 V44 H16 Z', fill: '#FFFFFF', stroke: '#6A1B9A', 'stroke-width': 1.5 }),
      h('path', { d: 'M22 40 L26 36 L30 42 L34 38 L38 40', stroke: '#6A1B9A', 'stroke-width': 1.5, fill: 'none' }),
    ])
  ),
  // 企业服务：大楼
  '企业服务': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 12, y: 18, width: 40, height: 38, fill: '#CFD8DC', stroke: '#37474F', 'stroke-width': 2.5 }),
      h('g', { fill: '#FFFFFF', stroke: '#37474F', 'stroke-width': 1.5 }, [
        h('rect', { x: 18, y: 24, width: 6, height: 6 }),
        h('rect', { x: 29, y: 24, width: 6, height: 6 }),
        h('rect', { x: 40, y: 24, width: 6, height: 6 }),
        h('rect', { x: 18, y: 34, width: 6, height: 6 }),
        h('rect', { x: 29, y: 34, width: 6, height: 6 }),
        h('rect', { x: 40, y: 34, width: 6, height: 6 }),
      ]),
      h('rect', { x: 27, y: 44, width: 10, height: 12, fill: '#37474F' }),
    ])
  ),
  // 咨询服务：对话气泡
  '咨询服务': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M10 18 C10 14 14 12 18 12 H46 C50 12 54 14 54 18 V36 C54 40 50 42 46 42 H26 L18 50 V42 C14 42 10 40 10 36 Z', fill: '#B3E5FC', stroke: '#01579B', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 22, cy: 27, r: 2.5, fill: '#01579B' }),
      h('circle', { cx: 32, cy: 27, r: 2.5, fill: '#01579B' }),
      h('circle', { cx: 42, cy: 27, r: 2.5, fill: '#01579B' }),
    ])
  ),
  // 区块链：链条 / 区块
  '区块链': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 8, y: 22, width: 16, height: 12, rx: 2, fill: '#FFB74D', stroke: '#E65100', 'stroke-width': 2 }),
      h('rect', { x: 24, y: 30, width: 16, height: 12, rx: 2, fill: '#FF9800', stroke: '#E65100', 'stroke-width': 2 }),
      h('rect', { x: 40, y: 22, width: 16, height: 12, rx: 2, fill: '#FB8C00', stroke: '#E65100', 'stroke-width': 2 }),
      h('line', { x1: 24, y1: 28, x2: 24, y2: 36, stroke: '#E65100', 'stroke-width': 2 }),
      h('line', { x1: 40, y1: 28, x2: 40, y2: 36, stroke: '#E65100', 'stroke-width': 2 }),
    ])
  ),
  // 半导体：电路
  '半导体': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 22, y: 22, width: 20, height: 20, rx: 2, fill: '#90A4AE', stroke: '#263238', 'stroke-width': 2.5 }),
      h('circle', { cx: 32, cy: 32, r: 4, fill: '#263238' }),
      h('g', { stroke: '#263238', 'stroke-width': 2, fill: 'none' }, [
        h('path', { d: 'M32 14 V22 M32 42 V50 M14 32 H22 M42 32 H50 M20 20 L22 22 M42 22 L44 20 M22 42 L20 44 M42 42 L44 44' }),
      ]),
    ])
  ),
  // 生物医药：DNA / 试管
  '生物医药': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M16 12 C36 20 36 28 16 36 C36 44 36 52 16 60', fill: 'none', stroke: '#AD1457', 'stroke-width': 3, 'stroke-linecap': 'round' }),
      h('path', { d: 'M48 12 C28 20 28 28 48 36 C28 44 28 52 48 60', fill: 'none', stroke: '#AD1457', 'stroke-width': 3, 'stroke-linecap': 'round' }),
      h('line', { x1: 22, y1: 20, x2: 42, y2: 20, stroke: '#AD1457', 'stroke-width': 2 }),
      h('line', { x1: 22, y1: 32, x2: 42, y2: 32, stroke: '#AD1457', 'stroke-width': 2 }),
      h('line', { x1: 22, y1: 44, x2: 42, y2: 44, stroke: '#AD1457', 'stroke-width': 2 }),
    ])
  ),
  // 云计算：云
  '云计算': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('path', { d: 'M18 40 C12 40 8 36 8 30 C8 24 14 20 20 22 C22 16 28 14 34 16 C40 14 46 18 48 24 C54 24 58 28 58 34 C58 40 54 42 50 42 H20 C18 42 18 40 18 40 Z', fill: '#B3E5FC', stroke: '#0277BD', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      h('path', { d: 'M28 48 V52 M32 48 V52 M36 48 V52', stroke: '#0277BD', 'stroke-width': 2, 'stroke-linecap': 'round' }),
    ])
  ),
  // 供应链：货车
  '供应链': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 6, y: 24, width: 28, height: 18, rx: 2, fill: '#C8E6C9', stroke: '#2E7D32', 'stroke-width': 2 }),
      h('path', { d: 'M34 28 H46 L54 36 V42 H34 Z', fill: '#A5D6A7', stroke: '#2E7D32', 'stroke-width': 2, 'stroke-linejoin': 'round' }),
      h('circle', { cx: 16, cy: 46, r: 4, fill: '#37474F' }),
      h('circle', { cx: 44, cy: 46, r: 4, fill: '#37474F' }),
      h('path', { d: 'M12 28 L16 24 L24 24 L28 28', stroke: '#2E7D32', 'stroke-width': 1.5, fill: 'none' }),
    ])
  ),
  // 新零售：手机 + 心
  '新零售': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('rect', { x: 18, y: 10, width: 28, height: 44, rx: 4, fill: '#F8BBD0', stroke: '#AD1457', 'stroke-width': 2.5 }),
      h('path', { d: 'M32 42 C28 38 24 36 24 32 C24 28 28 26 32 30 C36 26 40 28 40 32 C40 36 36 38 32 42 Z', fill: '#E91E63' }),
      h('circle', { cx: 32, cy: 48, r: 2, fill: '#AD1457' }),
    ])
  ),
  // 跨境电商：地球 + 货
  '跨境电商': () => (
    h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
      h('circle', { cx: 32, cy: 32, r: 20, fill: '#E1F5FE', stroke: '#01579B', 'stroke-width': 2.5 }),
      h('ellipse', { cx: 32, cy: 32, rx: 20, ry: 8, fill: 'none', stroke: '#01579B', 'stroke-width': 1.8 }),
      h('line', { x1: 12, y1: 32, x2: 52, y2: 32, stroke: '#01579B', 'stroke-width': 1.8 }),
      h('rect', { x: 26, y: 26, width: 12, height: 12, rx: 1, fill: '#FF9800', stroke: '#E65100', 'stroke-width': 1.5 }),
    ])
  ),
}

// 兜底：未匹配行业显示通用图标
const DEFAULT_ICON = () => (
  h('svg', { viewBox: '0 0 64 64', width: '88', height: '88' }, [
    h('rect', { x: 10, y: 14, width: 44, height: 36, rx: 4, fill: '#E0E0E0', stroke: '#757575', 'stroke-width': 2.5 }),
    h('circle', { cx: 32, cy: 32, r: 10, fill: '#FFFFFF', stroke: '#757575', 'stroke-width': 2 }),
    h('circle', { cx: 32, cy: 32, r: 3, fill: '#757575' }),
  ])
)

const iconComponent = computed(() => ICONS[industryName.value] || DEFAULT_ICON)

// 行业名 → 配色（统一色板：同行业跨岗位一致）
const INDUSTRY_COLORS = {
  '金融':     '#FDE9CF',
  '医疗':     '#FFE3E3',
  '教育':     '#2F4756',
  '法律':     '#E8EAF6',
  '制造':     '#FFF3E0',
  '汽车':     '#E3F2FD',
  '机器人':   '#ECEFF1',
  '网络安全': '#E8F5E9',
  '物流':     '#FBE9E7',
  '零售':     '#FCE4EC',
  '文娱传媒': '#EDE7F6',
  '电商':     '#FFF3E0',
  '营销':     '#FFF8E1',
  '农业':     '#F1F8E9',
  '能源':     '#FFFDE7',
  '环保':     '#E8F5E9',
  '出行':     '#E3F2FD',
  '航天':     '#ECEFF1',
  '无人机':   '#F3E5F5',
  '游戏':     '#EDE7F6',
  '餐饮':     '#FBE9E7',
  '通信':     '#E0F7FA',
  '政务':     '#FFEBEE',
  '气象':     '#E1F5FE',
  '信息技术': '#E8EAF6',
  '数据':     '#E3F2FD',
  '硬件':     '#ECEFF1',
  '设计':     '#FCE4EC',
  '互联网':   '#E1F5FE',
  '人工智能': '#EDE7F6',
  'AIGC':     '#F3E5F5',
  '企业服务': '#ECEFF1',
  '咨询服务': '#E1F5FE',
  '区块链':   '#FFF3E0',
  '半导体':   '#ECEFF1',
  '生物医药': '#FCE4EC',
  '云计算':   '#E1F5FE',
  '供应链':   '#E8F5E9',
  '新零售':   '#FCE4EC',
  '跨境电商': '#E1F5FE',
}

const imageStyle = computed(() => {
  const bg = INDUSTRY_COLORS[industryName.value] || '#F5F5F5'
  return {
    background: `linear-gradient(135deg, ${bg} 0%, #FFFFFF 100%)`,
  }
})

// 反面内容：根据 name / case 给出 3 步实践路径（模板生成，无需 DB）
const steps = computed(() => {
  const name = props.scenario?.name || '该行业'
  const c = props.scenario?.case || 'AI 应用落地'
  return [
    `梳理 ${name} 现有业务流程，识别可由该岗位增强的关键环节（如：${c}）`,
    `基于岗位核心能力构建 ${name} 场景下的最小可用方案（MVP），验证业务价值`,
    `推广到 ${name} 行业更多业务线，建立评估指标与持续运营机制`,
  ]
})
</script>

<style scoped>
.flip-card {
  perspective: 1200px;
  cursor: pointer;
  width: 100%;
  height: 380px;
}
.flip-inner {
  position: relative;
  width: 100%;
  height: 100%;
  transition: transform 0.6s cubic-bezier(0.4, 0.0, 0.2, 1);
  transform-style: preserve-3d;
}
.is-flipped .flip-inner { transform: rotateY(180deg); }

.flip-face {
  position: absolute;
  inset: 0;
  -webkit-backface-visibility: hidden;
  backface-visibility: hidden;
  background: #FFFFFF;
  border: 1px solid #F0F0F0;
  border-radius: 14px;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 正面 */
.flip-front { padding: 0; }
.flip-image {
  position: relative;
  width: 100%;
  height: 130px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.flip-image-svg {
  display: block;
}
.flip-image-photo {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.flip-image-tag {
  position: absolute;
  top: 12px; left: 12px;
  z-index: 2;
  font-size: 15px;
  font-weight: 600;
  color: #FFFFFF;
  background: rgba(245, 108, 45, 0.92);
  padding: 5px 14px;
  border-radius: 8px;
}
.flip-content { padding: 16px 18px 8px; flex: 1; display: flex; flex-direction: column; gap: 12px; }
.flip-block-label { font-size: 13px; color: #909399; font-weight: 500; letter-spacing: 0.5px; margin-bottom: 4px; }
.flip-block-text { font-size: 16px; color: #303133; line-height: 1.7; font-weight: 500; }
.flip-hint {
  font-size: 12px; color: #C0C4CC; text-align: center; padding: 0 0 10px;
}

/* 反面 */
.flip-back { transform: rotateY(180deg); padding: 22px 24px; }
.flip-back-hd { display: flex; align-items: center; gap: 8px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px dashed #F0F0F0; }
.flip-back-title { font-size: 17px; font-weight: 600; color: #303133; }
.flip-steps { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; flex: 1; }
.flip-steps li { display: flex; gap: 12px; align-items: flex-start; font-size: 15px; color: #606266; line-height: 1.75; }
.step-no {
  flex-shrink: 0;
  width: 24px; height: 24px; border-radius: 50%;
  background: #FFE0CC; color: #F56C2D;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 13px;
}
.step-text { flex: 1; }
.flip-hint-back { color: #909399; }
</style>