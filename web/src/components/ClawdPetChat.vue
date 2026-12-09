<template>
  <div v-if="visible" class="clawd-chat">
    <!-- 头部 -->
    <div class="clawd-chat-head">
      <img class="clawd-chat-avatar" :src="avatar" alt="Clawd" />
      <div class="clawd-chat-head-info">
        <div class="clawd-chat-name">Clawd 答疑助手</div>
        <div class="clawd-chat-status"><span class="clawd-chat-dot"></span>在线 · 随时提问</div>
      </div>
      <button class="clawd-chat-close" title="关闭" @click="$emit('close')">✕</button>
    </div>

    <!-- 消息区 -->
    <div ref="bodyRef" class="clawd-chat-body">
      <div
        v-for="(m, i) in messages"
        :key="i"
        class="clawd-chat-msg"
        :class="m.role === 'user' ? 'is-user' : 'is-bot'"
      >
        <div class="clawd-chat-bubble">{{ m.text }}</div>
      </div>
      <div v-if="typing" class="clawd-chat-msg is-bot">
        <div class="clawd-chat-bubble clawd-chat-typing">
          <span></span><span></span><span></span>
        </div>
      </div>
    </div>

    <!-- 快捷问题 -->
    <div class="clawd-chat-quick">
      <button v-for="q in quick" :key="q" @click="send(q)">{{ q }}</button>
    </div>

    <!-- 输入区 -->
    <div class="clawd-chat-input">
      <input
        v-model="input"
        placeholder="输入你的问题…"
        maxlength="200"
        @keyup.enter="send()"
      />
      <button class="clawd-chat-send" :disabled="sending" @click="send()">发送</button>
    </div>
  </div>
</template>

<script setup>
import { nextTick, ref, watch } from 'vue'
import { askAssistant, QUICK_QUESTIONS } from '@/utils/chatAssistant'
import avatar from '@/assets/pet/clawd/clawd-idle.gif'

defineOptions({ name: 'ClawdPetChat' })
defineProps({
  visible: { type: Boolean, default: false },
})
const emit = defineEmits(['close'])

const bodyRef = ref(null)
const input = ref('')
const typing = ref(false)
const sending = ref(false)
const quick = QUICK_QUESTIONS
const messages = ref([
  {
    role: 'bot',
    text: '你好呀！我是 Clawd 答疑助手 🦀\n点击下方快捷问题，或直接输入你的问题～',
  },
])

function scrollToBottom() {
  nextTick(() => {
    if (bodyRef.value) bodyRef.value.scrollTop = bodyRef.value.scrollHeight
  })
}
watch(() => messages.value.length, scrollToBottom)
watch(() => typing.value, scrollToBottom)

async function send(text) {
  const q = (text != null ? text : input.value).trim()
  if (!q || sending.value) return
  messages.value.push({ role: 'user', text: q })
  input.value = ''
  sending.value = true
  typing.value = true
  scrollToBottom()

  // 模拟思考延迟，随后给出答案
  await new Promise((resolve) => setTimeout(resolve, 500 + Math.random() * 600))
  typing.value = false
  messages.value.push({ role: 'bot', text: askAssistant(q) })
  sending.value = false
}
</script>

<style scoped>
/* 白橙商务风格：白底卡片 + 橙色主色调，与职引页面风格一致 */
.clawd-chat {
  position: fixed;
  right: 20px;
  bottom: 250px;
  z-index: 99999;
  width: 360px;
  height: min(480px, calc(100vh - 290px));
  display: flex;
  flex-direction: column;
  background: #fff;
  border: 1px solid #f0f0f2;
  border-radius: 14px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.14);
  overflow: hidden;
  pointer-events: auto;
  user-select: text;
  font-size: 13px;
  color: #333;
}

/* 头部 */
.clawd-chat-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  background: linear-gradient(90deg, #fff, #fff7ec);
  border-bottom: 1px solid #f5e6cc;
}
.clawd-chat-avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: #fffaF0;
  object-fit: cover;
}
.clawd-chat-head-info {
  flex: 1;
  min-width: 0;
}
.clawd-chat-name {
  font-size: 14px;
  font-weight: 600;
  color: #1d1d1f;
}
.clawd-chat-status {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: #8e8e93;
  margin-top: 1px;
}
.clawd-chat-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #67c23a;
}
.clawd-chat-close {
  width: 24px;
  height: 24px;
  border: none;
  background: transparent;
  color: #8e8e93;
  font-size: 13px;
  cursor: pointer;
  border-radius: 6px;
  line-height: 1;
}
.clawd-chat-close:hover {
  background: #fff0e0;
  color: #f2a23c;
}

/* 消息区 */
.clawd-chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 14px 14px 6px;
  background: #fafafc;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.clawd-chat-msg {
  display: flex;
}
.clawd-chat-msg.is-user {
  justify-content: flex-end;
}
.clawd-chat-bubble {
  max-width: 82%;
  padding: 8px 12px;
  border-radius: 10px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
.clawd-chat-msg.is-bot .clawd-chat-bubble {
  background: #fff;
  border: 1px solid #f0f0f2;
  border-top-left-radius: 2px;
  color: #333;
}
.clawd-chat-msg.is-user .clawd-chat-bubble {
  background: #f2a23c;
  color: #fff;
  border-top-right-radius: 2px;
}

/* 打字指示 */
.clawd-chat-typing {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 12px 14px;
}
.clawd-chat-typing span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #f2a23c;
  opacity: 0.4;
  animation: clawd-blink 1.2s infinite;
}
.clawd-chat-typing span:nth-child(2) { animation-delay: 0.2s; }
.clawd-chat-typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes clawd-blink {
  0%, 80%, 100% { opacity: 0.3; }
  40% { opacity: 1; }
}

/* 快捷问题 */
.clawd-chat-quick {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 10px 14px 0;
}
.clawd-chat-quick button {
  padding: 5px 10px;
  border: 1px solid #ffe3c2;
  background: #fffaf0;
  color: #f2a23c;
  border-radius: 999px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.15s;
}
.clawd-chat-quick button:hover {
  background: #fff0e0;
}

/* 输入区 */
.clawd-chat-input {
  display: flex;
  gap: 8px;
  padding: 10px 14px 12px;
}
.clawd-chat-input input {
  flex: 1;
  height: 34px;
  padding: 0 12px;
  border: 1px solid #f0f0f2;
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  transition: border-color 0.15s;
}
.clawd-chat-input input:focus {
  border-color: #f2a23c;
}
.clawd-chat-send {
  height: 34px;
  padding: 0 18px;
  border: none;
  border-radius: 8px;
  background: #f2a23c;
  color: #fff;
  font-size: 13px;
  cursor: pointer;
  transition: background 0.15s;
}
.clawd-chat-send:hover {
  background: #e08e1f;
}
.clawd-chat-send:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
