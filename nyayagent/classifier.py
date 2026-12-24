"""ML layer: TF-IDF + Logistic Regression issue classifier.

Trains on the bundled seed dataset (data/seed.jsonl, English + Hinglish
plain-language problem statements) and routes a citizen's problem into a
legal-aid category with calibrated-style confidence and top-3 alternatives.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "seed.jsonl"
MODEL_PATH = Path(os.environ.get("NYAYAGENT_MODEL", Path(__file__).resolve().parent.parent / "models" / "classifier.joblib"))


def load_dataset(path: Path = DATA_PATH) -> tuple[list[str], list[str]]:
    texts, labels = [], []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            texts.append(row["text"])
            labels.append(row["label"])
    return texts, labels


def build_pipeline() -> Pipeline:
    # Word n-grams capture legal keywords; character n-grams make the model
    # robust to Hinglish spelling variation (e.g. tankhwah / tankha).
    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                 sublinear_tf=True, min_df=1)),
    ])
    return Pipeline([
        ("tfidf", features),
        ("clf", LogisticRegression(max_iter=1000, C=1, class_weight="balanced")),
    ])


def train(texts: list[str] | None = None, labels: list[str] | None = None) -> Pipeline:
    if texts is None or labels is None:
        texts, labels = load_dataset()
    model = build_pipeline()
    model.fit(texts, labels)
    return model


def save_model(model: Pipeline, path: Path = MODEL_PATH) -> Path:
    import joblib
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    return path


def load_model(path: Path = MODEL_PATH) -> Pipeline:
    """Load saved model if present; otherwise train from seed data in memory."""
    if path.exists():
        import joblib
        return joblib.load(path)
    return train()


class IssueClassifier:
    """Predict API: category + confidence + top-3 alternatives."""

    def __init__(self, model: Pipeline | None = None):
        self.model = model or load_model()

    def predict(self, text: str) -> dict:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty problem statement")
        proba = self.model.predict_proba([text])[0]
        classes = list(self.model.classes_)
        ranked = sorted(zip(classes, proba), key=lambda kv: kv[1], reverse=True)
        top = [{"category": c, "confidence": round(float(p), 4)} for c, p in ranked[:3]]
        return {"category": top[0]["category"], "confidence": top[0]["confidence"], "top3": top}
