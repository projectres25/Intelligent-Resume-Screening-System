import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List
from sentence_transformers import util

from config.settings import Config
from src.models.model_loader import load_ocr_reader, load_colbert_model, load_sbert_model
from src.models.colbert_reranker import ColBERTReranker
from src.services.pdf_extractor import PDFExtractor
from src.services.classifier import ResumeClassifier
from src.services.gemini_service import GeminiFeedbackGenerator
from src.utils.text_utils import extract_contact_info
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class ResumePipeline:
    def __init__(self):
        # Load all 3 heavy models in parallel
        with ThreadPoolExecutor(max_workers=3) as ex:
            f_ocr = ex.submit(load_ocr_reader)
            f_sbert = ex.submit(load_sbert_model)
            f_colbert = ex.submit(load_colbert_model)
        self.ocr_reader = f_ocr.result()
        self.sbert_model = f_sbert.result()
        tokenizer, model = f_colbert.result()

        self.pdf_extractor = PDFExtractor(self.ocr_reader)
        self.colbert = ColBERTReranker(tokenizer, model, Config.DEVICE)
        self.classifier = ResumeClassifier(model_path=Config.CLASSIFIER_MODEL_PATH)
        self.gemini = GeminiFeedbackGenerator()
    
    def initialize_classifier(self, csv_path: str, force: bool = False):
        train_size = self.classifier.train(csv_path, force=force)
        if train_size:
            logger.info(f"Classifier trained on {train_size} samples")
        else:
            logger.info("Classifier loaded from saved model")
    
    def process_single_resume(self, pdf_path: str) -> Dict:
        with open(pdf_path, 'rb') as f:
            pdf_bytes = f.read()
        
        text = self.pdf_extractor.extract(pdf_bytes)
        category = self.classifier.predict(text)
        contact = extract_contact_info(text)
        
        return {
            "file": Path(pdf_path).name,
            "text": text,
            "category": category,
            "contact": contact
        }
    
    def rank_resumes(
        self, 
        resume_dir: str, 
        job_description: str, 
        top_n: int
    ) -> pd.DataFrame:
        resume_path = Path(resume_dir)
        if not resume_path.exists():
            raise FileNotFoundError(f"Resume directory not found: {resume_dir}")
        
        pdf_files = list(resume_path.glob("*.pdf"))
        if not pdf_files:
            raise ValueError("No PDF files found")
        
        logger.info(f"Processing {len(pdf_files)} resumes...")

        raw_data = []
        # Process all PDFs in parallel
        with ThreadPoolExecutor(max_workers=min(4, len(pdf_files))) as ex:
            futures = {ex.submit(self.process_single_resume, str(p)): p for p in pdf_files}
            for future in as_completed(futures):
                try:
                    raw_data.append(future.result())
                except Exception as e:
                    logger.error(f"Error processing {futures[future].name}: {e}")
        
        if not raw_data:
            return pd.DataFrame()
        
        return self._score_and_rank(raw_data, job_description, top_n)
    
    def _score_and_rank(
        self,
        raw_data: List[Dict],
        job_description: str,
        top_n: int
    ) -> pd.DataFrame:
        # Pre-encode JD once for both models
        jd_sbert = self.sbert_model.encode(job_description, convert_to_tensor=True)
        jd_colbert = self.colbert.encode(job_description)[0]  # encode once, reuse

        # Batch-encode all resume texts in one SBERT call
        texts = [item['text'] for item in raw_data]
        res_embs = self.sbert_model.encode(texts, batch_size=16, convert_to_tensor=True)

        # Step 1: score all resumes (no Gemini yet)
        scored = []
        for item, res_emb in zip(raw_data, res_embs):
            try:
                sbert_score = util.pytorch_cos_sim(jd_sbert, res_emb).item()
                colbert_score = self.colbert.score_preencoded(jd_colbert, item['text'])
                hybrid_score = Config.ALPHA * sbert_score + (1 - Config.ALPHA) * colbert_score
                scored.append({**item, "sbert": sbert_score, "colbert": colbert_score, "hybrid": hybrid_score})
            except Exception as e:
                logger.error(f"Error scoring {item['file']}: {e}")

        if not scored:
            return pd.DataFrame()

        # Step 2: sort and take top_n
        top_items = sorted(scored, key=lambda x: x['hybrid'], reverse=True)[:top_n]

        results = []
        for item in top_items:
            try:
                matched_terms = self.colbert.get_matched_terms(job_description, item['text'])
                feedback = self.gemini.generate_feedback(
                    job_description, item['text'], matched_terms, item['category'],
                    hybrid_score=item['hybrid']
                )
                email_content = self.gemini.generate_email(
                    item['contact']['name'], item['category'], feedback,
                    item['contact']['email'], item['contact']['phone'],
                    hybrid_score=item['hybrid']
                )
                results.append({
                    "File": item['file'],
                    "Name": item['contact']['name'],
                    "Category": item['category'],
                    "Email": item['contact']['email'],
                    "Phone": item['contact']['phone'],
                    "SBERT_Score": item['sbert'],
                    "ColBERT_Score": item['colbert'],
                    "Hybrid_Score": item['hybrid'],
                    "Matched_Terms": ", ".join(matched_terms),
                    "Feedback": feedback,
                    "Email_Content": email_content
                })
            except Exception as e:
                logger.error(f"Error processing {item['file']}: {e}")

        if not results:
            return pd.DataFrame()

        df = pd.DataFrame(results)
        df.insert(0, 'Rank', range(1, len(df) + 1))
        return df
