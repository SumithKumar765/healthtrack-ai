"""
Stress-tests the actual saved TfidfVectorizer + LogisticRegression artifacts
against partial (1–3 symptoms) and noisy inputs.
"""

import random
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

base_dir = Path(__file__).resolve().parent
artifacts_dir = base_dir.parent / "app" / "ml" / "artifacts"

model = joblib.load(artifacts_dir / "model.joblib")
vectorizer = joblib.load(artifacts_dir / "vectorizer.joblib")

df = pd.read_csv(base_dir / "dataset.csv")
_, test_df = train_test_split(
    df, test_size=0.2, stratify=df["condition"], random_state=42
)

test_symptoms = test_df["symptoms"].str.split(", ").tolist()
y_true = test_df["condition"].values
all_symptoms = sorted({s for row in test_symptoms for s in row})
rng = random.Random(42)


def keep_k(k: int):
    return lambda s: rng.sample(s, min(k, len(s)))


def add_noise(n: int):
    return lambda s: s + rng.sample([x for x in all_symptoms if x not in s], n)


def evaluate(label: str, transform_fn) -> None:
    modified = [", ".join(transform_fn(s)) for s in test_symptoms]
    X_vec = vectorizer.transform(modified)
    probs = model.predict_proba(X_vec)

    top1 = (model.classes_[probs.argmax(axis=1)] == y_true).mean()
    top3 = np.mean(
        [
            y_true[i] in model.classes_[np.argsort(-probs[i])[:3]]
            for i in range(len(y_true))
        ]
    )
    print(f"{label:<22} top1={top1:.2%}   top3={top3:.2%}")


if __name__ == "__main__":
    evaluate("Original test set", lambda s: s)
    evaluate("Only 3 symptoms", keep_k(3))
    evaluate("Only 2 symptoms", keep_k(2))
    evaluate("Only 1 symptom", keep_k(1))
    evaluate("+2 noise symptoms", add_noise(2))
    evaluate("+3 noise symptoms", add_noise(3))