
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.upload import router as upload_router
from app.routes.github import router as github_router



app = FastAPI(
    title="AI Code Auditor",
    description="AI-powered repository security and bug analysis",
    version="1.0.0"
)

app.include_router(upload_router, prefix="/api/repository", tags=["Repository"])
app.include_router(github_router, prefix="/api/repository", tags=["Repository"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "AI Code Auditor Backend is running!"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AI Code Auditor"
    }
