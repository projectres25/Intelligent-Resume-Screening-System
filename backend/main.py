import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from config.settings import Config
from backend.api.routes import screening

app = FastAPI(title="AI Resume Ranker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(screening.router, prefix="/api", tags=["screening"])

@app.get("/")
def root():
    return {"message": "AI Resume Ranker API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    Config.validate()
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
