import pytest

from app.ml.predictor import PredictionUnavailableError, SymptomPredictor


@pytest.fixture(scope="module")
def loaded_predictor() -> SymptomPredictor:
    p = SymptomPredictor()
    p.load()
    return p


def test_predictor_returns_at_least_three_sorted_conditions(loaded_predictor):
    results = loaded_predictor.predict(["fever", "chills", "body aches"])

    assert len(results) >= 3
    confidences = [r.confidence for r in results]
    assert confidences == sorted(confidences, reverse=True)
    for item in results:
        assert 0.0 <= item.confidence <= 1.0
        assert 1 <= item.confidence_percent <= 100
        assert item.condition
        assert item.description
        assert item.theme.primary.startswith("#")


def test_predictor_alias_mapping_matches_expected_condition(loaded_predictor):
    # "painful urination" maps to "burning urination" via SYMPTOM_ALIASES
    results = loaded_predictor.predict(["painful urination", "frequent urination"])

    assert results[0].condition == "Urinary Tract Infection"
    assert len(results) >= 3


def test_predictor_rejects_unrecognized_gibberish(loaded_predictor):
    with pytest.raises(PredictionUnavailableError) as exc_info:
        loaded_predictor.predict(["asdfghjkl", "zzzzqqqq"])

    assert str(exc_info.value) == "Unable to predict conditions at this time"


def test_unloaded_predictor_raises_graceful_error():
    unloaded = SymptomPredictor()
    with pytest.raises(PredictionUnavailableError) as exc_info:
        unloaded.predict(["fever"])

    assert str(exc_info.value) == "Unable to predict conditions at this time"