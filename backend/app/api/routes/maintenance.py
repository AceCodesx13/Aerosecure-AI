from typing import Annotated

from fastapi import APIRouter, Depends

from ...schemas.maintenance import MaintenanceRequest, MaintenanceResponse
from ...services.auth_service import AuthenticatedUser
from ...services.maintenance_service import recommend
from .auth import get_current_user

router = APIRouter(tags=["Maintenance"])


@router.post("/maintenance/recommend", response_model=MaintenanceResponse)
def recommend_supplier(
    request: MaintenanceRequest,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> MaintenanceResponse:
    return recommend(request)
