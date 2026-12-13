# Podcast and Video Summarizer — Backend

A FastAPI-based backend for the Podcast and Video Summarizer with Auto-Chaptering project. It connects the frontend to the existing `podsum` processing pipeline and provides APIs for media uploads, YouTube video processing, transcription, chapter generation, summarization, and result downloads.

## 1. Tech Stack

- **Python 3.12**
- **FastAPI** — REST API framework
- **Uvicorn** — ASGI server
- **Pydantic** — Request validation
- **Faster-Whisper** — Speech-to-text transcription
- **Sentence Transformers** — Semantic chapter segmentation
- **LLM API** — AI-powered chapter generation and summarization
- **ThreadPoolExecutor** — Background job processing

## 2. Project Structure

```text
backend/
├── __init__.py
└── app/
    ├── __init__.py
    ├── main.py
    │
    ├── routes/
    │   ├── __init__.py
    │   ├── health.py
    │   ├── jobs.py
    │   ├── results.py
    │   └── downloads.py
    │
    ├── services/
    │   ├── __init__.py
    │   ├── job_service.py
    │   └── pipeline_service.py
    │
    ├── schemas/
    │   └── job.py
    │
    ├── models/
    │   └── __init__.py
    │
    └── core/
        └── __init__.py
```

The backend uses the existing `podsum/` package for the actual media processing and AI pipeline. It does not duplicate transcription, chapter segmentation, or summarization logic.

## 3. Installation and Setup

### Prerequisites

- Python 3.12 or later
- Node.js and npm (for running the frontend)
- A valid LLM API key
- FFmpeg or the media-processing dependencies required by the existing pipeline

### Step 1: Clone the repository

```bash
git clone https://github.com/Kumari040/Podcast-and-Video-Summarizer.git
cd Podcast-and-Video-Summarizer
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure environment variables

The backend uses environment variables to configure the existing `podsum` pipeline.

Example PowerShell configuration:

```powershell
$env:PODSUM_LLM_PROVIDER = "openai"
$env:PODSUM_LLM_MODEL = "gemini-3.5-flash-lite"
$env:PODSUM_LLM_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
$env:PODSUM_LLM_WORKERS = "1"
$env:PODSUM_LLM_MIN_INTERVAL_S = "7.0"

$env:PODSUM_WHISPER_MODEL = "small"
```

Set your API key securely:

```powershell
$secureKey = Read-Host "Enter your Gemini API key" -AsSecureString

$env:PODSUM_LLM_API_KEY = [System.Net.NetworkCredential]::new("", $secureKey).Password
```

**Important:** Never commit API keys or other secrets to GitHub.

### Step 5: Start the backend

Run from the repository root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 4. API Endpoints

Base URL: `http://localhost:8000`

### Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks backend availability |

Example response:

```json
{
  "status": "ok",
  "message": "Podcast and Video Summarizer backend is running"
}
```

### Job Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/jobs` | Submit a YouTube video |
| POST | `/api/jobs/upload` | Upload a local media file |
| GET | `/api/jobs/{job_id}` | Check processing status |
| GET | `/api/jobs/{job_id}/result` | Retrieve processed results |

#### Submit a YouTube Video

**POST** `/api/jobs`

Request body:

```json
{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "method": "both"
}
```

Supported methods:

- `semantic`
- `llm`
- `both`

Example response:

```json
{
  "job_id": "example_job_id",
  "status": "queued",
  "message": "Your video has been submitted for processing."
}
```

#### Upload a Media File

**POST** `/api/jobs/upload`

Content type: `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| `file` | File | Audio or video file |
| `chapter_method` | String | semantic, llm, or both |

Supported formats:

- Audio: MP3, WAV, M4A, AAC, OGG, FLAC
- Video: MP4, MOV, WEBM, MKV

Maximum upload size: 500 MB.

#### Check Job Status

**GET** `/api/jobs/{job_id}`

Example response:

```json
{
  "job_id": "example_job_id",
  "status": "completed",
  "current_stage": "completed",
  "progress": 100,
  "message": "Completed",
  "error": null
}
```

Possible job statuses:

- `queued`
- `processing`
- `completed`
- `failed`

#### Retrieve Results

**GET** `/api/jobs/{job_id}/result`

Returns:

- Job information
- Video title and duration
- Processing method
- AI-generated TL;DR
- Overview
- Timestamped transcript
- Chapter titles and summaries
- Processing warnings

### Download Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/jobs/{job_id}/download` | Download all results as ZIP |
| GET | `/api/jobs/{job_id}/transcript` | Download transcript JSON |
| GET | `/api/jobs/{job_id}/summary` | Download summary JSON |
| GET | `/api/jobs/{job_id}/chapters` | Download chapter timestamps |
| GET | `/api/jobs/{job_id}/report` | Download Markdown report |

The ZIP archive includes available metadata, transcript, sentences, and method-specific results.

## 5. Processing Workflow

The backend delegates media processing to the existing `podsum` pipeline.

```text
Frontend
   |
   v
FastAPI Backend
   |
   v
Job Creation
   |
   v
Background Processing
   |
   v
Existing podsum Pipeline
   |
   ├── Ingest
   ├── Transcribe
   ├── Clean
   ├── Segment
   ├── Summarize
   └── Report
   |
   v
Generated Results
   |
   v
Results API / ZIP Downloads
   |
   v
Frontend
```

The processing pipeline supports two chapter-generation approaches:

**Semantic Chaptering**
- Uses sentence embeddings to identify topic boundaries.
- Groups related sentences into chapters.

**LLM Chaptering**
- Uses a language model to generate chapter titles and summaries.

**Both**
- Runs both approaches and generates separate outputs for comparison.

## 6. Output Directory

Processed jobs are stored under:

```text
data/
├── uploads/
│   └── <upload_id>/
│
└── runs/
    └── api/
        └── <job_id>/
            ├── meta.json
            ├── manifest.json
            ├── transcript.json
            ├── sentences.json
            │
            ├── semantic/
            │   ├── chapters.json
            │   ├── summarized.json
            │   ├── result.json
            │   ├── report.md
            │   └── youtube_chapters.txt
            │
            └── llm/
                ├── chapters.json
                ├── summarized.json
                ├── result.json
                ├── report.md
                └── youtube_chapters.txt
```

Some optional output files may be absent depending on the processing method and pipeline execution.

## 7. CORS Configuration

The backend allows requests from the local Vite frontend.

In `backend/app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

Add the deployed frontend origin when deploying the application.

## 8. Important Implementation Notes

- The backend uses a background thread pool to execute processing jobs.
- The existing `podsum` pipeline is responsible for transcription, segmentation, summarization, and report generation.
- The API layer handles request validation, job management, status tracking, result formatting, and downloads.
- Job records are currently stored in memory. Restarting the backend clears existing job records, although generated output files remain on disk.
- The current background executor is configured with one worker.
- The current implementation is intended as a project MVP and would need persistent job storage and additional production safeguards for larger deployments.

## 9. Running the Complete Application

Start the backend from the repository root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Start the frontend in another terminal:

```powershell
cd podsum-frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

The application is now ready for local development and testing.

---

**Project:** Podcast and Video Summarizer with Auto-Chaptering

**Backend:** FastAPI + Python

**Processing Engine:** Existing `podsum` pipeline