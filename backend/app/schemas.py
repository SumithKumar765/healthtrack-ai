import re
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator

HTML_TAG_RE = re.compile(r"<[^>]+>")


class PredictRequest(BaseModel):
    symptoms: List[str] = Field(
        default_factory=list,
        description="List of user-entered symptoms",
    )

    @field_validator("symptoms", mode="after")
    @classmethod
    def validate_and_clean_symptoms(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        seen = set()

        for raw in values:
            if not isinstance(raw, str):
                continue
            # Strip HTML tags and normalize whitespace
            item = HTML_TAG_RE.sub("", raw).strip()
            item = re.sub(r"\s+", " ", item)
            if not item:
                continue
            if len(item) > 80:
                raise ValueError("Each symptom must be 80 characters or fewer.")
            key = item.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(item)

        if not cleaned:
            raise ValueError("Please enter at least one symptom")
        if len(cleaned) > 20:
            raise ValueError("Please enter at most 20 symptoms at a time.")
        return cleaned


class ConditionTheme(BaseModel):
    key: str
    primary: str
    tint: str
    icon: str


class ConditionPrediction(BaseModel):
    condition: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    confidence_percent: int = Field(..., ge=0, le=100)
    description: str
    next_step: str
    urgency: str
    theme: ConditionTheme


class PredictResponse(BaseModel):
    symptoms: List[str]
    predictions: List[ConditionPrediction]
    low_input_hint: Optional[str] = None
    disclaimer: str = (
        "This is a demo using mock data. It is NOT medical advice. "
        "Please consult a healthcare professional."
    )


class SaveResultRequest(BaseModel):
    symptoms: List[str] = Field(..., min_length=1)
    predictions: List[ConditionPrediction] = Field(..., min_length=3)


class SavedResultItem(BaseModel):
    id: int
    created_at: str
    symptoms: List[str]
    predictions: List[ConditionPrediction]