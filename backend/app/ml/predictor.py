import json
from pathlib import Path
from typing import Dict, List
import joblib
import numpy as np

from app.schemas import ConditionPrediction, ConditionTheme

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
CONFIDENCE_THRESHOLD = 0.12

# Common patient phrasing mapped to training vocabulary
SYMPTOM_ALIASES: Dict[str, str] = {
    "painful urination": "burning urination",
    "light sensitivity": "sensitivity to light",
    "sound sensitivity": "sensitivity to sound",
    "abdominal pain": "abdominal cramps",
    "stomach pain": "abdominal cramps",
    "swollen glands": "swollen lymph nodes",
    "cough": "dry cough",
    "fever": "high fever",
}

# Adaptive UI theme palette per condition (matching HealthTrack AI design)
CONDITION_THEMES: Dict[str, Dict[str, str]] = {
    "Seasonal Influenza": {"key": "orange", "primary": "#B93800", "tint": "#FDF4F0", "icon": "thermometer"},
    "Migraine": {"key": "violet", "primary": "#6D28D9", "tint": "#F5F3FF", "icon": "zap"},
    "Allergic Rhinitis": {"key": "emerald", "primary": "#15803D", "tint": "#F0FDF4", "icon": "flower"},
    "Urinary Tract Infection": {"key": "ocean", "primary": "#0E7490", "tint": "#ECFEFF", "icon": "droplet"},
    "Common Cold": {"key": "teal", "primary": "#0F766E", "tint": "#F0FDFA", "icon": "wind"},
    "Strep Throat": {"key": "rose", "primary": "#BE123C", "tint": "#FFF1F2", "icon": "activity"},
    "Asthma Flare-Up": {"key": "sky", "primary": "#0369A1", "tint": "#F0F9FF", "icon": "lungs"},
    "Acute Bronchitis": {"key": "slate", "primary": "#334155", "tint": "#F8FAFC", "icon": "wind"},
    "Viral Gastroenteritis": {"key": "amber", "primary": "#B45309", "tint": "#FFFBEB", "icon": "alert"},
    "Acid Reflux (GERD)": {"key": "amber", "primary": "#C2410C", "tint": "#FFF7ED", "icon": "flame"},
    "Acute Sinusitis": {"key": "teal", "primary": "#0F766E", "tint": "#F0FDFA", "icon": "cloud"},
    "Tension Headache": {"key": "indigo", "primary": "#4338CA", "tint": "#EEF2FF", "icon": "brain"},
    "Iron Deficiency Anemia": {"key": "rose", "primary": "#9F1239", "tint": "#FFF1F2", "icon": "heart"},
    "Dehydration": {"key": "ocean", "primary": "#0E7490", "tint": "#ECFEFF", "icon": "droplet"},
    "Contact Dermatitis": {"key": "emerald", "primary": "#047857", "tint": "#ECFDF5", "icon": "shield"},
}
DEFAULT_THEME = {"key": "teal", "primary": "#0F766E", "tint": "#F0FDFA", "icon": "activity"}


class PredictionUnavailableError(Exception):
    """Raised when the ML model cannot produce a reliable prediction."""


class SymptomPredictor:
    def __init__(self) -> None:
        self.model = None
        self.vectorizer = None
        self.metadata: Dict[str, dict] = {}
        self.symptoms_catalog: List[str] = []

    def load(self) -> None:
        self.model = joblib.load(ARTIFACTS_DIR / "model.joblib")
        self.vectorizer = joblib.load(ARTIFACTS_DIR / "vectorizer.joblib")
        self.metadata = json.loads(
            (ARTIFACTS_DIR / "conditions_metadata.json").read_text(encoding="utf-8")
        )
        self.symptoms_catalog = json.loads(
            (ARTIFACTS_DIR / "symptoms_catalog.json").read_text(encoding="utf-8")
        )

    def _normalize(self, symptoms: List[str]) -> str:
        mapped = [SYMPTOM_ALIASES.get(s.lower().strip(), s.lower().strip()) for s in symptoms]
        return ", ".join(mapped)

    def predict(self, symptoms: List[str], top_k: int = 3) -> List[ConditionPrediction]:
        if self.model is None or self.vectorizer is None:
            raise PredictionUnavailableError("Unable to predict conditions at this time")

        try:
            text = self._normalize(symptoms)
            vec = self.vectorizer.transform([text])

            # Reject gibberish / completely unknown tokens
            if vec.nnz == 0:
                raise PredictionUnavailableError("Unable to predict conditions at this time")

            probs = self.model.predict_proba(vec)[0]
            top_indices = np.argsort(-probs)[: max(top_k, 3)]

            if float(probs[top_indices[0]]) < CONFIDENCE_THRESHOLD:
                raise PredictionUnavailableError("Unable to predict conditions at this time")

            results: List[ConditionPrediction] = []
            for idx in top_indices:
                name = str(self.model.classes_[idx])
                score = round(float(probs[idx]), 4)
                meta = self.metadata.get(name, {})
                theme_cfg = CONDITION_THEMES.get(name, DEFAULT_THEME)

                results.append(
                    ConditionPrediction(
                        condition=name,
                        confidence=score,
                        confidence_percent=max(1, round(score * 100)),
                        description=meta.get("description", "Potential matching health condition."),
                        next_step=meta.get("next_step", "Discuss these symptoms with a healthcare provider."),
                        urgency=meta.get("urgency", "Low"),
                        theme=ConditionTheme(**theme_cfg),
                    )
                )
            return results
        except PredictionUnavailableError:
            raise
        except Exception as exc:
            raise PredictionUnavailableError("Unable to predict conditions at this time") from exc


predictor = SymptomPredictor()