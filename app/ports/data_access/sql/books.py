from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select

from app.ports.data_access.sql._core import SQLDataAccessCore
from app.ports.data_access.sql.models.book import DBBook
from app.ports.data_access.base.books import BooksDataAccess
from app.business_logic.exceptions import ConflictException
from app.ports.data_access.sql.models.chapter import DBChapter
from app.models.book import BookResource, BookStatus
from app.models.chapter import ChapterResource, ChapterSection


class BooksSQLDataAccess(SQLDataAccessCore[BookResource, DBBook], BooksDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBBook, engine)

    def search(
            self,
            user_id: str,
            *,
            include_deleted: bool = False,
            title: str | None = None,
            status: BookStatus | None = None,
    ) -> Sequence[BookResource]:
        with self._session() as session:
            stmt = select(DBBook).where(DBBook.user_id == user_id)
            if title is not None:
                stmt = stmt.where(DBBook.title.ilike(f"%{title}%"))
            if status is not None:
                stmt = stmt.where(DBBook.status == status)
            if not include_deleted:
                stmt = stmt.where(DBBook.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def get_chapters(self, user_id: str, book_id: str, include_deleted: bool = False, section: ChapterSection = None) -> \
    Sequence[ChapterResource]:
        self.get(user_id, book_id)  # Ensure the book exists for the user
        query = select(DBChapter).where(DBChapter.book_id == book_id)
        if not include_deleted:
            query = query.where(DBChapter.is_deleted.is_(False))
        if section is not None:
            query = query.where(DBChapter.section == section)
        with self._session() as session:
            db_chapters = session.exec(query).all()
        return [self._build_chapter_resource_from_db(db_chapter)
                for db_chapter in db_chapters]

    def add_chapter(self,
                    user_id: str,
                    book_id: str,
                    chapter: ChapterResource) -> ChapterResource:
        self.get(user_id, book_id)  # Ensure the book exists for the user
        with self._session() as session:
            db_chapter = self._build_db_chapter_from_resource(user_id, book_id, chapter)
            session.add(db_chapter)
            if db_chapter not in session.new:
                raise ConflictException('Resource already exists.', conflict_field='id', conflict_value=db_chapter.id)
            session.commit()
            return self._build_chapter_resource_from_db(db_chapter)

    def remove_chapter(
            self,
            user_id: str,
            book_id: str,
            chapter_id: int,
    ) -> ChapterResource:
        self.get(user_id, book_id)  # Ensure the book exists for the user
        query = select(DBChapter).where(DBChapter.book_id == book_id, DBChapter.id == chapter_id,
                                        DBChapter.is_deleted == False)
        with self._session() as session:
            db_chapter = session.exec(query).first()
            db_chapter.is_deleted = True
            session.merge(db_chapter)
            session.commit()
            session.refresh(db_chapter)
            return self._build_chapter_resource_from_db(db_chapter)

    @staticmethod
    def _build_chapter_resource_from_db(db_chapter: DBChapter) -> ChapterResource:
        return ChapterResource(id=db_chapter.id, title=db_chapter.title, section=db_chapter.section,
                               end_page=db_chapter.end_page, is_deleted=db_chapter.is_deleted,
                               created_at=db_chapter.created_at, updated_at=db_chapter.updated_at)

    @staticmethod
    def _build_db_chapter_from_resource(user_id: str, book_id: str, chapter: ChapterResource) -> DBChapter:
        return DBChapter(
            id=chapter.id_,
            book_id=book_id,
            user_id=user_id,
            title=chapter.title,
            section=chapter.section,
            end_page=chapter.end_page,
            created_at=chapter.created_at,
            updated_at=chapter.updated_at,
            is_deleted=chapter.is_deleted
        )

    def _build_resource_from_db(self, db_instance: DBBook) -> BookResource:
        return BookResource(
            id=db_instance.id,
            title=db_instance.title,
            cover_url=db_instance.cover_url,
            status=db_instance.status,
            authors=[author.id for author in db_instance.authors],
            description=db_instance.description,
            page_count=db_instance.page_count,
            current_page=db_instance.current_page,
            isbn=db_instance.isbn,
            publish_date=db_instance.publish_date,
            edition_date=db_instance.edition_date,
            tags=[tag.id for tag in db_instance.tags],
            backmatter_roman=db_instance.backmatter_roman,
            rereading_page=db_instance.rereading_page,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _build_db_instance_from_resource(self, user_id: str, resource: BookResource) -> DBBook:
        return DBBook(
            id=resource.id_,
            user_id=user_id,
            title=resource.title,
            cover_url=resource.cover_url,
            status=resource.status,
            authors=resource.authors,
            description=resource.description,
            page_count=resource.page_count,
            current_page=resource.current_page,
            isbn=resource.isbn,
            publish_date=resource.publish_date,
            edition_date=resource.edition_date,
            tags=resource.tags,
            backmatter_roman=resource.backmatter_roman,
            rereading_page=resource.rereading_page,
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted
        )
