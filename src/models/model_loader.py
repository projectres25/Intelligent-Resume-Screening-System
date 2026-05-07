import torch
import easyocr
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModel
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

_ocr_reader = None
_colbert_model = None
_sbert_model = None

def load_ocr_reader() -> easyocr.Reader:
    global _ocr_reader
    if _ocr_reader is None:
        logger.info("Loading EasyOCR")
        _ocr_reader = easyocr.Reader(["en"], gpu=torch.cuda.is_available())
    return _ocr_reader

def load_colbert_model():
    global _colbert_model
    if _colbert_model is None:
        logger.info("Loading ColBERT")
        tokenizer = AutoTokenizer.from_pretrained("colbert-ir/colbertv2.0")
        model = AutoModel.from_pretrained("colbert-ir/colbertv2.0").to(Config.DEVICE)
        model.eval()
        _colbert_model = (tokenizer, model)
    return _colbert_model

def load_sbert_model():
    global _sbert_model
    if _sbert_model is None:
        logger.info("Loading SBERT")
        _sbert_model = SentenceTransformer('all-MiniLM-L6-v2')
    return _sbert_model
