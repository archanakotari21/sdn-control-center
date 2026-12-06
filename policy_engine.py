
from intent_schema import NetworkIntent


def check_policy(intent: NetworkIntent) -> dict:
    """Check whether a network intent follows project policies."""

    # Rule 1: Only hosts h1 through h8 are valid
    valid_hosts = [f"h{i}" for i in range(1, 9)]

    if intent.source_host not in valid_hosts:
        return {
            "allowed": False,
            "reason": "Invalid source host. Allowed hosts are h1 to h8."
        }

    if intent.destination_host not in valid_hosts:
        return {
            "allowed": False,
            "reason": "Invalid destination host. Allowed hosts are h1 to h8."
        }

    # Rule 2: Source and destination must be different
    if intent.source_host == intent.destination_host:
        return {
            "allowed": False,
            "reason": "Source and destination hosts must be different."
        }

    # Rule 3: Bandwidth must be between 1 and 8 Mbps
    if (
        intent.bandwidth_mbps is not None
        and not (1 <= intent.bandwidth_mbps <= 8)
    ):
        return {
            "allowed": False,
            "reason": "Requested bandwidth must be between 1 and 8 Mbps."
        }

    # Rule 4: Latency must be positive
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
        "reason": "Intent passed all policy checks."
    }
