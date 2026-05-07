import io
import numpy as np
import easyocr
import pdf2image
from typing import List, Optional
from pdfminer.high_level import extract_text
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class PDFExtractor:
    def __init__(self, reader: easyocr.Reader):
        self.reader = reader
    
    def extract_text_pdfminer(self, pdf_bytes: bytes) -> Optional[str]:
        try:
            text = extract_text(io.BytesIO(pdf_bytes))
            return text if text and len(text) > 50 else None
        except Exception as e:
            logger.warning(f"PDFMiner extraction failed: {e}")
            return None
    
    def pdf_to_images(self, pdf_bytes: bytes) -> List:
        try:
            return pdf2image.convert_from_bytes(pdf_bytes, dpi=Config.PDF_DPI)
        except Exception as e:
            logger.error(f"PDF to image conversion failed: {e}")
            return []
    
    def extract_from_image(self, pil_image) -> str:
        img = np.array(pil_image.convert('RGB'))
        return " ".join(self.reader.readtext(img, detail=0))
    
    def extract_with_ocr(self, pdf_bytes: bytes) -> str:
        images = self.pdf_to_images(pdf_bytes)
        return " ".join([self.extract_from_image(img) for img in images if img])
    
    def extract(self, pdf_bytes: bytes) -> str:
        text = self.extract_text_pdfminer(pdf_bytes)
        if not text or len(text) < 50:
            logger.info("Using OCR extraction")
            text = self.extract_with_ocr(pdf_bytes)
        return text
