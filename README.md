# HealthTrack AI

An AI-powered symptom checker built for patients who want to better understand their symptoms before visiting a healthcare provider. Built with **FastAPI**, **scikit-learn**, **SQLite**, and **React + Tailwind CSS**.

> **Medical Disclaimer:** This application uses synthetic mock data for demonstration purposes only. It is **NOT** medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional.

---

## Features & Requirement Coverage

- **Symptom Input Form & Validation:** Hybrid comma-separated text input + two-way synced quick-tap symptom chips with live search filtering. Submitting without symptoms displays the exact required error: `Please enter at least one symptom`.
- **Machine Learning Prediction Pipeline:** Trained `TfidfVectorizer` + `LogisticRegression` model on a reproducible 900-row synthetic dataset covering 15 health conditions and 73 unique symptoms, returning calibrated confidence scores.
- **Results Display & Save History:** Always displays **at least 3 potential conditions** (1 Hero match + ranked alternatives) with confidence bars, urgency indicators, clinical next steps, adaptive condition-based color theming, `.txt` export, and persistent SQLite **Saved Results**.
- **Graceful Error Handling:** Rejects gibberish, out-of-vocabulary tokens, low-confidence inputs, or inference failures with the exact required message: `Unable to predict conditions at this time`.
- **Security & Correctness:** Strict Pydantic v2 input validation (HTML tag stripping, whitespace normalization, max length/count limits), explicit CORS configuration, and safe global exception handlers that never expose stack traces.

---

## Project Architecture

```text
healthtrack-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, global & validation error handlers
│   │   ├── schemas.py           # Pydantic v2 validation & HTML sanitization
│   │   ├── database.py          # SQLite persistence for saved results
│   │   ├── routes/predict.py    # /api/symptoms, /api/predict, /api/results
│   │   └── ml/
│   │       ├── predictor.py     # Model loader, alias mapping, confidence threshold & fallback
│   │       └── artifacts/       # model.joblib, vectorizer.joblib, metadata, metrics
│   ├── ml_pipeline/
│   │   ├── generate_dataset.py  # Reproducible synthetic dataset generator (900 rows, 15 conditions)
│   │   ├── train.py             # 5-fold CV benchmark (LR vs NB vs RF) & artifact export
│   │   └── stress_test.py       # Partial (1–3 symptoms) & noisy input robustness evaluation
│   ├── tests/
│   │   ├── test_model.py        # ML unit tests (top-3, aliases, gibberish fallback)
│   │   └── test_api.py          # FastAPI integration tests with isolated temp SQLite DB
│   ├── pytest.ini
│   └── requirements.txt
└── frontend/
    └── src/
        ├── pages/               # HomePage, ResultsPage, SavedResultsPage
        ├── components/          # Navbar, ConditionIcon, DisclaimerBanner
        └── services/api.js      # Centralized API client
```

---

## Setup & Run Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+ and npm

### 1. Clone the Repository

```bash
git clone https://github.com/SumithKumar765/healthtrack-ai.git
cd healthtrack-ai
```

### 2. Backend Setup (FastAPI + ML Pipeline)

