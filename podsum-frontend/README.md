# Podsum Frontend

React + TypeScript + Vite + Tailwind CSS frontend for the Podcast and Video Summarizer.

## Run locally

```bash
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173.

## Backend connection

Set `VITE_API_BASE_URL` in `.env` to your FastAPI server, for example:

```env
VITE_API_BASE_URL=http://localhost:8000
```

The frontend expects these routes:

- `GET /api/health`
- `POST /api/jobs`
- `GET /api/jobs/{job_id}`
- `GET /api/jobs/{job_id}/result`
- `GET /api/jobs/{job_id}/download`

### Request contract used by this frontend

**File upload:** `multipart/form-data` with `file` and `chapter_method` fields.

**YouTube URL:** JSON body:

```json
{
  "youtube_url": "https://www.youtube.com/watch?v=...",
  "chapter_method": "both"
}
```

Both create-job requests should return:

```json
{ "job_id": "unique-job-id" }
```

### Status response expected

```json
{
  "job_id": "unique-job-id",
  "status": "processing",
  "current_stage": "transcription",
  "progress": 42,
  "message": "Transcribing audio",
  "error": null
}
```

`status` should be `queued`, `processing`, `completed`, or `failed`.
`current_stage` may be `audio_extraction`, `transcription`, `chapter_generation`,
`summarization`, or `completed`.

### Result response expected

```json
{
  "job_id": "unique-job-id",
  "title": "Episode title",
  "source": "youtube",
  "duration": 1840,
  "created_at": "2026-12-13T12:00:00Z",
  "method": "both",
  "tldr": "A short overall summary...",
  "overview": "A longer overview...",
  "transcript": [
    { "start": 0, "end": 8.2, "text": "Welcome to the episode..." }
  ],
  "chapters": [
    {
      "start": 0,
      "end": 240,
      "title": "Introduction",
      "summary": "The hosts introduce the topic..."
    }
  ]
}
```

These are the frontend's proposed normalized response structures because the supplied API contract specifies endpoints but not response schemas. Coordinate field names with the backend team and update `src/types/index.ts` / `src/services/api.ts` if needed.

## Notes

- The frontend does not run transcription, embeddings, chapter detection, or LLM summarization.
- Job polling runs every 2.5 seconds while processing and stops on completion or failure.
- Download is handled as a binary response from the download endpoint.
- CORS must allow the frontend origin in FastAPI during local development.
