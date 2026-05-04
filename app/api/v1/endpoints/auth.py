"""HTTP endpoints for authentication resources."""

from fastapi import APIRouter, Depends, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth import AuthService
from fastapi import BackgroundTasks, HTTPException
from app.schemas.user import UserResponse
from app.exceptions import InvalidTokenError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def signup(
    user_in: UserCreate,
    background_tasks: BackgroundTasks,
    request: Request,
    session: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Create a new user account."""

    service = AuthService(session)
    created = await service.register_user(user_in)
    # Fetch ORM user entity to send verification in background
    user_entity = await service.repository.get_user_by_email(created.email)
    if user_entity is not None:
        background_tasks.add_task(
            service.send_verification_email, user_entity, str(request.base_url)
        )
    return created


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate a user",
)
async def login(
    user_in: UserLogin, session: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """Authenticate a user and return an access token."""

    service = AuthService(session)
    return await service.login_user(user_in)


@router.get("/verify", response_model=UserResponse, summary="Verify an email token")
async def verify_email(
    token: str, session: AsyncSession = Depends(get_db)
) -> UserResponse:
    """Verify an email confirmation token and mark the user as verified."""

    service = AuthService(session)
    return await service.verify_email(token)


@router.post("/resend-verification", summary="Resend verification email")
async def resend_verification(
    email: str,
    background_tasks: BackgroundTasks,
    request: Request,
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Resend the verification email to the provided address (if the user exists)."""

    repo = AuthService(session).repository
    user = await repo.get_user_by_email(email)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_verified:
        return {"detail": "User already verified"}

    service = AuthService(session)
    # Send email in background so request returns quickly
    background_tasks.add_task(
        service.send_verification_email, user, host=str(request.base_url)
    )
    return {"detail": "Verification email queued"}
