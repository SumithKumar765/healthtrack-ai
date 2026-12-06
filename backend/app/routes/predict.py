from typing import List
from fastapi import APIRouter, HTTPException, status

from app.database import delete_result, list_results, save_result
from app.ml.predictor import PredictionUnavailableError, predictor
from app.schemas import (
    PredictRequest,
    PredictResponse,
    SavedResultItem,
    SaveResultRequest,
)

router = APIRouter(prefix="/api", tags=["HealthTrack"])


@router.get("/symptoms", response_model=List[str])
def get_symptoms() -> List[str]:
    return predictor.symptoms_catalog


@router.post("/predict", response_model=PredictResponse)
def predict_conditions(payload: PredictRequest) -> PredictResponse:
    try:
        predictions = predictor.predict(payload.symptoms, top_k=3)
    except PredictionUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    hint = (
        "Tip: Adding 2 or more symptoms improves prediction accuracy."
        if len(payload.symptoms) == 1
        else None
    )
    return PredictResponse(
        symptoms=payload.symptoms,
        predictions=predictions,
        low_input_hint=hint,
    )


@router.post(
    "/results",
    response_model=SavedResultItem,
    status_code=status.HTTP_201_CREATED,
)
def create_saved_result(payload: SaveResultRequest) -> SavedResultItem:
    return save_result(payload.symptoms, payload.predictions)


@router.get("/results", response_model=List[SavedResultItem])
def get_saved_results() -> List[SavedResultItem]:
    return list_results()


@router.delete("/results/{result_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_saved_result(result_id: int) -> None:
    deleted = delete_result(result_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved result not found.",
        )