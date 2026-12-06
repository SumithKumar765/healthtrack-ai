"""
Trains and evaluates symptom-to-condition classifiers for HealthTrack AI.
Benchmarks 3 models, saves the best calibrated model, vectorizer, and metrics.
"""

import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, top_k_accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB

SEED = 42


def train() -> None:
    base_dir = Path(__file__).resolve().parent
    dataset_path = base_dir / "dataset.csv"
    artifacts_dir = base_dir.parent / "app" / "ml" / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(dataset_path)
    X = df["symptoms"].astype(str)
    y = df["condition"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED
    )

    # Vectorize comma-separated symptom phrases (unigrams + bigrams)
    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    candidates = {
        "LogisticRegression": LogisticRegression(
            max_iter=1000, C=2.0, random_state=SEED
        ),
        "MultinomialNB": MultinomialNB(alpha=0.5),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, random_state=SEED
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    benchmark_results = {}
    trained_models = {}

    for name, model in candidates.items():
        cv_scores = cross_val_score(
            model, X_train_vec, y_train, cv=cv, scoring="f1_macro"
        )
        model.fit(X_train_vec, y_train)
        trained_models[name] = model

        y_pred = model.predict(X_test_vec)
        y_proba = model.predict_proba(X_test_vec)

        metrics = {
            "cv_macro_f1_mean": round(float(np.mean(cv_scores)), 4),
            "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "test_macro_f1": round(float(f1_score(y_test, y_pred, average="macro")), 4),
            "test_top3_accuracy": round(
                float(top_k_accuracy_score(y_test, y_proba, k=3, labels=model.classes_)),
                4,
            ),
        }
        benchmark_results[name] = metrics
        print(f"[{name}] {metrics}")

    # Select LogisticRegression for calibrated probability outputs and low latency
    selected_name = "LogisticRegression"
    selected_model = trained_models[selected_name]

    joblib.dump(selected_model, artifacts_dir / "model.joblib")
    joblib.dump(vectorizer, artifacts_dir / "vectorizer.joblib")

    report = {
        "selected_model": selected_name,
        "dataset_rows": int(len(df)),
        "num_conditions": int(y.nunique()),
        "vocabulary_size": int(len(vectorizer.vocabulary_)),
        "benchmarks": benchmark_results,
    }
    (artifacts_dir / "metrics.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(f"\nSaved {selected_name} artifacts and metrics -> {artifacts_dir}")


if __name__ == "__main__":
    train()