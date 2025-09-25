import json
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import dataclass_transform

from pydantic import JsonValue
from pydantic_core import to_jsonable_python


@dataclass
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
        result = self.message
        if self.extra_info:
            result += '\n'
            result += json.dumps(self.extra_info, indent=4, default=to_jsonable_python)
        return result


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


class ForbiddenActionException(KnownException):
    pass

class BadInputException(KnownException):
    pass

class ServiceUnavailableException(KnownException):
    service_name: str
    timestamp: str = field(default_factory=datetime.now)

class ProcessingError(KnownException):
    pass
