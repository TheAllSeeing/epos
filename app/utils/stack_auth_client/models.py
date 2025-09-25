from enum import StrEnum, auto
from typing import Optional, List, Dict, Any, Literal

from pydantic import BaseModel, ConfigDict

from app.models.user import UserRole


class ServerMetadata(BaseModel):
    role: UserRole


class OAuthProvider(BaseModel):
    account_id: str
    email: str
    id: str


class StackAuthUser(BaseModel):
    requires_totp_mfa: bool
    auth_with_email: bool
    oauth_providers: List[OAuthProvider]
    is_anonymous: bool
    last_active_at_millis: int
    server_metadata: ServerMetadata | None
    client_read_only_metadata: Optional[Dict[str, Any]] = None
    client_metadata: Optional[Dict[str, Any]] = None
    passkey_auth_enabled: bool
    otp_auth_enabled: bool
    has_password: bool
    signed_up_at_millis: int
    profile_image_url: Optional[str] = None
    selected_team_id: Optional[str] = None
    selected_team: Optional[Dict[str, Any]] = None
    display_name: str
    primary_email_auth_enabled: bool
    primary_email_verified: bool
    primary_email: str
    id: str


class StackAuthUserCreationRequest(BaseModel):
    primary_email: str
    display_name: str
    server_metadata: ServerMetadata
    requires_totp_mfa: bool = False
    auth_with_email: bool = False
    oauth_providers: List[str]
    is_anonymous: bool = False
    client_read_only_metadata: Optional[Dict[str, Any]] = None
    client_metadata: Dict[str, Any] | None = None
    passkey_auth_enabled: bool = False
    otp_auth_enabled: bool = False
    has_password: bool = False
    signed_up_at_millis: int
    profile_image_url: str | None = None
    selected_team_id: str | None = None
    selected_team: Dict[str, Any] | None = None
    primary_email_auth_enabled: bool = False
    primary_email_verified: bool = False


class StackAuthUserUpdateRequest(BaseModel):
    primary_email: str | None = None
    display_name: str | None = None
    requires_totp_mfa: bool = False
    auth_with_email: bool = False
    oauth_providers: list[str]
    is_anonymous: bool = False
    server_metadata: ServerMetadata | None
    client_read_only_metadata: dict[str, Any] | None = None
    client_metadata: dict[str, Any] | None = None
    passkey_auth_enabled: bool = False
    otp_auth_enabled: bool = False
    has_password: bool = False
    signed_up_at_millis: int
    profile_image_url: str | None = None
    selected_team_id: str | None = None
    selected_team: dict[str, Any] | None = None
    primary_email_auth_enabled: bool = False
    primary_email_verified: bool = False


class StackAuthUserDeletionResponse(BaseModel):
    success: Literal[True] = True


class StackAuthPaginationData(BaseModel):
    next_cursor: str | None = None


class StackAuthPaginatedResponse[TItem](BaseModel):
    is_paginated: bool
    pagination: StackAuthPaginationData
    items: list[TItem]


class AuthenticationAccessType(StrEnum):
    SERVER = auto()
    CLIENT = auto()
    ADMIN = auto()


class StackAuthRequestHeaders(BaseModel):
    access_type: AuthenticationAccessType
    project_id: str
    secret_server_key: str

    model_config = ConfigDict(alias_generator=lambda s: 'x-stack-' + s.replace('_', '-'), populate_by_name=True)


class StackAuthAuthenticationHeaders(StackAuthRequestHeaders):
    access_token: str
