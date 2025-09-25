from datetime import datetime
from typing import Sequence
from uuid import uuid4

from loguru import logger
from sqlalchemy import Engine
from sqlmodel import select, Session

from app.business_logic.exceptions import ResourceNotFoundException, ProcessingError
from app.ports.data_access.base.preset_tag_usage import PresetTagUsageDataAccess, PresetTagUsageData
from app.ports.data_access.sql.models.preset_tag_usage import DBPresetTagUsage


class PresetTagsUsageSqlDataAccess(PresetTagUsageDataAccess):
    def __init__(self, engine: Engine):
        self._engine = engine

    def create(self, user_id: str, tag_id: str, collection_id: str) -> PresetTagUsageData:
        logger.debug("Creating preset tag usage")
        with self._session() as session:
            db_instance = DBPresetTagUsage(user_id=user_id, tag_id=tag_id, collection_id=collection_id,
                                           id=str(uuid4()), created_at=datetime.now(), updated_at=datetime.now(),
                                           is_deleted=False)
            session.add(db_instance)
            session.commit()
            session.refresh(db_instance)
            logger.info("Created preset tag usage")
            return self._build_usage_data_from_db(db_instance)

    def search(self, user_id: str, *, tag_id: str | None = None, collection_id: str | None = None,
               include_deleted: bool = False) -> Sequence[PresetTagUsageData]:
        logger.debug("Searching preset tag usages")
        with self._session() as session:
            stmt = select(DBPresetTagUsage).where(DBPresetTagUsage.user_id == user_id)
            if tag_id:
                stmt = stmt.where(DBPresetTagUsage.tag_id == tag_id)
            if collection_id:
                stmt = stmt.where(DBPresetTagUsage.collection_id == collection_id)
            if not include_deleted:
                stmt = stmt.where(DBPresetTagUsage.is_deleted == False)
            results = session.exec(stmt).all()
            logger.info("Searched preset tag usages")
            return [self._build_usage_data_from_db(db_instance) for db_instance in results]

    def get(self, user_id: str, tag_id: str) -> PresetTagUsageData:
        with self._session() as session:
            db_instance = self._get_db_instance(session, user_id, tag_id)
        return self._build_usage_data_from_db(db_instance)

    def update(self, user_id: str, tag_id: str, collection_id: str) -> PresetTagUsageData:
        logger.debug("Updating preset tag usage")
        with self._session() as session:
            db_instance = self._get_db_instance(session, user_id, tag_id)
            db_instance.collection_id = collection_id
            db_instance.updated_at = datetime.now()
            session.commit()
            session.refresh(db_instance)
            logger.info("Updated preset tag usage")
            return self._build_usage_data_from_db(db_instance)

    def delete(self, user_id: str, tag_id: str) -> PresetTagUsageData:
        logger.debug("Deleting preset tag usage")
        with self._session() as session:
            db_instance = self._get_db_instance(session, user_id, tag_id)
            session.merge(db_instance)
            db_instance.updated_at = datetime.now()
            db_instance.is_deleted = True
            session.commit()
            session.refresh(db_instance)
            logger.info("Deleted preset tag usage")
            return self._build_usage_data_from_db(db_instance)

    @staticmethod
    def _build_usage_data_from_db(db_instance: DBPresetTagUsage) -> PresetTagUsageData:
        return PresetTagUsageData(
            id=db_instance.tag_id,
            collection_id=db_instance.collection_id,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _get_db_instance(self, session: Session, user_id: str, tag_id: str) -> DBPresetTagUsage:
        query = select(DBPresetTagUsage).where(
            DBPresetTagUsage.user_id == user_id, DBPresetTagUsage.tag_id == tag_id, DBPresetTagUsage.is_deleted == False
        )
        db_instances = session.exec(query).all()

        if not db_instances:
            raise ResourceNotFoundException(f"No linked preset tag usage found for user {user_id} and tag {tag_id}",
                                            ref=tag_id)
        if len(db_instances) > 1:
            raise ProcessingError('Encountered multiple preset tag usages for the same user and tag')

        return db_instances[0]

    def _session(self):
        return Session(self._engine)
