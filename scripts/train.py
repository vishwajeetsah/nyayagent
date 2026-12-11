"""Train + evaluate the classifier; saves model and prints real metrics.

Usage: python scripts/train.py
Split: stratified 80/20, seed 42.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from nyayagent.classifier import load_dataset, save_model, train


def main() -> None:
    texts, labels = load_dataset()
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels)
    model = train(x_train, y_train)
    pred = model.predict(x_test)
    print(f"Dataset: {len(texts)} examples, {len(set(labels))} categories")
    print(f"Train: {len(x_train)}  Test: {len(x_test)}")
    print(f"Accuracy: {accuracy_score(y_test, pred):.4f}")
    print(classification_report(y_test, pred, digits=3, zero_division=0))
    # Retrain on full data for the shipped artifact
    full = train(texts, labels)
    path = save_model(full)
    print(f"Saved full-data model to {path}")


if __name__ == "__main__":
    main()
