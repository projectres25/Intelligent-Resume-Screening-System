import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
import shutil
from pathlib import Path
import tempfile

from src.core.pipeline import ResumePipeline
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()
pipeline = None

def get_pipeline():
    global pipeline
    if pipeline is None:
        pipeline = ResumePipeline()
        pipeline.initialize_classifier(Config.TRAINING_CSV_PATH)
    return pipeline

@router.post("/retrain")
async def retrain_classifier(csv: UploadFile = File(None)):
    """Force retrain the classifier. Optionally upload a new CSV dataset."""
    pipe = get_pipeline()
    csv_path = Config.TRAINING_CSV_PATH

    if csv is not None:
        saved_csv = Path(csv_path)
        saved_csv.parent.mkdir(parents=True, exist_ok=True)
        with open(saved_csv, 'wb') as f:
            shutil.copyfileobj(csv.file, f)

    try:
        train_size = pipe.classifier.train(csv_path, force=True)
        return {"status": "retrained", "samples": train_size}
    except Exception as e:
        raise HTTPException(500, f"Retraining failed: {str(e)}")


async def categorize_resumes(resumes: List[UploadFile] = File(...)):
    if not resumes:
        raise HTTPException(400, "At least one resume is required")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        for resume in resumes:
            if not resume.filename.endswith('.pdf'):
                continue
            file_path = temp_path / resume.filename
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(resume.file, f)
        
        pipe = get_pipeline()
        results = []
        
        for pdf_file in temp_path.glob("*.pdf"):
            try:
                data = pipe.process_single_resume(str(pdf_file))
                results.append({
                    "File": data['file'],
                    "Category": data['category'],
                    "Email": data['contact']['email']
                })
            except Exception as e:
                logger.error(f"Error categorizing {pdf_file.name}: {e}")
        
        return {
            "results": results,
            "total_processed": len(resumes)
        }

@router.post("/screen")
async def screen_resumes(
    job_description: str = Form(...),
    top_n: int = Form(5),
    resumes: List[UploadFile] = File(...)
):
    if not job_description.strip():
        raise HTTPException(400, "Job description is required")
    
    if not resumes:
        raise HTTPException(400, "At least one resume is required")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        for resume in resumes:
            if not resume.filename.endswith('.pdf'):
                continue
            file_path = temp_path / resume.filename
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(resume.file, f)
        
        pipe = get_pipeline()
        results = pipe.rank_resumes(str(temp_path), job_description, top_n)
        
        if results.empty:
            return {"results": [], "message": "No results generated"}
        
        return {
            "results": results.to_dict('records'),
            "total_processed": len(resumes),
            "top_candidates": len(results)
        }

@router.post("/initialize")
async def initialize_models():
    try:
        get_pipeline()
        return {"status": "initialized", "message": "Models loaded successfully"}
    except Exception as e:
        raise HTTPException(500, f"Initialization failed: {str(e)}")
