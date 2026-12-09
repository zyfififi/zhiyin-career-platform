<template>
  <header class="zhiyin-topbar">
    <!-- 主体：大标题 + 右侧控件 -->
    <div class="ztb-row ztb-row-main">
      <div class="ztb-main-left">
        <h1 class="ztb-title">{{ currentTitle }}</h1>
        <p v-if="subtitle" class="ztb-subtitle">{{ subtitle }}</p>
      </div>

      <div class="ztb-right">
        <!-- 服务状态 -->
        <div class="ztb-status" :class="{ 'is-error': statusError }">
          <span class="ztb-status-dot" />
          <span class="ztb-status-text">{{ statusText }}</span>
        </div>

        <!-- 消息铃铛（视觉装饰） -->
        <el-tooltip content="暂无未读消息" placement="bottom">
          <button
            type="button"
            class="ztb-bell"
            aria-label="消息通知"
          >
            <el-icon :size="20"><Bell /></el-icon>
            <span v-if="bellBadge > 0" class="ztb-bell-badge">{{ bellBadge }}</span>
          </button>
        </el-tooltip>

        <!-- 退出登录：跳转到登录页 -->
        <button
          v-if="userStore.isLoggedIn"
          type="button"
          class="ztb-logout"
          aria-label="退出登录"
          @click="handleLogout"
        >
          <el-icon :size="16"><SwitchButton /></el-icon>
          <span>退出登录</span>
        </button>

      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Bell, SwitchButton } from '@element-plus/icons-vue'
import { message } from 'ant-design-vue'
import { useUserStore } from '@/stores/user'
import { resolveZhiyinBreadcrumb, resolveZhiyinSubtitle } from '@/config/zhiyinBreadcrumb'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 退出登录：清除登录态并跳转到登录页
const handleLogout = () => {
  userStore.logout()
  message.success('已退出登录')
  router.push('/login')
}

const subtitle = computed(() => resolveZhiyinSubtitle(route))

// 当前页大标题 = 面包屑末级（仍是单一真实源）；fallback 到 route.meta.title
const currentTitle = computed(() => {
  const list = resolveZhiyinBreadcrumb(route)
  if (list.length > 0) return list[list.length - 1].label
  return route.meta?.title || ''
})

const statusError = ref(false)
const statusText = computed(() => (statusError.value ? '服务异常' : '服务正常'))
const bellBadge = ref(0)
</script>

<style scoped>
.zhiyin-topbar {
  position: sticky;
  top: 0;
  z-index: 900;
  flex: 0 0 auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 28px 18px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid #ebeef5;
  box-sizing: border-box;
}

/* 主体行 */
.ztb-row-main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  min-height: 44px;
}

.ztb-main-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
  flex: 1 1 auto;
}

.ztb-title {
  margin: 0;
  font-size: 22px;
  font-weight: 600;
  color: #1f2329;
  line-height: 1.2;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
}

.ztb-subtitle {
  margin: 0;
  font-size: 13px;
  color: #909399;
  line-height: 1.4;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
}

/* 右侧 */
.ztb-right {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-shrink: 0;
}

.ztb-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  background: #f0f9eb;
  font-size: 14px;
  color: #67c23a;
  line-height: 1;
}
.ztb-status.is-error {
  background: #fef0f0;
  color: #f56c6c;
}
.ztb-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #67c23a;
  box-shadow: 0 0 0 3px rgba(103, 194, 58, 0.18);
}
.ztb-status.is-error .ztb-status-dot {
  background: #f56c6c;
  box-shadow: 0 0 0 3px rgba(245, 108, 108, 0.18);
}

.ztb-bell {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  border: none;
  background: transparent;
  border-radius: 8px;
  color: #606266;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.ztb-bell:hover {
  background: #f5f7fa;
  color: #f56c2d;
}
.ztb-bell-badge {
  position: absolute;
  top: 2px;
  right: 2px;
  min-width: 16px;
  height: 16px;
  padding: 0 4px;
  border-radius: 8px;
  background: #f56c6c;
  color: #fff;
  font-size: 11px;
  line-height: 16px;
  text-align: center;
}

.ztb-logout {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background: #fff;
  color: #606266;
  font-size: 14px;
  line-height: 1;
  cursor: pointer;
  transition:
    color 0.15s,
    border-color 0.15s,
    background 0.15s;
}
.ztb-logout:hover {
  color: #f56c6c;
  border-color: #f56c6c;
  background: #fef0f0;
}

</style>