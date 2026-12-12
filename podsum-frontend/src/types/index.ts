export type ChapterMethod = 'semantic' | 'llm' | 'both'
export type JobStatus = 'queued' | 'processing' | 'completed' | 'failed'
export type ProcessingStage =
  | 'queued' | 'audio_extraction' | 'transcription'
  | 'chapter_generation' | 'summarization' | 'completed'

export interface CreateJobResponse { job_id: string }

export interface JobStatusResponse {
  job_id: string
  status: JobStatus
  current_stage?: ProcessingStage
  progress?: number
  message?: string
  error?: string | null
}

export interface TranscriptSegment {
  start: number
  end: number
  text: string
}

export interface Chapter {
  start: number
  end: number
  title: string
  summary: string
}

export interface JobResult {
  job_id: string
  title: string
  source?: 'youtube' | 'upload' | string
  duration?: number
  created_at?: string
  method?: ChapterMethod
  tldr?: string
  overview?: string
  transcript?: TranscriptSegment[]
  chapters?: Chapter[]
}
