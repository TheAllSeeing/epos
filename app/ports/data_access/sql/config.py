from pydantic import BaseModel


class SqlConfig(BaseModel):
    connection_string: str