"""HTTP endpoints for user resources."""

from fastapi import APIRouter, Depends, Request, status

from app.api.dependencies import get_current_user
from app.config import get_settings
from app.core.limiter import limiter
from app.models.user import User
from app.schemas.user import UserResponse

settings = get_settings()

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get the current user",
)
@limiter.limit(settings.rate_limit_default)
async def get_current_user_profile(
    request: Request,
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Return the authenticated user's profile."""

    return UserResponse.model_validate(current_user)
