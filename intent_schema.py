
from typing import Literal

from pydantic import BaseModel, Field


# The five types of network requests our system supports
IntentType = Literal[
    "connectivity",
    "isolation",
    "bandwidth_guarantee",
    "latency",
    "resilience",
]


class NetworkIntent(BaseModel):
    """Validate a user's network request."""

    intent_type: IntentType

    source_host: str = Field(
        min_length=1,
        pattern=r".*\S.*"
    )

    destination_host: str = Field(
        min_length=1,
        pattern=r".*\S.*"
    )

    bandwidth_mbps: float | None = Field(
        default=None,
        gt=0
    )

    max_latency_ms: float | None = Field(
        default=None,
        gt=0
    )

    description: str | None = None
