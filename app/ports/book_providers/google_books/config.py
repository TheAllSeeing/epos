from pydantic import BaseModel


class GoogleBooksConfig(BaseModel):
    hostname: str
    api_key: str | None = None