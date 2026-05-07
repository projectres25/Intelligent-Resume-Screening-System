import joblib
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from src.utils.text_utils import clean_text
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class ResumeClassifier:
    def __init__(self, model_path: str = "data/classifier_model.joblib"):
        self.model_path = Path(model_path)
        self.tfidf = None
        self.classifier = None
        self.is_trained = False
        self._load()

    def _load(self):
        if self.model_path.exists():
            data = joblib.load(self.model_path)
            self.tfidf = data["tfidf"]
            self.classifier = data["classifier"]
            self.is_trained = True
            logger.info(f"Classifier loaded from {self.model_path}")

    def _save(self):
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"tfidf": self.tfidf, "classifier": self.classifier}, self.model_path)
        logger.info(f"Classifier saved to {self.model_path}")

    def train(self, csv_path: str, force: bool = False):
        if self.is_trained and not force:
            logger.info("Classifier already trained. Skipping. Use force=True to retrain.")
            return 0

        if not Path(csv_path).exists():
            raise FileNotFoundError(f"Training CSV not found: {csv_path}")

        df = pd.read_csv(csv_path)
        if 'Resume' not in df.columns or 'Category' not in df.columns:
            raise ValueError("CSV must contain 'Resume' and 'Category' columns")

        df['Resume_Clean'] = df['Resume'].apply(clean_text)

        self.tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
        X = self.tfidf.fit_transform(df['Resume_Clean'].fillna(''))
        y = df['Category']

        self.classifier = LogisticRegression(max_iter=1000)
        self.classifier.fit(X, y)
        self.is_trained = True
        self._save()

        logger.info(f"Classifier trained on {len(df)} samples")
        return len(df)

    def predict(self, text: str) -> str:
        if not self.is_trained:
            return "Unknown"
        cleaned = clean_text(text)
        return str(self.classifier.predict(self.tfidf.transform([cleaned]))[0])
