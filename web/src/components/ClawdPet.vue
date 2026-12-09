<template>
  <div class="clawd-pet-root">
    <transition name="clawd-pop">
      <div v-if="bubble.show" class="clawd-pet-bubble">{{ bubble.text }}</div>
    </transition>
    <img
      class="clawd-pet-img"
      :src="current"
      :key="imgKey"
      alt="Clawd 桌宠"
      title="点击和 Clawd 聊天"
      draggable="false"
      @click="onClick"
      @dblclick="onDoubleClick"
    />
    <ClawdPetChat :visible="chatVisible" @close="chatVisible = false" />
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'

// —— 桌宠图片资源：全局替换为用户提供的 D:\1.png（仅替换图片资源，动画/事件逻辑不变） ——
import clawdIdle from '@/assets/pet/clawd/1.png'
import clawdBubble from '@/assets/pet/clawd/1.png'
import clawdIdleReading from '@/assets/pet/clawd/1.png'
import clawdThinking from '@/assets/pet/clawd/1.png'
import clawdTyping from '@/assets/pet/clawd/1.png'
import clawdBuilding from '@/assets/pet/clawd/1.png'
import clawdHeadphones from '@/assets/pet/clawd/1.png'
import clawdJuggling from '@/assets/pet/clawd/1.png'
import clawdDoubleJump from '@/assets/pet/clawd/1.png'
import clawdSweeping from '@/assets/pet/clawd/1.png'
import ClawdPetChat from './ClawdPetChat.vue'
import clawdCarrying from '@/assets/pet/clawd/1.png'
import clawdDebugger from '@/assets/pet/clawd/1.png'
import clawdConducting from '@/assets/pet/clawd/1.png'

defineOptions({ name: 'ClawdPet' })

const current = ref(clawdIdle)
const imgKey = ref(0)
const bubble = ref({ show: false, text: '' })
const chatVisible = ref(false)

// —— 动画序列定义 ——
const IDLE_SEQ = [
  { src: clawdIdle, dur: 6000 },
  { src: clawdBubble, dur: 4200 },
  { src: clawdIdleReading, dur: 6000 },
]
const WORK_POOL = [
  clawdThinking, clawdTyping, clawdBuilding, clawdHeadphones,
  clawdJuggling, clawdSweeping, clawdCarrying, clawdDebugger, clawdConducting,
]
const PHRASES = [
  '嗨！我是 Clawd 🦀',
  '加油加油！',
  '任务完成啦 🎉',
  '思考中…',
  '今天也要元气满满！',
  '偷偷摸一下鱼~',
  '代码会有的，Bug 也会有的',
]

let timers = []
let token = 0
let clickTimer = null
let bubbleTimer = null

function schedule(fn, ms) {
  const t = setTimeout(fn, ms)
  timers.push(t)
  return t
}
function clearAllTimers() {
  timers.forEach(clearTimeout)
  timers = []
  if (clickTimer) { clearTimeout(clickTimer); clickTimer = null }
  if (bubbleTimer) { clearTimeout(bubbleTimer); bubbleTimer = null }
}

// 设置当前动画；动画切换时用自增 token 使旧定时器失效，避免互相覆盖
function setAnim(src) {
  current.value = src
  imgKey.value += 1
}

function startIdle() {
  const my = ++token
  setAnim(clawdIdle)
  let elapsed = 0
  IDLE_SEQ.forEach((item) => {
    schedule(() => { if (my === token) setAnim(item.src) }, elapsed)
    elapsed += item.dur
  })
  schedule(() => { if (my === token) startIdle() }, elapsed)
}

// 周期性地随机播放一段工作动画（思考 / 打字 / 建造 / 杂耍 等）
function scheduleWork() {
  schedule(() => {
    const my = ++token
    setAnim(WORK_POOL[Math.floor(Math.random() * WORK_POOL.length)])
    schedule(() => { if (my === token) startIdle() }, 3000)
    scheduleWork()
  }, 12000 + Math.random() * 9000)
}

function say(text) {
  bubble.value = { show: true, text }
  if (bubbleTimer) clearTimeout(bubbleTimer)
  bubbleTimer = schedule(() => { bubble.value.show = false }, 2600)
}

// 单击：切换对话弹窗；双击：播放跳跃动画
function onClick() {
  if (clickTimer) { clearTimeout(clickTimer); clickTimer = null; return }
  clickTimer = schedule(() => {
    clickTimer = null
    chatVisible.value = !chatVisible.value
  }, 220)
}
function onDoubleClick() {
  if (clickTimer) { clearTimeout(clickTimer); clickTimer = null }
  playReaction(clawdDoubleJump, '哇！被发现了~')
}
function playReaction(src, text) {
  const my = ++token
  setAnim(src)
  say(text)
  schedule(() => { if (my === token) startIdle() }, 3200)
}

onMounted(() => {
  startIdle()
  scheduleWork()
  // 入场问候气泡
  say(PHRASES[Math.floor(Math.random() * PHRASES.length)])
})
onBeforeUnmount(() => {
  clearAllTimers()
})
</script>

<style scoped>
.clawd-pet-root {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 99999;
  pointer-events: none;
  user-select: none;
  -webkit-user-drag: none;
}
.clawd-pet-img {
  display: block;
  width: 160px;
  height: auto;
  pointer-events: auto;
  cursor: pointer;
  -webkit-user-drag: none;
  filter: drop-shadow(0 6px 12px rgba(0, 0, 0, 0.18));
}
.clawd-pet-bubble {
  position: absolute;
  left: 50%;
  bottom: calc(100% + 10px);
  transform: translateX(-50%);
  max-width: 220px;
  padding: 8px 12px;
  background: #fff;
  border: 1px solid #e6e6e6;
  border-radius: 10px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  font-size: 13px;
  line-height: 1.5;
  color: #333;
  text-align: center;
  white-space: nowrap;
  pointer-events: none;
}
.clawd-pet-bubble::after {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -6px;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: #fff;
  border-bottom: 0;
}
.clawd-pop-enter-active,
.clawd-pop-leave-active {
  transition: all 0.25s ease;
}
.clawd-pop-enter-from,
.clawd-pop-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(6px);
}
</style>
