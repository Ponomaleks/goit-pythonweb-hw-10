"""Business logic for authentication operations."""

from datetime import UTC, datetime, timedelta

from jose import jwt
from jose.exceptions import JWTError
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.repositories.user import UserRepository
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.mailer import send_verification_email as send_verification_email_async

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Return a secure hash for a raw password."""

    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Compare a raw password with a stored hash."""

    return pwd_context.verify(password, hashed_password)


def create_access_token(subject: str) -> str:
    """Create a signed JWT access token for the given subject."""

    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )


def create_email_verification_token(subject: str) -> str:
    """Create a time-limited token used for email verification."""

    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(
        hours=settings.email_verification_token_expire_hours
    )
    payload = {"sub": subject, "exp": expire, "type": "email_verification"}
    return jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )


def decode_email_verification_token(token: str) -> str:
    """Decode and validate an email verification token, returning the subject."""

    settings = get_settings()
    payload = jwt.decode(
        token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
    )
    if payload.get("type") != "email_verification":
        raise InvalidCredentialsError("Invalid verification token")
    subject = payload.get("sub")
    if not subject or not isinstance(subject, str):
        raise InvalidCredentialsError("Invalid verification token")
    return subject


def decode_access_token(token: str) -> str:
    """Decode and validate a JWT access token, returning the subject."""

    settings = get_settings()
    payload = jwt.decode(
        token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
    )
    subject = payload.get("sub")
    if not subject or not isinstance(subject, str):
        raise InvalidCredentialsError("Invalid access token")
    return subject


class AuthService:
    """Business logic for user registration and authentication."""

    def __init__(self, session: AsyncSession) -> None:
        self.repository = UserRepository(session)
        self.session = session

    async def _commit_and_refresh(self, user) -> None:
        try:
            await self.session.commit()
            await self.session.refresh(user)
        except IntegrityError as exc:
            await self.session.rollback()
            raise UserAlreadyExistsError("User with this email already exists") from exc

    async def _ensure_email_is_available(self, email: str) -> None:
        existing_user = await self.repository.get_user_by_email(email)
        if existing_user:
            raise UserAlreadyExistsError("User with this email already exists")

    async def register_user(self, user_in: UserCreate) -> UserResponse:
        """Create a new user with a hashed password."""

        try:
            await self._ensure_email_is_available(user_in.email)
            user = await self.repository.create_user(
                email=user_in.email,
                hashed_password=hash_password(user_in.password),
            )
            await self._commit_and_refresh(user)
        except IntegrityError as exc:
            await self.session.rollback()
            raise UserAlreadyExistsError("User with this email already exists") from exc
        return UserResponse.model_validate(user)

    async def send_verification_email(self, user, host: str) -> None:
        """Generate a verification token and send it to the user's email using fastapi-mail."""

        token = create_email_verification_token(str(user.id))
        settings = get_settings()
        verify_path = f"{settings.api_v1_prefix}/auth/verify?token={token}"
        link = f"{host}{verify_path}"

        template_data = {"link": link, "app_name": settings.app_name}
        await send_verification_email_async(
            user.email, "Verify your email", template_data
        )

    async def verify_email(self, token: str) -> UserResponse:
        """Verify the email using the provided token and mark the user verified."""

        try:
            subject = decode_email_verification_token(token)
        except JWTError:
            raise InvalidCredentialsError("Invalid or expired verification token")

        try:
            user_id = int(subject)
        except (ValueError, TypeError):
            raise InvalidCredentialsError("Invalid user ID in verification token")

        user = await self.repository.get_user_by_id(user_id)
        if user is None:
            raise UserNotFoundError()

        # Skip commit if already verified
        if user.is_verified:
            return UserResponse.model_validate(user)

        user.is_verified = True
        await self._commit_and_refresh(user)
        return UserResponse.model_validate(user)

    async def login_user(self, user_in: UserLogin) -> TokenResponse:
        """Validate user credentials and return an access token."""

        user = await self.repository.get_user_by_email(user_in.email)
        if user is None or not verify_password(user_in.password, user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")

        access_token = create_access_token(subject=user.email)
        return TokenResponse(access_token=access_token)
