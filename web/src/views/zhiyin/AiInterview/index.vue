<script setup>
defineOptions({ name: 'AiInterviewView' })

import { computed, onBeforeUnmount, ref } from 'vue'
import { Mic, PhoneOff, Square, Video } from 'lucide-vue-next'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// 静态示例对话（仅用于右侧对话面板展示，不参与任何业务逻辑 / 接口）
const chatMessages = [
  { role: 'assistant', content: '你好，我是本次的 AI 面试官。下面我会围绕你的经历提问，请点击左侧「开始录音」后用语音作答，说完再次点击结束录音。' },
  { role: 'user', content: '好的，收到！' },
  { role: 'assistant', content: '那我们先开始吧：请做一个简短的自我介绍，谈谈你的技术背景和项目经验。' },
  { role: 'user', content: '我叫张明，有 5 年前端开发经验，熟悉 Vue3 和 TypeScript，主导过中台系统架构升级，最近在负责数据可视化平台。' },
  { role: 'assistant', content: '很扎实。我注意到你提到了架构升级，能具体讲讲你在项目里承担的角色，以及遇到的最大挑战吗？' },
  { role: 'user', content: '我负责技术选型和模块拆分。最大的挑战是兼容旧系统的数据流，我们采用了渐进式迁移方案，分三期灰度上线，最终平稳过渡。' },
  { role: 'assistant', content: '很有条理。最后聊聊你对 AI 技术的看法：AI 会如何影响前端工程师的日常工作方式？' }
]

const isConnected = ref(false)
const isConnecting = ref(false)
const isRecording = ref(false)
const connectionState = ref('等待连接数字人')
const requestError = ref('')
const remoteVideo = ref(null)

let socket = null
let peerConnection = null
let remoteStream = null
let microphoneStream = null
let audioContext = null
let audioProcessor = null
let silentGain = null

const recordingLabel = computed(() => (isRecording.value ? '结束录音' : '开始录音'))

const setError = message => {
  requestError.value = message
}

