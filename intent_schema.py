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
        pattern=r"^h[1-8]$"
    )

    destination_host: str = Field(
        pattern=r"^h[1-8]$"
    )

    bandwidth_mbps: float | None = Field(
        default=None,
        ge=1,
        le=8
    )

    max_latency_ms: float | None = Field(
        default=None,
        gt=0
    )

    description: str | None = None
