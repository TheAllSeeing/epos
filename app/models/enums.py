from enum import Enum


class BookStatus(str, Enum):
    TO_READ = "to_read"
    READING = "reading"
    FINISHED = "finished"


class ChapterSection(str, Enum):
    FRONTMATTER = "frontmatter"
    MAINMATTER = "mainmatter"
    BACKMATTER = "backmatter"


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"