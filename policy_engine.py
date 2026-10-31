
from intent_schema import NetworkIntent


def check_policy(intent: NetworkIntent) -> dict:
    """Check whether a network intent follows our basic policies."""

    # Rule 1: Source and destination must be different
    if intent.source_host == intent.destination_host:
        return {
            "allowed": False,
            "reason": "Source and destination hosts must be different."
        }

    # Rule 2: Bandwidth must not exceed 1000 Mbps
    if (
        intent.bandwidth_mbps is not None
        and intent.bandwidth_mbps > 1000
    ):
        return {
            "allowed": False,
            "reason": "Requested bandwidth exceeds 1000 Mbps."
        }

    # Rule 3: Latency must be a positive value
    if (
        intent.max_latency_ms is not None
        and intent.max_latency_ms <= 0
    ):
        return {
            "allowed": False,
            "reason": "Maximum latency must be positive."
        }

    return {
        "allowed": True,
        "reason": "Intent passed all basic policy checks."
    }
