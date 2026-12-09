import { apiDelete, apiGet, apiPost, apiRequest } from './base'
import { useUserStore } from '@/stores/user'

const queryUrl = (path, params = {}) => {
  const url = new URL(path, window.location.origin)
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === '') return
    if (Array.isArray(value)) value.forEach(item => url.searchParams.append(key, item))
    else url.searchParams.set(key, value)
  })
  return `${url.pathname}${url.search}`
}

export const zhiyinApi = {
  getDashboard: () => apiGet('/api/zhiyin/dashboard', {}, false),
  getPanoramaGraph: () => apiGet('/api/zhiyin/panorama-graph', {}, false),
  listPositions: params => apiGet(queryUrl('/api/zhiyin/positions', params), {}, false),
  listMatchingPositions: params => apiGet(queryUrl('/api/zhiyin/matching/positions', params), {}, false),
  getPosition: id => apiGet(`/api/zhiyin/positions/${encodeURIComponent(id)}`, {}, false),
  getPositionEvolution: id => apiGet(`/api/zhiyin/positions/${encodeURIComponent(id)}/evolution`, {}, false),
  getPositionDefinition: id => apiGet(`/api/zhiyin/positions/${encodeURIComponent(id)}/definition`, {}, false),
  getSkillEvolution: id => apiGet(`/api/zhiyin/positions/${encodeURIComponent(id)}/skills/evolution`, {}, false),
  listJobs: params => apiGet(queryUrl('/api/zhiyin/jobs', params), {}, false),
  listMatchingJobs: params => apiGet(queryUrl('/api/zhiyin/matching/jobs', params), {}, false),
  createMatches: data => apiPost('/api/zhiyin/matches', data),
  createPositionMatches: data => apiPost('/api/zhiyin/matches/position', data),
  getMatchDetail: id => apiGet(`/api/zhiyin/jobs/${encodeURIComponent(id)}/match-detail`, {}, false),
  getLearningRecommendations: params => apiGet(queryUrl('/api/zhiyin/learning/recommendations', params), {}, false),
  getLearningDirection: () => {
    const userStore = useUserStore()
    return apiGet('/api/zhiyin/learning/direction', {}, userStore.isLoggedIn)
  },
  generateLearningPath: data => apiPost('/api/zhiyin/learning/path', data),
  getLearningResource: id => apiGet(`/api/zhiyin/learning/resources/${encodeURIComponent(id)}`, {}, false),
  createAiInterviewReply: messages => apiPost('/api/chat/ai-interview', { messages }),
  listDataSource: (resource, params) => apiGet(queryUrl(`/api/zhiyin/data-sources/${resource}`, params), {}, false),
  getCollectionRecords: () => apiGet('/api/zhiyin/collection-records', {}, false),
  createDataSource: (resource, data) => apiPost(`/api/zhiyin/data-sources/${resource}`, data),
  updateDataSource: (resource, id, data) => apiRequest(`/api/zhiyin/data-sources/${resource}/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(data) }),
  deleteDataSource: (resource, id) => apiDelete(`/api/zhiyin/data-sources/${resource}/${encodeURIComponent(id)}`),
  createCollectionTask: data => apiPost('/api/zhiyin/collection-tasks', data),
  deleteCollectionSource: id => apiDelete(`/api/zhiyin/collection-sources/${encodeURIComponent(id)}`)
}
