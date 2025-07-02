import json
from dataclasses import dataclass, asdict, Field, field
from datetime import datetime
from typing import dataclass_transform

from pydantic import JsonValue


@dataclass(kw_only=True)
@dataclass_transform()
class KnownException(Exception):
    message: str

    @property
    def extra_info(self):
        dump = asdict(self)
        dump.pop('message')
        return dump

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        dataclass(kw_only=True)(cls)

    def __str__(self):
        return self.message + '\n' + json.dumps(self.extra_info, indent=4)


class ResourceNotFoundException(KnownException):
    ref: str


class ConflictException(KnownException):
    conflict_field: str
    conflict_value: JsonValue

class AuthenticationException(KnownException):
    pass

class UnauthorizedAccessException(KnownException):
    current_user: str
    target_user: str | None = None

class BadInputException(KnownException):
    pass

class ServiceUnavailableException(KnownException):
    service_name: str
    timestamp: str = field(default_factory=datetime.now)

class ProcessingError(KnownException):
    pass
