from typing import Annotated

from fastapi import APIRouter, Depends

from ...schemas.prediction import PredictionRequest, PredictionResponse
from ...services.auth_service import AuthenticatedUser
from ...services.model_service import predict_delivery
from .auth import get_current_user

router = APIRouter(tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
def create_prediction(
    request: PredictionRequest,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> PredictionResponse:
    return predict_delivery(request)
