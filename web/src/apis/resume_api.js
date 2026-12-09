/**
 * 简历解析 API
 */

import { apiGet, apiPost } from './base'

/**
 * 上传并解析简历（异步任务）
 * @param {FormData} formData - 包含 file 字段
 * @param {string} [modelSpec] - 模型 spec
 * @param {string[]} [extractTypes] - 提取类型
 * @returns {Promise<{message: string, status: string, task_id: string}>}
 */
async function analyzeResume(formData, modelSpec, extractTypes) {
  const url = new URL('/api/resume/analyze', window.location.origin)
  if (modelSpec) url.searchParams.set('model_spec', modelSpec)
  if (extractTypes && extractTypes.length > 0) url.searchParams.set('extract_types', extractTypes.join(','))

  // apiPost 已经返回解析后的 JSON 对象，不是 Response
  const data = await apiPost(url.toString(), formData)

  return data
}

/**
 * 批量上传并解析简历（仅企业 HR）。
 * @param {FormData} formData - 包含多个 files 字段
 * @param {string} [modelSpec]
 * @param {string[]} [extractTypes]
 */
async function analyzeResumeBatch(formData, modelSpec, extractTypes) {
  const url = new URL('/api/resume/analyze/batch', window.location.origin)
  if (modelSpec) url.searchParams.set('model_spec', modelSpec)
  if (extractTypes && extractTypes.length > 0) url.searchParams.set('extract_types', extractTypes.join(','))
  return apiPost(url.toString(), formData)
}

/**
 * 查询当前用户可见的简历解析任务。
 * @param {{status?: string, limit?: number, batchId?: string}} [params]
 */
async function listResumeTasks(params = {}) {
  const url = new URL('/api/resume/tasks', window.location.origin)
  if (params.status) url.searchParams.set('status', params.status)
  if (params.limit) url.searchParams.set('limit', String(params.limit))
  if (params.batchId) url.searchParams.set('batch_id', params.batchId)
  return apiGet(url.pathname + url.search)
}
/**
 * 查询任务状态
 * @param {string} taskId
 * @returns {Promise<{task: {...}}>}
 */
async function getResumeTask(taskId) {
  return apiGet(`/api/resume/tasks/${encodeURIComponent(taskId)}`)
}

/**
 * 获取支持的文件类型
 * @returns {Promise<{file_types: string[]}>}
 */
async function getResumeSupportedTypes() {
  return apiGet('/api/resume/supported-types')
}

/**
 * 保存编辑后的简历到数据库（按 user+task upsert）
 * @param {{taskId?: string, basicInfo: object, fullData: object}} data
 * @returns {Promise<{record: {resumeId: string, ...}}>}
 */
async function saveResumeRecord(data) {
  return apiPost('/api/resume/records', data)
}

/**
 * 获取当前用户最新保存的简历记录
 * @returns {Promise<{record: object}>}
 */
async function listResumeRecords(params = {}) {
  const url = new URL('/api/resume/records', window.location.origin)
  Object.entries(params).forEach(([key, value]) => url.searchParams.set(key, value))
  return apiGet(`${url.pathname}${url.search}`)
}
async function getLatestResumeRecord() {
  return apiGet('/api/resume/records/latest')
}

/**
 * 按 resume_id 获取简历记录
 * @param {string} resumeId
 * @returns {Promise<{record: object}>}
 */
async function getResumeRecord(resumeId) {
  return apiGet(`/api/resume/records/${encodeURIComponent(resumeId)}`)
}

/**
 * 轮询任务状态直到完成
 * @param {string} taskId
 * @param {function} onProgress - 进度回调 (progress, message, status) => void
 * @param {number} interval - 轮询间隔 ms
 * @param {number} timeout - 超时 ms
 * @returns {Promise<object>} 任务结果
 */
async function pollResumeTask(taskId, onProgress, interval = 2000, timeout = 300000) {
  const startTime = Date.now()

  while (Date.now() - startTime < timeout) {
    const data = await getResumeTask(taskId)
    const task = data.task || data
    const status = task.status
    const progress = task.progress || 0
    const message = task.message || ''

    if (onProgress) {
      onProgress(progress, message, status)
    }

    if (status === 'success' || status === 'completed') {
      return task.result || {}
    }
    if (status === 'failed' || status === 'cancelled') {
      throw new Error(task.error || '简历解析失败')
    }

    await new Promise(resolve => setTimeout(resolve, interval))
  }

  throw new Error('简历解析超时，请稍后查看任务列表')
}

export const resumeApi = {
  analyzeResume,
  analyzeResumeBatch,
  listResumeTasks,
  getResumeTask,
  getResumeSupportedTypes,
  pollResumeTask,
  saveResumeRecord,
  listResumeRecords,
  getLatestResumeRecord,
  getResumeRecord
}
