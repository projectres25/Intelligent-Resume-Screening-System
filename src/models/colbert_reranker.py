import torch
import torch.nn.functional as F
from typing import List
from src.utils.text_utils import clean_text
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class ColBERTReranker:
    def __init__(self, tokenizer, model, device: str):
        self.tokenizer = tokenizer
        self.model = model
        self.device = device
    
    def encode(self, text: str) -> torch.Tensor:
        tokens = self.tokenizer(
            text, return_tensors="pt", truncation=True, max_length=256
        ).to(self.device)
        with torch.no_grad():
            emb = self.model(**tokens).last_hidden_state
        return F.normalize(emb, p=2, dim=-1)
    
    def score(self, query: str, document: str) -> float:
        try:
            q_emb = self.encode(query)[0]
            d_emb = self.encode(document)[0]
            sim = torch.matmul(q_emb, d_emb.T)
            return float(sim.max(dim=1).values.sum().item())
        except Exception as e:
            logger.error(f"ColBERT scoring error: {e}")
            return 0.0

    def score_preencoded(self, q_emb: torch.Tensor, document: str) -> float:
        """Score using a pre-encoded query embedding to avoid re-encoding the JD per resume."""
        try:
            d_emb = self.encode(document)[0]
            sim = torch.matmul(q_emb, d_emb.T)
            return float(sim.max(dim=1).values.sum().item())
        except Exception as e:
            logger.error(f"ColBERT scoring error: {e}")
            return 0.0
    
    def get_matched_terms(self, query: str, document: str, top_k: int = 6) -> List[str]:
        jd_terms = {w for w in clean_text(query).split() if len(w) > 3}
        resume_terms = clean_text(document).split()
        matched = [w for w in resume_terms if w in jd_terms]
        return list(dict.fromkeys(matched))[:top_k]
