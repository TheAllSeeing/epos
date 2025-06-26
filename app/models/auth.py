from datetime import datetime

from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: str = Field(alias="sub")
    expiration: int = Field(alias="exp")
    role: str
