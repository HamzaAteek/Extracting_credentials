"""
Advanced Sensitive Data Extraction Engine
ML + Regex + NER (Production Ready)
Author: Professional Security Engineer Style
"""

import re
import os
import pickle
from typing import List, Optional
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

from regex_extractor import CredentialMatch


# =========================
# Configuration
# =========================

SUPPORTED_LABELS = {
    "username",
    "password",
    "email",
    "api_key",
    "token",
    "normal"
}


# =========================
# ML Extractor
# =========================

class MLExtractor:
    """
    Machine Learning based extractor for sensitive data
    Combines:
    - Character TF-IDF
    - RandomForest
    - Regex validation
    - Optional spaCy NER
    """

    def __init__(self, model_path: Optional[str] = None):
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            max_features=8000
        )

        self.classifier = RandomForestClassifier(
            n_estimators=300,
            max_depth=None,
            random_state=42,
            n_jobs=-1
        )

        self.is_trained = False

        # Load spaCy if available
        self.nlp = None
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                self.nlp = None

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    # =========================
    # Dataset Handling
    # =========================

    def load_dataset(self, path: str):
        """
        Expected format (TSV):
        label<TAB>text
        """
        X, y = [], []

        with open(path, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line or "\t" not in line:
                    continue

                label, text = line.split("\t", 1)
                label = label.strip().lower()

                if label not in SUPPORTED_LABELS:
                    continue

                X.append(text.strip())
                y.append(label)

        if not X:
            raise ValueError("Dataset is empty or invalid")

        return X, y

    # =========================
    # Training
    # =========================

    def train(self, X: List[str], y: List[str]):
        """
        Train ML model on real-world data
        """
        X_vec = self.vectorizer.fit_transform(X)
        self.classifier.fit(X_vec, y)
        self.is_trained = True

    # =========================
    # Prediction
    # =========================

    def predict_label(self, text: str) -> str:
        if not self.is_trained:
            raise RuntimeError("Model not trained")

        vec = self.vectorizer.transform([text])
        return self.classifier.predict(vec)[0]

    # =========================
    # Extraction Helpers
    # =========================

    def _regex_extract(self, text: str) -> List[CredentialMatch]:
        matches = []

        patterns = {
            "email": r"[\w\.-]+@[\w\.-]+\.\w+",
            "username": r"(?:user(?:name)?|login)\s*[:=]\s*([^\s\"']+)",
            "password": r"(?:pass(?:word)?|pwd)\s*[:=]\s*([^\s\"']+)",
            "api_key": r"(?:api[_-]?key)\s*[:=]\s*([A-Za-z0-9_\-]{16,})",
            "token": r"(?:token|access[_-]?token)\s*[:=]\s*([A-Za-z0-9\.\-_]{16,})",
        }

        for cred_type, pattern in patterns.items():
            for match in re.finditer(pattern, text, re.IGNORECASE):
                value = match.group(1) if match.groups() else match.group(0)
                matches.append(
                    CredentialMatch(
                        type=cred_type,
                        value=value,
                        context=text,
                        position=(match.start(), match.end())
                    )
                )

        return matches

    def _ner_extract(self, text: str) -> List[CredentialMatch]:
        if not self.nlp:
            return []

        matches = []
        doc = self.nlp(text)

        for ent in doc.ents:
            if ent.label_ in {"PERSON", "ORG"}:
                matches.append(
                    CredentialMatch(
                        type="username",
                        value=ent.text,
                        context=text,
                        position=(ent.start_char, ent.end_char)
                    )
                )

        return matches

    # =========================
    # Public Extraction API
    # =========================

    def extract(self, text: str) -> List[CredentialMatch]:
        """
        Main extraction pipeline:
        1. Regex (high confidence)
        2. ML classification
        3. Optional NER enrichment
        """
        results: List[CredentialMatch] = []

        # Step 1: Regex (precise)
        results.extend(self._regex_extract(text))

        # Step 2: ML classification (context aware)
        for chunk in re.split(r"[.\n]", text):
            chunk = chunk.strip()
            if not chunk:
                continue

            label = self.predict_label(chunk)

            if label != "normal":
                value_match = re.search(r"[:=]\s*([^\s\"']+)", chunk)
                if value_match:
                    value = value_match.group(1)
                    results.append(
                        CredentialMatch(
                            type=label,
                            value=value,
                            context=chunk,
                            position=(chunk.find(value), chunk.find(value) + len(value))
                        )
                    )

        # Step 3: NER (low confidence / enrichment)
        results.extend(self._ner_extract(text))

        return results

    # =========================
    # Persistence
    # =========================

    def save_model(self, path: str):
        with open(path, "wb") as f:
            pickle.dump(
                {
                    "vectorizer": self.vectorizer,
                    "classifier": self.classifier,
                    "is_trained": self.is_trained,
                },
                f,
            )

    def load_model(self, path: str):
        with open(path, "rb") as f:
            data = pickle.load(f)

        self.vectorizer = data["vectorizer"]
        self.classifier = data["classifier"]
        self.is_trained = data["is_trained"]
