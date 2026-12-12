import axios from 'axios'
import type { ChapterMethod, CreateJobResponse, JobResult, JobStatusResponse } from '../types'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000,
})

export async function checkHealth() {
  const { data } = await api.get('/api/health')
  return data
}

export async function createUploadJob(file: File, method: ChapterMethod) {
  const body = new FormData()
  body.append('file', file)
  body.append('chapter_method', method)
  const { data } = await api.post<CreateJobResponse>('/api/jobs', body)
  return data
}

export async function createYoutubeJob(url: string, method: ChapterMethod) {
  const { data } = await api.post<CreateJobResponse>('/api/jobs', {
    youtube_url: url,
    chapter_method: method,
  })
  return data
}

export async function getJobStatus(jobId: string) {
  const { data } = await api.get<JobStatusResponse>(`/api/jobs/${jobId}`)
  return data
}

export async function getJobResult(jobId: string) {
  const { data } = await api.get<JobResult>(`/api/jobs/${jobId}/result`)
  return data
}

export async function downloadJobResult(jobId: string) {
  const response = await api.get(`/api/jobs/${jobId}/download`, { responseType: 'blob' })
  const blobUrl = URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = blobUrl
  link.download = `podsum-${jobId}.zip`
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(blobUrl)
}