const websocketUrl = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/api/chat/ai-interview/realtime`
}

const sendRealtime = payload => {
  if (!socket || socket.readyState !== WebSocket.OPEN) throw new Error('实时面试尚未连接')
  socket.send(JSON.stringify(payload))
}

const cleanupRecording = async () => {
  if (audioProcessor) {
    audioProcessor.disconnect()
    audioProcessor.onaudioprocess = null
    audioProcessor = null
  }
  if (silentGain) {
    silentGain.disconnect()
    silentGain = null
  }
  if (microphoneStream) {
    microphoneStream.getTracks().forEach(track => track.stop())
    microphoneStream = null
  }
  if (audioContext) {
    await audioContext.close()
    audioContext = null
  }
  isRecording.value = false
}

const cleanupConnection = async () => {
  await cleanupRecording()
  if (peerConnection) {
    peerConnection.ontrack = null
    peerConnection.close()
    peerConnection = null
  }
  remoteStream = null
  if (remoteVideo.value) remoteVideo.value.srcObject = null
  isConnected.value = false
  isConnecting.value = false
}

const disconnectRealtime = async () => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ type: 'close' }))
    socket.close()
  }
  socket = null
  await cleanupConnection()
  connectionState.value = '等待连接数字人'
}

const handleRealtimeEvent = async event => {
  if (event.type === 'state') {
    if (event.value === 'authenticated') {
      connectionState.value = '正在建立数字人媒体连接...'
      const offer = await peerConnection.createOffer()
      await peerConnection.setLocalDescription(offer)
      sendRealtime({ type: 'offer', sdp: offer.sdp, sdp_type: offer.type })
    } else if (event.value === 'recording') {
      connectionState.value = '正在录音'
    } else if (event.value === 'idle') {
      connectionState.value = isConnected.value ? '数字人已连接' : connectionState.value
    }
    return
  }

  if (event.type === 'webrtc_answer') {
    await peerConnection.setRemoteDescription({ type: event.sdp_type, sdp: event.sdp })
    return
  }

  if (event.type === 'ready') {
    isConnected.value = true
    isConnecting.value = false
    connectionState.value = '数字人已连接'
    return
  }

  if (event.type === 'error') {
    isConnecting.value = false
    setError(event.message || '实时数字人服务暂时不可用')
  }
}

const connectRealtime = async () => {
  if (socket || isConnected.value || isConnecting.value) return
  if (!userStore.token) {
    setError('请先登录后再连接数字人面试。')
    return
  }

  requestError.value = ''
  isConnecting.value = true
  connectionState.value = '正在连接数字人...'
  peerConnection = new RTCPeerConnection()
  remoteStream = new MediaStream()
  peerConnection.addTransceiver('audio', { direction: 'recvonly' })
  peerConnection.addTransceiver('video', { direction: 'recvonly' })
  peerConnection.ontrack = async event => {
    event.streams[0].getTracks().forEach(track => {
      if (!remoteStream.getTracks().some(existing => existing.id === track.id)) remoteStream.addTrack(track)
    })
    remoteVideo.value.srcObject = remoteStream
    try {
      await remoteVideo.value.play()
    } catch {
      setError('浏览器阻止了数字人媒体自动播放，请再次点击连接。')
    }
  }
  peerConnection.onconnectionstatechange = () => {
    if (peerConnection?.connectionState === 'failed' || peerConnection?.connectionState === 'disconnected') {
      isConnected.value = false
      connectionState.value = '数字人媒体连接已断开'
    }
  }

  socket = new WebSocket(websocketUrl())
  socket.onopen = () => socket.send(JSON.stringify({ type: 'auth', token: userStore.token }))
  socket.onmessage = async message => {
    try {
      await handleRealtimeEvent(JSON.parse(message.data))
    } catch (error) {
      setError(error.message || '处理数字人服务消息失败')
    }
  }
  socket.onerror = () => setError('无法连接实时数字人服务，请检查网络和服务状态。')
  socket.onclose = async event => {
    socket = null
    await cleanupConnection()
    if (event.code === 4401) setError('登录凭证无效或已过期，请重新登录。')
    if (connectionState.value !== '等待连接数字人') connectionState.value = '数字人连接已断开'
  }
}

const downsampleTo16k = (input, sourceRate) => {
  if (sourceRate === 16000) return input
  const ratio = sourceRate / 16000
  const length = Math.round(input.length / ratio)
  const output = new Float32Array(length)
  for (let index = 0; index < length; index += 1) {
    const start = Math.floor(index * ratio)
    const end = Math.min(Math.floor((index + 1) * ratio), input.length)
    let sum = 0
    for (let sample = start; sample < end; sample += 1) sum += input[sample]
    output[index] = sum / Math.max(end - start, 1)
  }
  return output
}

const pcm16 = samples => {
  const output = new Int16Array(samples.length)
  for (let index = 0; index < samples.length; index += 1) {
    const sample = Math.max(-1, Math.min(1, samples[index]))
    output[index] = sample < 0 ? sample * 0x8000 : sample * 0x7fff
  }
  return output.buffer
}

const toggleRecording = async () => {
  if (!isConnected.value) return
  requestError.value = ''

  if (isRecording.value) {
    await cleanupRecording()
    sendRealtime({ type: 'audio_end' })
    connectionState.value = '正在识别回答...'
    return
  }

  try {
    microphoneStream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      video: false
    })
    audioContext = new AudioContext()
    const source = audioContext.createMediaStreamSource(microphoneStream)
    audioProcessor = audioContext.createScriptProcessor(4096, 1, 1)
    silentGain = audioContext.createGain()
    silentGain.gain.value = 0
    audioProcessor.onaudioprocess = event => {
      if (!isRecording.value || !socket || socket.readyState !== WebSocket.OPEN) return
      const samples = downsampleTo16k(event.inputBuffer.getChannelData(0), audioContext.sampleRate)
      socket.send(pcm16(samples))
    }
    source.connect(audioProcessor)
    audioProcessor.connect(silentGain)
    silentGain.connect(audioContext.destination)
    sendRealtime({ type: 'interrupt' })
    sendRealtime({ type: 'audio_start' })
    isRecording.value = true
  } catch (error) {
    await cleanupRecording()
    setError(error.name === 'NotAllowedError' ? '麦克风权限被拒绝，无法进行语音面试。' : '无法启动麦克风录音。')
  }
}

onBeforeUnmount(() => {
  disconnectRealtime()
})
</script>

<template>
  <main class="ai-interview-page">
    <!-- 左侧：数字人面试官（不再全屏占满） -->
    <section class="digital-human-stage" aria-label="LiveTalking 数字人面试">
      <video ref="remoteVideo" autoplay playsinline></video>

      <div class="stage-header">
        <div>
          <strong>AI面试官</strong>
          <span>{{ connectionState }}</span>
        </div>
        <span class="live-badge" :class="{ offline: !isConnected }"><i></i>{{ isConnected ? 'LIVE' : 'OFFLINE' }}</span>
      </div>

      <p v-if="requestError" class="request-error">{{ requestError }}</p>

      <div class="control-dock">
        <button
          v-if="!socket"
          type="button"
          :disabled="isConnecting"
          title="连接数字人"
          @click="connectRealtime"
        >
          <Video :size="18" />
          <span>{{ isConnecting ? '连接中' : '连接数字人' }}</span>
        </button>
        <button
          v-if="socket"
          type="button"
          :disabled="!isConnected"
          class="record-button"
          :class="{ recording: isRecording }"
          :title="recordingLabel"
          @click="toggleRecording"
        >
          <Square v-if="isRecording" :size="16" />
          <Mic v-else :size="18" />
          <span>{{ recordingLabel }}</span>
        </button>
        <button v-if="socket" type="button" class="disconnect-button" title="断开数字人" @click="disconnectRealtime">
          <PhoneOff :size="18" />
          <span>断开</span>
        </button>
      </div>
    </section>

    <!-- 右侧：对话面板（纯白，豆包对话风格，静态示例数据） -->
    <section class="chat-panel" aria-label="面试对话面板">
      <header class="chat-header">
        <div class="chat-header-text">
          <h2>面试对话</h2>
          <p>AI 面试官 · 实时语音问答</p>
        </div>
        <span class="chat-status" :class="{ online: isConnected }">
          <i></i>{{ isConnected ? '面试进行中' : '待连接' }}
        </span>
      </header>

      <div class="chat-list">
        <div class="chat-divider"><span>今天</span></div>
        <div v-for="(message, index) in chatMessages" :key="index" class="chat-item" :class="message.role">
          <div class="chat-avatar">{{ message.role === 'assistant' ? 'AI' : '我' }}</div>
          <div class="chat-bubble">{{ message.content }}</div>
        </div>
      </div>

      <footer class="chat-footer">
        <div class="chat-footer-input">
          <span class="chat-footer-placeholder">语音作答：请点击左侧「开始录音」</span>
          <Mic :size="16" class="chat-footer-mic" />
        </div>
      </footer>
    </section>
  </main>
</template>

<style scoped lang="less">
/* 整体页面：白-橙商务风格，左右分栏布局 */
.ai-interview-page {
  display: flex;
  align-items: stretch;
  gap: 16px;
  padding: 20px;
  height: calc(100vh - 72px);
  box-sizing: border-box;
  overflow: hidden;
  background: var(--bg-page);
}

/* ===== 左侧：数字人面试官 ===== */
.digital-human-stage {
  position: relative;
  flex: 1 1 56%;
  min-width: 0;
  overflow: hidden;
  border-radius: 12px;
  background: var(--dark-70);
  box-shadow: var(--shadow-card);
}

.digital-human-stage video {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: var(--dark-70);
}

.stage-header {
  position: absolute;
  top: 24px;
  right: 26px;
  left: 26px;
  display: flex;
  align-items: start;
  justify-content: space-between;
  gap: 16px;
  color: var(--main-0);
  pointer-events: none;
}

.stage-header strong,
.stage-header span {
  display: block;
}

.stage-header strong {
  margin-bottom: 6px;
  font-size: 18px;
}

.stage-header > div > span {
  color: var(--light-80);
  font-size: 13px;
}

.live-badge {
  display: inline-flex !important;
  align-items: center;
  gap: 7px;
  padding: 6px 10px;
  border-radius: 5px;
  background: var(--dark-70);
  font-size: 12px;
}

.live-badge i {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #42c97a;
}

.live-badge.offline i {
  background: var(--color-error-500);
}

.control-dock {
  position: absolute;
  right: 50%;
  bottom: 28px;
  display: flex;
  gap: 10px;
  transform: translateX(50%);
}

.control-dock button {
  display: inline-flex;
  height: 42px;
  align-items: center;
  justify-content: center;
  gap: 7px;
  padding: 0 14px;
  border: 0;
  border-radius: 6px;
  color: var(--main-0);
  background: var(--main-600);
  cursor: pointer;
  font: inherit;
}

.control-dock button:hover:not(:disabled) {
  background: var(--main-700);
}

.control-dock button:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.control-dock .record-button {
  background: var(--gray-600);
}

.control-dock .record-button.recording {
  background: var(--color-error-500);
}

.control-dock .disconnect-button {
  background: var(--dark-70);
}

.request-error {
  position: absolute;
  right: 50%;
  bottom: 84px;
  max-width: min(560px, calc(100% - 36px));
  margin: 0;
  transform: translateX(50%);
  color: var(--color-error-500);
  font-size: 14px;
  text-align: center;
}

/* ===== 右侧：对话面板（纯白背景，豆包对话风格） ===== */
.chat-panel {
  flex: 1 1 44%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: #fff;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  box-shadow: var(--shadow-card);
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--border-color);
  background: #fff;
}

.chat-header h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.chat-header p {
  margin: 3px 0 0;
  font-size: 12px;
  color: var(--text-secondary);
}

.chat-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--bg-page);
  font-size: 12px;
  color: var(--text-secondary);
  white-space: nowrap;
}

.chat-status i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--text-placeholder);
}

.chat-status.online {
  color: var(--success-green);
  background: #f0f9eb;
}

.chat-status.online i {
  background: var(--success-green);
}

.chat-list {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  padding: 14px 16px;
  background: #fff;
}

.chat-divider {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}

.chat-divider::before,
.chat-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--border-color);
}

.chat-divider span {
  font-size: 12px;
  color: var(--text-placeholder);
}

.chat-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 16px;
}

.chat-item.user {
  flex-direction: row-reverse;
}

.chat-avatar {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, var(--primary-orange), var(--primary-orange-dark));
}

.chat-item.user .chat-avatar {
  color: var(--text-primary);
  background: var(--gray-150);
}

.chat-bubble {
  max-width: 76%;
  padding: 10px 14px;
  border-radius: 4px 14px 14px 14px;
  border: 1px solid var(--border-color);
  background: var(--gray-50);
  color: var(--text-primary);
  font-size: 14px;
  line-height: 1.65;
  word-break: break-word;
}

.chat-item.user .chat-bubble {
  border: 0;
  border-radius: 14px 4px 14px 14px;
  background: linear-gradient(135deg, var(--primary-orange), var(--primary-orange-dark));
  color: #fff;
}

.chat-footer {
  padding: 12px 16px 14px;
  border-top: 1px solid var(--border-color);
  background: #fff;
}

.chat-footer-input {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border: 1px solid transparent;
  border-radius: 20px;
  background: var(--gray-50);
  transition: border-color 0.2s ease;
}

.chat-footer-input:hover {
  border-color: var(--border-color);
}

.chat-footer-placeholder {
  flex: 1;
  min-width: 0;
  font-size: 13px;
  color: var(--text-placeholder);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.chat-footer-mic {
  flex: 0 0 auto;
  color: var(--primary-orange);
}

/* ===== 响应式：窄屏上下堆叠 ===== */
@media (max-width: 960px) {
  .ai-interview-page {
    flex-direction: column;
    height: auto;
    min-height: calc(100vh - 72px);
    overflow: visible;
  }

  .digital-human-stage {
    flex: none;
    height: 42vh;
    min-height: 300px;
  }

  .chat-panel {
    flex: none;
    height: 58vh;
    min-height: 340px;
  }
}

@media (max-width: 600px) {
  .ai-interview-page {
    gap: 12px;
    padding: 12px;
  }

  .stage-header {
    top: 16px;
    right: 16px;
    left: 16px;
  }

  .control-dock {
    bottom: 16px;
    max-width: calc(100% - 24px);
    flex-wrap: wrap;
    justify-content: center;
  }

  .control-dock button {
    min-width: 104px;
  }

  .request-error {
    bottom: 76px;
  }

  .chat-bubble {
    max-width: 84%;
  }
}
</style>