```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Windows (Git Bash)
source .venv/Scripts/activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

*(Optional — pre-trained artifacts are already included, or regenerate and retrain from scratch):*

```bash
python ml_pipeline/generate_dataset.py
python ml_pipeline/train.py
python ml_pipeline/stress_test.py
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload --port 8000
```

API docs are available at http://127.0.0.1:8000/docs.

### 3. Frontend Setup (React + Vite + Tailwind CSS)

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### 4. Run Automated Tests

From `backend/` (with `.venv` active):

```bash
pytest -v
```

---

## Machine Learning Approach & Evaluation

### Dataset (`ml_pipeline/generate_dataset.py`)

- 900 synthetic patient cases (60 per condition across 15 common conditions and 73 unique symptoms).
- Each row samples 2–4 core symptoms, 0–2 secondary symptoms, and a 15% probability of an unrelated noise symptom to mimic real patient reporting.

### Model Comparison (`ml_pipeline/train.py`)

Features are extracted using `TfidfVectorizer(ngram_range=(1, 2))` and evaluated with an 80/20 stratified train/test split and 5-fold stratified cross-validation:

| Model | 5-Fold CV Macro F1 | Test Accuracy | Test Macro F1 | Test Top-3 Accuracy |
|---|---|---|---|---|
| **Logistic Regression (Selected)** | 0.9904 | 1.0000 | 1.0000 | 1.0000 |
| Multinomial Naive Bayes | 0.9918 | 1.0000 | 1.0000 | 1.0000 |
| Random Forest | 0.9861 | 0.9944 | 0.9944 | 1.0000 |

### Robustness Stress Test (`ml_pipeline/stress_test.py`)

Because synthetic datasets produce near-100% accuracy on clean splits, the saved model was stress-tested against partial and noisy symptom inputs:

| Scenario | Top-1 Accuracy | Top-3 Accuracy |
|---|---|---|
| Original test set | 100.0% | 100.0% |
| Only 3 symptoms | 96.7% | 100.0% |
| Only 2 symptoms | 92.2% | 99.4% |
| Only 1 symptom | 76.1% | 91.1% |
| +2 / +3 random noise symptoms | ~97.0% | 100.0% |

> **Caveat:** These metrics validate pipeline stability on synthetic data; real-world clinical deployment would require licensed medical datasets and clinical validation.

---

## API Input & Output Examples

### 1. Valid Prediction (`POST /api/predict`)

**Request:**

```json
{
  "symptoms": ["headache", "light sensitivity", "nausea"]
}
```

**Response (200 OK):**

```json
{
  "symptoms": ["headache", "light sensitivity", "nausea"],
  "predictions": [
    {
      "condition": "Migraine",
      "confidence": 0.6512,
      "confidence_percent": 65,
      "description": "A neurological condition causing intense, often one-sided headaches.",
      "next_step": "Rest in a quiet, dark room and consult a doctor for recurring episodes or preventive options.",
      "urgency": "Moderate",
      "theme": { "key": "violet", "primary": "#6D28D9", "tint": "#F5F3FF", "icon": "zap" }
    },
    {
      "condition": "Tension Headache",
      "confidence": 0.0891,
      "confidence_percent": 9,
      "description": "The most common headache type, often linked to stress or muscle strain.",
      "next_step": "Try rest, hydration, gentle neck stretches, and stress management.",
      "urgency": "Low",
      "theme": { "key": "indigo", "primary": "#4338CA", "tint": "#EEF2FF", "icon": "brain" }
    },
    {
      "condition": "Viral Gastroenteritis",
      "confidence": 0.0642,
      "confidence_percent": 6,
      "description": "An intestinal infection often referred to as stomach flu.",
      "next_step": "Focus on small, frequent sips of oral rehydration fluids. Seek care if unable to keep fluids down.",
      "urgency": "Moderate",
      "theme": { "key": "amber", "primary": "#B45309", "tint": "#FFFBEB", "icon": "alert" }
    }
  ],
  "low_input_hint": null,
  "disclaimer": "This is a demo using mock data. It is NOT medical advice. Please consult a healthcare professional."
}
```

### 2. Empty Input Validation (`POST /api/predict`)

**Request:**

```json
{ "symptoms": [] }
```

**Response (422 Unprocessable Entity):**

```json
{ "detail": "Please enter at least one symptom" }
```

### 3. Unpredictable / Gibberish Input (`POST /api/predict`)

**Request:**

```json
{ "symptoms": ["asdfghjkl"] }
```

**Response (422 Unprocessable Entity):**

```json
{ "detail": "Unable to predict conditions at this time" }
```

---

## Key Decisions

- **Logistic Regression over Naive Bayes / Random Forest:** Selected for calibrated multi-class probabilities (`predict_proba`), direct symptom-weight interpretability, millisecond inference latency, and tied top accuracy.
- **Evaluation-Driven UX:** Stress testing revealed Top-1 drops to 76.1% on single-symptom inputs while Top-3 remains 91.1%. As a result, the API always guarantees at least 3 ranked predictions and surfaces an accuracy hint when only 1 symptom is entered.
- **Zero-Match & Confidence Guardrails:** Checking `vec.nnz == 0` and enforcing `CONFIDENCE_THRESHOLD = 0.12` ensures unrecognized inputs never produce misleading guesses and reliably return `Unable to predict conditions at this time`.
- **SQLite for Persistence:** Provides real backend persistence for Saved Results with zero external database setup required for evaluators.

---

## AI Usage

In accordance with the assignment's AI policy, here is a transparent breakdown of AI tool usage:

- **Tools Used:** Google Gemini (architecture planning, code scaffolding, UI/UX design refinement, and test structuring) and VS Code / GitHub Copilot (inline editor assistance).
- **Parts Touched:** Initial scaffolding for the synthetic dataset generator (`generate_dataset.py`), model training script (`train.py`), FastAPI endpoints, React + Tailwind components, and pytest cases.
- **What I Verified and Changed:**
  - Verified all acceptance criteria end-to-end (exact validation string `Please enter at least one symptom`, exact fallback error `Unable to predict conditions at this time`, and guaranteed 3+ predictions on the Results page).
  - Replaced an initial separate `MultiLabelBinarizer` stress-test prototype with `ml_pipeline/stress_test.py` so it evaluates the actual production `TfidfVectorizer` + `model.joblib` artifacts.
  - Debugged module structure (`app/ml/predictor.py` import paths), verified CORS and Pydantic HTML-sanitization behavior via Swagger and pytest (12/12 passing), and manually tested all UI flows across desktop and mobile layouts.
