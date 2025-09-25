

from abc import abstractmethod, ABC
from contextlib import contextmanager

from loguru import logger
from sqlalchemy import Select
from sqlalchemy.engine import Engine
from sqlmodel import select, Session

from app.business_logic.exceptions import ResourceNotFoundException, ConflictException
from app.models.base_resource import BaseResource
from app.ports.data_access.base.global_crud import GlobalCrudDataAccess
from app.ports.data_access.sql.models.base_resource import DBBaseResource


class SqlDataAccessGlobalCore[TResource: BaseResource, TDBResource: DBBaseResource](GlobalCrudDataAccess[TResource], ABC):
    """Shared CRUD implementation for SQLModel resources."""

    def __init__(self, model: type[TDBResource], engine: Engine):
        self._model = model
        self._engine = engine

    def create(self, instance: TResource) -> TResource:
        logger.debug(f"Creating resource of type {self._model.__name__}", resource_type=self._model.__name__)
        db_instance = self._build_db_instance_from_resource(instance)
        with self._session() as session:
            session.add(db_instance)

            if db_instance not in session.new:
                raise ConflictException('Resource already exists.', conflict_field='id', conflict_value=db_instance.id)

            session.commit()
            session.refresh(db_instance)
            logger.info(f"Created resource of type {self._model.__name__}", resource_id=db_instance.id, resource_type=self._model.__name__)
            return self._build_resource_from_db(db_instance)

    def update(self, id_, updated_instance: TResource) -> TResource | None:
        logger.debug(f"Updating resource of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
        with self._session() as session:
            db_value = self._build_db_instance_from_resource(updated_instance)
            updated_db_instance = session.merge(db_value)
            if updated_db_instance in session.new:
                raise ResourceNotFoundException('Tried to update a non-existing resource.', ref=id_)
            session.commit()
            session.refresh(updated_db_instance)
            logger.info(f"Updated resource of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
            return self._build_resource_from_db(updated_db_instance)

    def get(self, id_: str) -> TResource:
        logger.debug(f"Getting resource of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
        with self._session() as session:
            query = self._build_id_query(id_)
            result = session.exec(query).first()
            if result is None:
                raise ResourceNotFoundException('Resource not found.', ref=id_)

            logger.info(f"Retrieved resource of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
            return self._build_resource_from_db(result)

    def delete(self, id_: str) -> TResource:
        logger.debug(f"Deleting resource of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
        with self._session() as session:
            obj = session.exec(self._build_id_query(id_)).first()
            obj.is_deleted = True
            session.commit()
            logger.info(f"Marked resource as deleted of type {self._model.__name__}", resource_id=id_, resource_type=self._model.__name__)
            return self._build_resource_from_db(obj)

    def _build_id_query(self, id_: str) -> Select[TDBResource]:
        return (select(self._model)
                .where(self._model.id == id_)
                .where(self._model.is_deleted.is_(False)))

    @contextmanager
    def _session(self):
        logger.debug(f"Creating database session for {self._model.__name__}")
        session = Session(self._engine)
        try:
            yield session
        finally:
            logger.debug(f"Closing database session for {self._model.__name__}")
            session.close()


    @abstractmethod
    def _build_resource_from_db(self, db_instance: TDBResource) -> TResource:
        pass

    @abstractmethod
    def _build_db_instance_from_resource(self, resource: TResource) -> TDBResource:
        pass
