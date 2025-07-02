from datetime import timedelta

from pydantic import BaseModel


class StackAuthConfig(BaseModel):
    hostname: str
    project_id: str
    secret_server_key: str
    requests_timeout: timedelta