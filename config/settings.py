import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    BASE_DIR = Path(__file__).parent.parent
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Paths
    TRAINING_CSV_PATH = os.getenv("TRAINING_CSV_PATH", "data/UpdatedResumeDataSet.csv")
    CLASSIFIER_MODEL_PATH = os.getenv("CLASSIFIER_MODEL_PATH", "data/classifier_model.joblib")
    LOG_DIR = BASE_DIR / "logs"
    
    # Model Settings
    PDF_DPI = int(os.getenv("PDF_DPI", 200))
    ALPHA = float(os.getenv("ALPHA", 0.6))
    SEED = 42
    DEVICE = "cpu"
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls):
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in environment")
        cls.LOG_DIR.mkdir(exist_ok=True)
