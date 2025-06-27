from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, ConfigDict


class MetricType(str, Enum):
    """Type of metric being recorded."""
    REQUEST = "request"
    RESPONSE = "response"


class Metric(BaseModel):
    """Model representing a metric to be published."""
    type: MetricType
    detail: str

    model_config = ConfigDict(extra='allow')