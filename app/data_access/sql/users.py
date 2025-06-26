from contextlib import contextmanager
from typing import Optional, Sequence, Generator

from sqlalchemy.engine import Engine
from sqlmodel import select, Session

from app.data_access.base.users import UsersDataAccess
from app.data_access.sql.models.user import DBUser
from app.models.user import UserResource


class UsersSQLDataAccess(UsersDataAccess):
    """SQL implementation of the users data access."""

    def __init__(self, engine: Engine):
        self._engine = engine
        from sqlalchemy.orm import sessionmaker
        self._session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def create(self, instance: UserResource, hashed_password: str = "") -> UserResource:
        """Create a new user."""
        db_user = DBUser(
            id=instance.id,
            username=instance.username,
            email=instance.email,
            hashed_password=hashed_password,
            role=instance.role,
            is_active=instance.is_active,
            created_at=instance.created_at,
            updated_at=instance.updated_at
        )

        with self._session() as session:
            session.add(db_user)
            session.commit()
            session.refresh(db_user)
            return self._build_resource_from_db(db_user)

    def update(self, id_: str, updated_instance: UserResource, hashed_password: str = None) -> UserResource:
        """Update an existing user."""
        with self._session() as session:
            db_user = session.get(DBUser, id_)
            if not db_user:
                from app.business_logic.exceptions import ResourceNotFoundException
                raise ResourceNotFoundException("User not found", ref=id_)

            db_user.username = updated_instance.username
            db_user.email = updated_instance.email
            db_user.role = updated_instance.role
            db_user.is_active = updated_instance.is_active
            db_user.updated_at = updated_instance.updated_at

            if hashed_password is not None:
                db_user.hashed_password = hashed_password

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
            result = session.execute(statement).first()[0]
            if not result:
                return None
            return self._build_resource_from_db(result), result.hashed_password

    def get_by_email(self, email: str) -> Optional[UserResource]:
        """Get a user by email."""
        with self._session() as session:
            statement = select(DBUser).where(DBUser.email == email)
            result = session.execute(statement).first()[0]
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

    def search(self, *, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        with self._session() as session:
            statement = select(DBUser)
            if not include_deleted:
                statement = statement.where(DBUser.is_active == True)
            results = session.execute(statement).all()
            return [self._build_resource_from_db(db_user) for db_user in results]

    @contextmanager
    def _session(self) -> Generator[Session, None, None]:
        session = Session(self._engine)
        try:
            yield session
        finally:
            session.close()

    def _build_resource_from_db(self, db_user: DBUser) -> UserResource:
        """Convert a DB user to a user resource."""
        return UserResource(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            role=db_user.role,
            is_active=db_user.is_active,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at
        )
