from contextlib import contextmanager
from typing import Optional, Sequence, Generator

from loguru import logger
from passlib.context import CryptContext
from pydantic import EmailStr
from sqlalchemy.engine import Engine
from sqlmodel import select, Session

from app.data_access.base.users import UsersDataAccess
from app.data_access.sql.models.user import DBUser
from app.models.user import UserResource, UserCreationRequest, UserUpdateRequest


class UsersSQLDataAccess(UsersDataAccess):
    """SQL implementation of the users data access."""

    def __init__(self, engine: Engine, crypt_context: CryptContext):
        self._engine = engine
        self._crypt_context = crypt_context

    def create(self, creation_request: UserCreationRequest) -> UserResource:
        """Create a new user."""
        db_user = DBUser(
            id=creation_request.id,
            username=creation_request.username,
            email=creation_request.email,
            hashed_password=self._hash_password(creation_request.password),
            role=creation_request.role,
            is_active=creation_request.is_active,
            created_at=creation_request.created_at,
            updated_at=creation_request.updated_at
        )

        with self._session() as session:
            session.add(db_user)
            session.commit()
            session.refresh(db_user)
            return self._build_resource_from_db(db_user)

    def update(self, id_: str, user_update_request: UserUpdateRequest) -> UserResource:
        """Update an existing user."""
        with self._session() as session:
            db_user = session.get(DBUser, id_)
            if not db_user:
                from app.business_logic.exceptions import ResourceNotFoundException
                raise ResourceNotFoundException("User not found", ref=id_)

            db_user.username = user_update_request.username
            db_user.email = user_update_request.email
            db_user.role = user_update_request.role
            db_user.is_active = user_update_request.is_active
            db_user.updated_at = user_update_request.updated_at
            db_user.hashed_password = self._hash_password(user_update_request.password)

            session.add(db_user)
            session.commit()
            session.refresh(db_user)
            return self._build_resource_from_db(db_user)

    def get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        with self._session() as session:
            db_user = session.get(DBUser, id_)
            if not db_user:
                from app.business_logic.exceptions import ResourceNotFoundException
                raise ResourceNotFoundException("User not found", ref=id_)
            return self._build_resource_from_db(db_user)

    def get_by_username(self, username: str) -> Optional[tuple[UserResource, str]]:
        """Get a user by username and return the user resource and hashed password."""
        with self._session() as session:
            statement = select(DBUser).where(DBUser.username == username)
            result = session.exec(statement).first()
            if not result:
                return None
            return self._build_resource_from_db(result), result.hashed_password

    def get_by_email(self, email: str) -> Optional[UserResource]:
        """Get a user by email."""
        with self._session() as session:
            statement = select(DBUser).where(DBUser.email == email)
            result = session.exec(statement).first()
            if not result:
                return None
            return self._build_resource_from_db(result)

    def delete(self, id_: str) -> UserResource:
        """Delete a user."""
        with self._session() as session:
            db_user = session.get(DBUser, id_)
            if not db_user:
                from app.business_logic.exceptions import ResourceNotFoundException
                raise ResourceNotFoundException("User not found", ref=id_)

            # Soft delete
            db_user.is_active = False
            session.add(db_user)
            session.commit()
            session.refresh(db_user)
            return self._build_resource_from_db(db_user)

    def search(self, *, username: str = None, email: EmailStr = None, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        with self._session() as session:
            statement = select(DBUser)
            if username:
                statement = statement.where(DBUser.username == username)
            if email:
                statement = statement.where(DBUser.email == email)
            if not include_deleted:
                statement = statement.where(DBUser.is_active == True)
            results = session.exec(statement).all()
            return [self._build_resource_from_db(db_user) for db_user in results]

    @contextmanager
    def _session(self) -> Generator[Session, None, None]:
        session = Session(self._engine)
        try:
            yield session
        finally:
            session.close()

    @staticmethod
    def _build_resource_from_db(db_user: DBUser) -> UserResource:
        """Convert a DB user to a user resource."""
        return UserResource(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            role=db_user.role,
            hashed_password=db_user.hashed_password,
            is_active=db_user.is_active,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at
        )

    def _hash_password(self, password: str) -> str:
        """Hash a password."""
        logger.debug("Hashing password")
        hashed = self._crypt_context.hash(password)
        logger.debug("Password hashed successfully")
        return hashed
