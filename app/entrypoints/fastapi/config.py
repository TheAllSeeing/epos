from pydantic import BaseModel


class ServerConfig(BaseModel):
    title: str
    host: str
    port: int