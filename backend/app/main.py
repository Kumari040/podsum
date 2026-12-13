import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routes import health
from backend.app.routes import jobs
from backend.app.routes import results
from backend.app.routes import downloads

app = FastAPI(
    title="Podcast and Video Summarizer API",
    description="Backend API for podcast and video summarization",
    version="1.0.0"
)


# Allow local development and the deployed frontend.
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

frontend_origin = os.getenv("PODSUM_FRONTEND_ORIGIN")

if frontend_origin:
    allowed_origins.extend(
        origin.strip()
        for origin in frontend_origin.split(",")
        if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes.
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(
    jobs.router,
    prefix="/api/jobs",
    tags=["Jobs"]
)
app.include_router(
    results.router,
    prefix="/api/jobs",
    tags=["Results"]
)
app.include_router(
    downloads.router,
    prefix="/api/jobs",
    tags=["Downloads"]
)

@app.get("/")
def root():
    return {
        "message": "Welcome to the Podcast and Video Summarizer API",
        "docs": "/docs"
    }
