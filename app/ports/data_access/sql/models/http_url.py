from typing import Annotated

from pydantic import HttpUrl
from sqlalchemy import TypeDecorator, String
from sqlmodel import Field


class HttpUrlType(TypeDecorator):
    impl = String(2083)
    cache_ok = True
    python_type = HttpUrl

    def process_bind_param(self, value, dialect) -> str:
        return str(value) if value else ''

    def process_result_value(self, value, dialect) -> HttpUrl:
        return HttpUrl(url=value) if value else None

    def process_literal_param(self, value, dialect) -> str:
        return str(value) if value else ''


SqlHttpUrl = Annotated[HttpUrl, Field(sa_type=HttpUrlType)]
NullableSqlHttpUrl = Annotated[HttpUrl | None, Field(sa_type=HttpUrlType, nullable=True)]
