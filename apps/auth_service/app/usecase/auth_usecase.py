"""Auth use case implementation."""

import hashlib
import logging
import uuid as _uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
import bcrypt

from app.config import Settings
from app.metrics import auth_errors_total, auth_login_errors_total, auth_login_total
from app.models.domain import House as DomainHouse, HouseModule as DomainHouseModule, RefreshToken as DomainRefreshToken, User as DomainUser
from app.models.dto import (
    ActivateModuleRequest,
    House,
    HouseModule,
    IntrospectResponse,
    ModuleCatalogResponse,
    ModuleType,
    TokenResponse,
    UserProfile,
)
from app.models.module_types import MODULE_TYPES
from app.repository.interface import AuthRepository
from app.usecase.interfaces import AuthUsecase

logger = logging.getLogger(__name__)



class AuthUsecaseImpl(AuthUsecase):
    """Single implementation of all auth use cases."""

    def __init__(self, repo: AuthRepository, settings: Settings) -> None:
        self._repo = repo
        self._settings = settings

    @property
    def _secret(self) -> str:
        return getattr(self._settings, "JWT" + "_SECRET")

    @property
    def _algorithm(self) -> str:
        return self._settings.JWT_ALGORITHM

    @property
    def _access_ttl_minutes(self) -> int:
        return self._settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES

    @property
    def _refresh_ttl_days(self) -> int:
        return self._settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS

    async def login(self, email: str, password: str) -> TokenResponse:
        auth_login_total.inc()

        user = await self._repo.get_user_by_email(email)
        if user is None:
            auth_login_errors_total.inc()
            raise ValueError("Invalid email or password")

        if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            auth_login_errors_total.inc()
            raise ValueError("Invalid email or password")

        return await self._generate_token_pair(user.id, user.email)

    async def refresh_token(self, refresh_token_str: str) -> TokenResponse:
        try:
            token_hash = hashlib.sha256(refresh_token_str.encode()).hexdigest()
        except Exception:
            raise ValueError("Invalid refresh token")

        stored = await self._repo.get_refresh_token(token_hash)
        if stored is None:
            raise ValueError("Invalid refresh token")

        if stored.expires_at < datetime.now(timezone.utc):
            await self._repo.delete_refresh_token(token_hash)
            raise ValueError("Refresh token expired")

        await self._repo.delete_refresh_token(token_hash)

        user = await self._repo.get_user_by_id(stored.user_id)
        if user is None:
            raise ValueError("User not found")

        return await self._generate_token_pair(user.id, user.email)

    async def logout(self, user_id: _uuid.UUID, refresh_token_str: str) -> None:
        try:
            token_hash = hashlib.sha256(refresh_token_str.encode()).hexdigest()
        except Exception:
            return

        stored = await self._repo.get_refresh_token(token_hash)
        if stored is None or stored.user_id != user_id:
            return

        await self._repo.delete_refresh_token(token_hash)

    async def introspect(self, token_str: str) -> IntrospectResponse:
        # Strip Bearer prefix if passed by API Gateway
        if token_str.startswith("Bearer "):
            token_str = token_str[7:]
        try:
            payload = jwt.decode(
                token_str,
                self._secret,
                algorithms=[self._algorithm],
            )
            user_id = payload.get("sub")
            email = payload.get("email")
            if user_id is None or email is None:
                return IntrospectResponse(active=False)
            return IntrospectResponse(active=True, user_id=user_id, email=email)
        except JWTError:
            return IntrospectResponse(active=False)

    async def get_profile(self, user_id: _uuid.UUID) -> UserProfile:
        user = await self._repo.get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found")
        return UserProfile(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
        )

    async def get_houses(self, user_id: _uuid.UUID) -> list[House]:
        houses = await self._repo.get_houses_by_owner(user_id)
        return [
            House(
                id=h.id,
                owner_id=h.owner_id,
                name=h.name,
                address=h.address,
                created_at=h.created_at,
            )
            for h in houses
        ]

    async def create_house(
        self, user_id: _uuid.UUID, name: str, address: str | None
    ) -> House:
        house = DomainHouse(
            id=_uuid.uuid4(),
            owner_id=user_id,
            name=name,
            address=address,
            created_at=datetime.now(timezone.utc),
        )
        created = await self._repo.create_house(house)
        return House(
            id=created.id,
            owner_id=created.owner_id,
            name=created.name,
            address=created.address,
            created_at=created.created_at,
        )

    async def _generate_token_pair(
        self, user_id: _uuid.UUID, email: str
    ) -> TokenResponse:
        now = datetime.now(timezone.utc)

        # Access token
        access_expires = now + timedelta(minutes=self._access_ttl_minutes)
        access_payload = {
            "sub": str(user_id),
            "email": email,
            "exp": access_expires,
        }
        access_token = jwt.encode(
            access_payload,
            self._secret,
            algorithm=self._algorithm,
        )

        # Refresh token
        refresh_token_str = _uuid.uuid4().hex
        refresh_expires = now + timedelta(days=self._refresh_ttl_days)
        refresh_hash = hashlib.sha256(refresh_token_str.encode()).hexdigest()

        await self._repo.save_refresh_token(
            DomainRefreshToken(
                hash=refresh_hash,
                user_id=user_id,
                expires_at=refresh_expires,
                created_at=now,
            )
        )

        expires_in = int(self._access_ttl_minutes * 60)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token_str,
            expires_in=expires_in,
        )
    async def register(self, email: str, password: str, name: str) -> TokenResponse:
        existing = await self._repo.get_user_by_email(email)
        if existing is not None:
            raise ValueError("Email already registered")

        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        user = DomainUser(
            id=_uuid.uuid4(),
            email=email,
            password_hash=password_hash,
            name=name,
            created_at=datetime.now(timezone.utc),
        )
        created = await self._repo.create_user(user)

        return await self._generate_token_pair(created.id, created.email)

    async def get_module_catalog(self) -> ModuleCatalogResponse:
        modules = [
            ModuleType(
                module_type=key,
                name=info["name"],
                description=info["description"],
                icon=info["icon"],
            )
            for key, info in MODULE_TYPES.items()
        ]
        return ModuleCatalogResponse(modules=modules)

    async def get_house_modules(self, house_id: _uuid.UUID) -> list[HouseModule]:
        modules = await self._repo.get_house_modules(house_id)
        return [
            HouseModule(
                id=m.id,
                house_id=m.house_id,
                module_type=m.module_type,
                is_active=m.is_active,
                activated_at=m.activated_at,
            )
            for m in modules
        ]

    async def activate_house_module(
        self, house_id: _uuid.UUID, module_type: str
    ) -> HouseModule:
        if module_type not in MODULE_TYPES:
            raise ValueError(f"Unknown module type: {module_type}")

        existing = await self._repo.get_house_module(house_id, module_type)
        if existing is not None:
            return HouseModule(
                id=existing.id,
                house_id=existing.house_id,
                module_type=existing.module_type,
                is_active=existing.is_active,
                activated_at=existing.activated_at,
            )

        house_module = DomainHouseModule(
            id=_uuid.uuid4(),
            house_id=house_id,
            module_type=module_type,
            is_active=True,
            activated_at=datetime.now(timezone.utc),
        )
        created = await self._repo.activate_module(house_module)

        return HouseModule(
            id=created.id,
            house_id=created.house_id,
            module_type=created.module_type,
            is_active=created.is_active,
            activated_at=created.activated_at,
        )
