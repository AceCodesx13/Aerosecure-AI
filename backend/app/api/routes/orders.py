from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ...schemas.orders import OrdersResponse
from ...services import access_service
from ...services.auth_service import AuthenticatedUser
from .auth import get_current_user

router = APIRouter(tags=["Orders"])


@router.get("/orders", response_model=OrdersResponse)
def list_orders(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    limit: int = Query(default=50, ge=1, le=500),
) -> OrdersResponse:
    visible = access_service.get_orders_for(
        current_user.username,
        current_user.role,
    )

    return OrdersResponse(
        user=current_user.username,
        role=current_user.role,
        visible_count=len(visible),
        returned=min(limit, len(visible)),
        orders=visible[:limit],
    )
