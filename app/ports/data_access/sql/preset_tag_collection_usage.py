from datetime import datetime
from typing import Sequence
from uuid import uuid4

from loguru import logger
from sqlalchemy import Engine
from sqlmodel import select, Session

from app.business_logic.exceptions import ResourceNotFoundException, ProcessingError
from app.ports.data_access.base.preset_tag_collection_usage import PresetTagCollectionsUsageDataAccess, \
    PresetTagCollectionUsageData
from app.ports.data_access.sql.models.preset_tag_collection_usage import DBPresetTagCollectionUsage


class PresetTagCollectionsUsageSqlDataAccess(PresetTagCollectionsUsageDataAccess):
    def __init__(self, engine: Engine):
        self._engine = engine

    def create(self, user_id: str, collection_id: str, color: str) -> PresetTagCollectionUsageData:
        logger.debug("Creating preset tag usage")
        with self._session() as session:
            db_instance = DBPresetTagCollectionUsage(user_id=user_id, collection_id=collection_id, color=str(color),
                                                     id=str(uuid4()), created_at=datetime.now(), updated_at=datetime.now(),
                                                     is_deleted=False)
            session.add(db_instance)
            session.commit()
            session.refresh(db_instance)
            logger.info("Created preset tag usage")
            return self._build_usage_data_from_db(db_instance)

    def search(self, user_id: str, collection_id: str | None = None, color: str | None = None,
               include_deleted: bool = False) -> Sequence[PresetTagCollectionUsageData]:
        logger.debug("Searching preset tag usages")
        with self._session() as session:
            stmt = select(DBPresetTagCollectionUsage).where(DBPresetTagCollectionUsage.user_id == user_id)
            if collection_id:
                stmt = stmt.where(DBPresetTagCollectionUsage.collection_id == collection_id)
            if color:
                stmt = stmt.where(DBPresetTagCollectionUsage.color == color)
            if not include_deleted:
                stmt = stmt.where(DBPresetTagCollectionUsage.is_deleted == False)
            results = session.exec(stmt).all()
            logger.info("Searched preset tag usages")
            return [self._build_usage_data_from_db(db_usage) for db_usage in results]

    def get(self, user_id: str, tag_id: str) -> PresetTagCollectionUsageData:
        with self._session() as session:
            db_instance = self._get_db_instance(user_id, tag_id, session=session)
        return self._build_usage_data_from_db(db_instance)

    def update(self, user_id: str, collection_id: str, color: str) -> PresetTagCollectionUsageData:
        logger.debug("Updating preset tag usage")
        with self._session() as session:
            db_instance = self._get_db_instance(user_id, collection_id, session=session)
            db_instance.color = color
            session.commit()
            session.refresh(db_instance)
            logger.info("Updated preset tag usage")
            return self._build_usage_data_from_db(db_instance)

    def delete(self, user_id: str, collection_id: str) -> PresetTagCollectionUsageData:
        logger.debug("Deleting preset tag usage")
        with self._session() as session:
            db_instance = self._get_db_instance(user_id, collection_id, session=session)
            db_instance.is_deleted = True
            session.commit()
            session.refresh(db_instance)
            return self._build_usage_data_from_db(db_instance)


    @staticmethod
    def _build_usage_data_from_db(db_instance: DBPresetTagCollectionUsage) -> PresetTagCollectionUsageData:
        return PresetTagCollectionUsageData(
            id=db_instance.collection_id,
            color=db_instance.color,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    @staticmethod
    def _get_db_instance(user_id: str, collection_id: str, *, session: Session) -> DBPresetTagCollectionUsage:
        query = select(DBPresetTagCollectionUsage).where(
            DBPresetTagCollectionUsage.user_id == user_id, DBPresetTagCollectionUsage.collection_id == collection_id
        )
        db_instances = session.exec(query).all()

        if not db_instances:
            raise ResourceNotFoundException(
                f"No linked preset tag usage found for user {user_id} and collection {collection_id}",
                ref=collection_id
            )
        if len(db_instances) > 1:
            raise ProcessingError('Encountered multiple preset tag usages for the same user and collection')

        return db_instances[0]

    def _session(self):
        return Session(self._engine)
