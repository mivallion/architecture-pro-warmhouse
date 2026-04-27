"""SQLAlchemy async repository implementation for Auth."""

import logging

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.db import HouseDB, HouseModuleDB, RefreshTokenDB, UserDB
from app.models.domain import House, HouseModule, RefreshToken, User
from app.repository.interface import AuthRepository

logger = logging.getLogger(__name__)


def _user_db_to_domain(db_user: UserDB) -> User:
    """Map ORM model to domain model."""
    return User(
        id=db_user.id,
        email=db_user.email,
        password_hash=db_user.password_hash,
        name=db_user.name,
        created_at=db_user.created_at,
    )


def _user_domain_to_db(user: User) -> UserDB:
    """Map domain model to ORM model."""
    return UserDB(
        id=user.id,
        email=user.email,
        password_hash=user.password_hash,
        name=user.name,
        created_at=user.created_at,
    )


def _house_db_to_domain(db_house: HouseDB) -> House:
    """Map ORM model to domain model."""
    return House(
        id=db_house.id,
        owner_id=db_house.owner_id,
        name=db_house.name,
        address=db_house.address,
        created_at=db_house.created_at,
    )


def _house_domain_to_db(house: House) -> HouseDB:
    """Map domain model to ORM model."""
    return HouseDB(
        id=house.id,
        owner_id=house.owner_id,
        name=house.name,
        address=house.address,
        created_at=house.created_at,
    )
def _house_module_db_to_domain(db_module: HouseModuleDB) -> HouseModule:
    """Map house module ORM model to domain model."""
    return HouseModule(
        id=db_module.id,
        house_id=db_module.house_id,
        module_type=db_module.module_type,
        is_active=db_module.is_active,
        activated_at=db_module.activated_at,
    )


class AuthRepositoryImpl(AuthRepository):
    """Async SQLAlchemy implementation of AuthRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_user_by_email(self, email: str) -> User | None:
        stmt = select(UserDB).where(UserDB.email == email)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _user_db_to_domain(row)

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        stmt = select(UserDB).where(UserDB.id == user_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _user_db_to_domain(row)

    async def create_user(self, user: User) -> User:
        db_user = _user_domain_to_db(user)
        stmt = (
            insert(UserDB)
            .values(
                id=db_user.id,
                email=db_user.email,
                password_hash=db_user.password_hash,
                name=db_user.name,
                created_at=db_user.created_at,
            )
            .returning(UserDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _user_db_to_domain(row)

    async def get_houses_by_owner(self, owner_id: UUID) -> list[House]:
        stmt = select(HouseDB).where(HouseDB.owner_id == owner_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_house_db_to_domain(row) for row in rows]

    async def create_house(self, house: House) -> House:
        db_house = _house_domain_to_db(house)
        stmt = (
            insert(HouseDB)
            .values(
                id=db_house.id,
                owner_id=db_house.owner_id,
                name=db_house.name,
                address=db_house.address,
                created_at=db_house.created_at,
            )
            .returning(HouseDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _house_db_to_domain(row)

    async def save_refresh_token(self, token: RefreshToken) -> None:
        stmt = insert(RefreshTokenDB).values(
            hash=token.hash,
            user_id=token.user_id,
            expires_at=token.expires_at,
            created_at=token.created_at,
        )
        await self._session.execute(stmt)

    async def get_refresh_token(self, hash: str) -> RefreshToken | None:
        stmt = select(RefreshTokenDB).where(RefreshTokenDB.hash == hash)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return RefreshToken(
            hash=row.hash,
            user_id=row.user_id,
            expires_at=row.expires_at,
            created_at=row.created_at,
        )

    async def delete_refresh_token(self, hash: str) -> None:
        stmt = delete(RefreshTokenDB).where(RefreshTokenDB.hash == hash)
        await self._session.execute(stmt)


    async def get_house_modules(self, house_id: UUID) -> list[HouseModule]:
        stmt = select(HouseModuleDB).where(HouseModuleDB.house_id == house_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_house_module_db_to_domain(row) for row in rows]

    async def activate_module(self, house_module: HouseModule) -> HouseModule:
        stmt = (
            insert(HouseModuleDB)
            .values(
                id=house_module.id,
                house_id=house_module.house_id,
                module_type=house_module.module_type,
                is_active=house_module.is_active,
                activated_at=house_module.activated_at,
            )
            .returning(HouseModuleDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _house_module_db_to_domain(row)

    async def get_house_module(
        self, house_id: UUID, module_type: str
    ) -> HouseModule | None:
        stmt = (
            select(HouseModuleDB)
            .where(HouseModuleDB.house_id == house_id)
            .where(HouseModuleDB.module_type == module_type)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _house_module_db_to_domain(row)
