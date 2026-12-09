import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useAgentStore } from './agent'
import { authApi } from '@/apis/auth_api'

// 业务视角角色：所有登录用户 / 未登录访客都可在 3 个业务角色之间切换
// 与 auth role（superadmin/admin/user/jobseeker/hr）解耦，作为"界面视角"使用
const VIEW_ROLE_STORAGE_KEY = 'user_view_role'
const VIEW_ROLE_OPTIONS = [
  { value: 'admin', label: '管理员' },
  { value: 'jobseeker', label: '求职者' },
  { value: 'hr', label: '企业 HR' }
]
const VIEW_ROLE_LABELS = Object.fromEntries(
  VIEW_ROLE_OPTIONS.map((opt) => [opt.value, opt.label])
)

function readStoredViewRole() {
  try {
    const v = localStorage.getItem(VIEW_ROLE_STORAGE_KEY)
    if (v && VIEW_ROLE_LABELS[v]) return v
  } catch (_) {
    /* ignore */
  }
  return 'admin'
}

function writeStoredViewRole(role) {
  try {
    localStorage.setItem(VIEW_ROLE_STORAGE_KEY, role)
  } catch (_) {
    /* ignore */
  }
}

function clearStoredViewRole() {
  try {
    localStorage.removeItem(VIEW_ROLE_STORAGE_KEY)
  } catch (_) {
    /* ignore */
  }
}

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(localStorage.getItem('user_token') || '')
  const userId = ref(null)
  const username = ref('')
  const uid = ref('')
  const phoneNumber = ref('')
  const avatar = ref('')
  const userRole = ref('')
  const departmentId = ref(null)
  const departmentName = ref('')

  // 业务视角角色：仅做前端视图角色判定，不影响后端鉴权
  // 已登录：用 userRole 派生（admin / jobseeker / hr 任一即透传，其它回退 admin）
  // 未登录：guestViewRole，localStorage 持久化
  const guestViewRole = ref(readStoredViewRole())

  // 计算属性
  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userRole.value === 'admin' || userRole.value === 'superadmin')
  const isSuperAdmin = computed(() => userRole.value === 'superadmin')

  // 业务视角角色：登录态用后端 userRole，未登录态用本地 guestViewRole
  const viewRole = computed(() => {
    if (isLoggedIn.value && (userRole.value === 'admin' || userRole.value === 'jobseeker' || userRole.value === 'hr')) {
      return userRole.value
    }
    return guestViewRole.value
  })

  const viewRoleLabel = computed(() => VIEW_ROLE_LABELS[viewRole.value] || '管理员')
  const roleOptions = VIEW_ROLE_OPTIONS

  // 动作
  async function login(credentials) {
    try {
      // 使用 application/x-www-form-urlencoded（OAuth2 标准）
      // 之前用 FormData 会让 fetch 自动带 multipart/*，后端 OAuth2PasswordRequestForm 解析不到字段
      const formBody = new URLSearchParams()
      formBody.append('username', credentials.loginId) // 使用 loginId 作为通用登录标识 (支持 uid 或 phone_number)
      formBody.append('password', credentials.password)
      // 门户入口角色（jobseeker / hr / admin），后端据此校验登录入口与账号角色是否匹配
      if (credentials.role) {
        formBody.append('role', credentials.role)
      }

      const response = await fetch('/api/auth/token', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: formBody
      })

      if (!response.ok) {
        const error = await response.json()

        // 如果是423锁定状态码，抛出包含状态码的错误
        if (response.status === 423) {
          const lockError = new Error(error.detail || '账户被锁定')
          lockError.status = 423
          lockError.headers = response.headers
          throw lockError
        }

        throw new Error(error.detail || '登录失败')
      }

      const data = await response.json()

      // 更新状态
      token.value = data.access_token
      userId.value = data.user_id
      username.value = data.username
      uid.value = data.uid
      phoneNumber.value = data.phone_number || ''
      avatar.value = data.avatar || ''
      userRole.value = data.role
      departmentId.value = data.department_id || null
      departmentName.value = data.department_name || ''

      // 只保存 token 到本地存储
      localStorage.setItem('user_token', data.access_token)

      return true
    } catch (error) {
      console.error('登录错误:', error)
      throw error
    }
  }

  function logout() {
    // 清除状态
    token.value = ''
    userId.value = null
    username.value = ''
    uid.value = ''
    phoneNumber.value = ''
    avatar.value = ''
    userRole.value = ''
    departmentId.value = null
    departmentName.value = ''

    // 清除 agentStore 状态，确保重新登录时能正确加载数据
    const agentStore = useAgentStore()
    agentStore.reset()

    // 清除 token 与 guest 视角角色
    localStorage.removeItem('user_token')
    clearStoredViewRole()
    guestViewRole.value = readStoredViewRole() || 'admin'
  }

  /**
   * 自服务切换业务视角角色
   * - 已登录：调后端 /me/role 持久化；超级管理员切换不落库，仅前端视图变更
   * - 未登录：仅写 localStorage（guestViewRole）
   * @param {'admin'|'jobseeker'|'hr'} targetRole
   * @returns {Promise<{role:string, view_role:string, persisted:boolean}>}
   */
  async function switchRole(targetRole) {
    if (!VIEW_ROLE_LABELS[targetRole]) {
      throw new Error(`目标角色 "${targetRole}" 不在白名单内`)
    }
    // 未登录：仅写本地
    if (!isLoggedIn.value) {
      guestViewRole.value = targetRole
      writeStoredViewRole(targetRole)
      return { role: targetRole, view_role: targetRole, persisted: false }
    }
    // 已登录：调后端
    const data = await authApi.switchMyRole(targetRole)
    // 后端返回的 role 是 DB 真实角色（superadmin 不变）；前端用 view_role 作为 UI 视角
    if (data.persisted) {
      userRole.value = data.role
    }
    // superadmin 切换：DB 不动，但用户在前端期望视图变更；
    // 这里通过 guestViewRole 临时覆盖（不写 localStorage，避免污染真实账号视角）
    if (!data.persisted) {
      guestViewRole.value = data.view_role
    }
    return data
  }

  async function initialize(admin) {
    try {
      const response = await fetch('/api/auth/initialize', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(admin)
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '初始化管理员失败')
      }

      const data = await response.json()

      // 更新状态
      token.value = data.access_token
      userId.value = data.user_id
      username.value = data.username
      uid.value = data.uid
      phoneNumber.value = data.phone_number || ''
      avatar.value = data.avatar || ''
      userRole.value = data.role
      departmentId.value = data.department_id || null
      departmentName.value = data.department_name || ''

      // 只保存 token 到本地存储
      localStorage.setItem('user_token', data.access_token)

      return true
    } catch (error) {
      console.error('初始化管理员错误:', error)
      throw error
    }
  }

  async function checkFirstRun() {
    try {
      const response = await fetch('/api/auth/check-first-run')
      const data = await response.json()
      return data.first_run
    } catch (error) {
      console.error('检查首次运行状态错误:', error)
      return false
    }
  }

  // 用于API请求的授权头
  function getAuthHeaders() {
    return {
      Authorization: `Bearer ${token.value}`
    }
  }

  // 用户管理功能
  async function getUsers({ pageSize = 100 } = {}) {
    try {
      const users = []
      let skip = 0

      while (true) {
        const params = new URLSearchParams({
          skip: String(skip),
          limit: String(pageSize)
        })
        const response = await fetch(`/api/auth/users?${params.toString()}`, {
          headers: {
            ...getAuthHeaders()
          }
        })

        if (!response.ok) {
          throw new Error('获取用户列表失败')
        }

        const batch = await response.json()
        users.push(...batch)

        if (batch.length < pageSize) {
          break
        }

        skip += pageSize
      }

      return users
    } catch (error) {
      console.error('获取用户列表错误:', error)
      throw error
    }
  }

  async function createUser(userData) {
    try {
      const response = await fetch('/api/auth/users', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify(userData)
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '创建用户失败')
      }

      return await response.json()
    } catch (error) {
      console.error('创建用户错误:', error)
      throw error
    }
  }

  // 公开注册（求职者 / 企业 HR）：创建账户，不自动登录，返回注册结果
  async function register(payload) {
    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '注册失败')
      }

      return await response.json()
    } catch (error) {
      console.error('注册错误:', error)
      throw error
    }
  }

  async function updateUser(userId, userData) {
    try {
      const response = await fetch(`/api/auth/users/${userId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify(userData)
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '更新用户失败')
      }

      return await response.json()
    } catch (error) {
      console.error('更新用户错误:', error)
      throw error
    }
  }

  async function deleteUser(userId) {
    try {
      const response = await fetch(`/api/auth/users/${userId}`, {
        method: 'DELETE',
        headers: {
          ...getAuthHeaders()
        }
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '删除用户失败')
      }

      return await response.json()
    } catch (error) {
      console.error('删除用户错误:', error)
      throw error
    }
  }

  // 验证用户名并生成uid
  async function validateUsernameAndGenerateUid(username) {
    try {
      const response = await fetch('/api/auth/validate-username', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({ username })
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '用户名验证失败')
      }

      return await response.json()
    } catch (error) {
      console.error('用户名验证错误:', error)
      throw error
    }
  }

  // 上传头像
  async function uploadAvatar(file) {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('/api/auth/upload-avatar', {
        method: 'POST',
        headers: {
          ...getAuthHeaders()
        },
        body: formData
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '头像上传失败')
      }

      const data = await response.json()

      // 更新本地头像状态
      avatar.value = data.avatar_url

      return data
    } catch (error) {
      console.error('头像上传错误:', error)
      throw error
    }
  }

  // 获取当前用户信息
  async function getCurrentUser() {
    try {
      const response = await fetch('/api/auth/me', {
        headers: {
          ...getAuthHeaders()
        }
      })

      if (!response.ok) {
        throw new Error('获取用户信息失败')
      }

      const userData = await response.json()

      // 更新本地状态
      userId.value = userData.id
      username.value = userData.username
      uid.value = userData.uid
      phoneNumber.value = userData.phone_number || ''
      avatar.value = userData.avatar || ''
      userRole.value = userData.role
      departmentId.value = userData.department_id || null
      departmentName.value = userData.department_name || ''

      // 已登录态以 server role 为准；清掉残留的 guest 视角（避免上一个未登录账号的视角残留）
      guestViewRole.value = readStoredViewRole() || 'admin'

      return userData
    } catch (error) {
      console.error('获取用户信息错误:', error)
      throw error
    }
  }

  // 更新个人资料
  async function updateProfile(profileData) {
    try {
      const response = await fetch('/api/auth/profile', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify(profileData)
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '更新个人资料失败')
      }

      const userData = await response.json()

      // 更新本地状态
      if (typeof userData.username === 'string') {
        username.value = userData.username
      }
      if (typeof userData.phone_number !== 'undefined') {
        phoneNumber.value = userData.phone_number || ''
      }

      return userData
    } catch (error) {
      console.error('更新个人资料错误:', error)
      throw error
    }
  }

  return {
    // 状态
    token,
    userId,
    username,
    uid,
    phoneNumber,
    avatar,
    userRole,
    departmentId,
    departmentName,
    guestViewRole,

    // 计算属性
    isLoggedIn,
    isAdmin,
    isSuperAdmin,
    viewRole,
    viewRoleLabel,
    roleOptions,

    // 方法
    login,
    logout,
    initialize,
    checkFirstRun,
    getAuthHeaders,
    getUsers,
    createUser,
    register,
    updateUser,
    deleteUser,
    validateUsernameAndGenerateUid,
    uploadAvatar,
    getCurrentUser,
    updateProfile,
    switchRole
  }
})

// 检查当前用户是否有管理员权限
export const checkAdminPermission = () => {
  const userStore = useUserStore()
  if (!userStore.isAdmin) {
    throw new Error('需要管理员权限')
  }
  return true
}

// 检查当前用户是否有超级管理员权限
export const checkSuperAdminPermission = () => {
  const userStore = useUserStore()
  return userStore.isSuperAdmin
}
