from typing import Sequence
from uuid import uuid4

from sqlalchemy.engine import Engine
from sqlmodel import select, delete

from app.business_logic.exceptions import ConflictException
from app.models.book import BookResource, BookStatus
from app.models.chapter import ChapterResource, ChapterSection
from app.ports.data_access.base.books import BooksDataAccess
from app.ports.data_access.sql.models.book import DBBook, DBBookTagLink, DBBookAuthorsLink
from app.ports.data_access.sql.models.chapter import DBChapter
from app.ports.data_access.sql.user_core import SqlDataAccessUserCore


class BooksSqlDataAccess(SqlDataAccessUserCore[BookResource, DBBook], BooksDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBBook, engine)

    def search(
            self,
            user_id: str,
            *,
            include_deleted: bool = False,
            title: str | None = None,
            status: BookStatus | None = None,
            tag: str | None = None,
            author: str | None = None,
    ) -> Sequence[BookResource]:
        with self._session() as session:
            stmt = select(DBBook).where(DBBook.user_id == user_id)
            if title is not None:
                stmt = stmt.where(DBBook.title.ilike(f"%{title}%"))
            if status is not None:
                stmt = stmt.where(DBBook.status == status)
            if not include_deleted:
                stmt = stmt.where(DBBook.is_deleted.is_(False))

            # Filter by tag if provided
            if tag is not None:
                from app.ports.data_access.sql.models.book import DBBookTagLink
                from app.ports.data_access.sql.models.tag import DBTag
                stmt = (stmt
                       .join(DBBookTagLink, DBBook.id == DBBookTagLink.book_id)
                       .join(DBTag, DBBookTagLink.tag_id == DBTag.id)
                       .where(DBTag.id == tag))

            # Filter by author if provided
            if author is not None:
                from app.ports.data_access.sql.models.book import DBBookAuthorsLink
                from app.ports.data_access.sql.models.author import DBAuthor
                stmt = (stmt
                       .join(DBBookAuthorsLink, DBBook.id == DBBookAuthorsLink.book_id)
                       .join(DBAuthor, DBBookAuthorsLink.author_id == DBAuthor.id)
                       .where(DBAuthor.id == author))

            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def get_chapters(self, user_id: str, book_id: str, include_deleted: bool = False, section: ChapterSection = None) -> \
    Sequence[ChapterResource]:
        self.get(user_id, book_id)  # Ensure the book exists for the user
        query = select(DBChapter).where(DBChapter.book_id == book_id)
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
            chapter_id: str,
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

    def update_chapters(
        self,
        user_id: str,
        book_id: str,
        chapters: Sequence[ChapterResource]
    ) -> Sequence[ChapterResource]:
        with self._session() as session:
            session.exec(
                delete(DBChapter)
                .where(DBChapter.book_id == book_id)
            )

            db_chapters = [
                DBChapter(
                    id=str(uuid4()),
                    book_id=book_id,
                    title=chapter.title,
                    end_page=chapter.end_page,
                    section=chapter.section,
                )
                for chapter in chapters
            ]
            session.add_all(db_chapters)
            session.commit()

            # Return the created chapters
            created_chapters = session.exec(
                select(DBChapter)
                .where(DBChapter.book_id == book_id)
            ).all()

            return [
                ChapterResource(
                    title=ch.title,
                    end_page=ch.end_page,
                    section=ch.section,
                )
                for ch in created_chapters
            ]

    @staticmethod
    def _build_chapter_resource_from_db(db_chapter: DBChapter) -> ChapterResource:
        return ChapterResource(title=db_chapter.title, section=db_chapter.section, end_page=db_chapter.end_page)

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
            authors=[author_link.author_id for author_link in db_instance.authors],
            description=db_instance.description,
            page_count=db_instance.page_count,
            current_page=db_instance.current_page,
            isbn=db_instance.isbn,
            publish_date=db_instance.publish_date,
            edition_date=db_instance.edition_date,
            tags=[tag_link.tag_id for tag_link in db_instance.tags],
            backmatter_roman=db_instance.backmatter_roman,
            rereading_page=db_instance.rereading_page,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _build_db_instance_from_resource(self, user_id: str, resource: BookResource) -> DBBook:


        db_book = DBBook(
            id=resource.id_,
            user_id=user_id,
            title=resource.title,
            cover_url=resource.cover_url,
            status=resource.status,
            authors=[],
            description=resource.description,
            page_count=resource.page_count,
            current_page=resource.current_page,
            isbn=resource.isbn,
            publish_date=resource.publish_date,
            edition_date=resource.edition_date,
            tags=[],
            backmatter_roman=resource.backmatter_roman,
            rereading_page=resource.rereading_page,
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted
        )

        with self._session() as session:

            session.merge(db_book)

            existing_authors = session.exec(select(DBBookAuthorsLink).where(DBBookTagLink.book_id == resource.id_)).all()
            existing_tag_links = session.exec(select(DBBookTagLink).where(DBBookTagLink.book_id == resource.id_)).all()

            existing_tag_ids = [link.tag_id for link in existing_tag_links]
            tag_links_to_keep = [link for link in existing_tag_links if link.tag_id in resource.tags]
            new_tags = [tag_id for tag_id in resource.tags if tag_id not in existing_tag_ids]
            new_tag_links = [DBBookTagLink(book=db_book, book_id=resource.id_, tag_id=tag_id) for tag_id in new_tags]

            existing_author_ids = [link.author_id for link in existing_authors]
            author_links_to_keep = [link for link in existing_authors if link.author_id in resource.authors]
            new_authors = [author_id for author_id in resource.authors if author_id not in existing_author_ids]
            new_author_links = [DBBookAuthorsLink(book=db_book, book_id=resource.id_, author_id=author_id) for author_id in new_authors]

            db_book.authors = author_links_to_keep + new_author_links
            db_book.tags = tag_links_to_keep + new_tag_links

            return db_book
