
from intent_schema import NetworkIntent


def apply_intent(intent: NetworkIntent) -> dict:
    """Simulate applying an approved intent to an SDN controller."""

    if intent.intent_type == "connectivity":
        action = "Simulated connectivity rule applied"

    elif intent.intent_type == "isolation":
        action = "Simulated isolation rule applied"

    elif intent.intent_type == "bandwidth_guarantee":
        action = "Simulated bandwidth policy applied"

    elif intent.intent_type == "latency":
        action = "Simulated latency policy applied"

    elif intent.intent_type == "resilience":
        action = "Simulated resilience policy applied"

    else:
        return {
            "success": False,
            "message": "Unsupported intent type",
        }

    return {
        "success": True,
        "controller": "Mock SDN Controller",
        "action": action,
        "source_host": intent.source_host,
        "destination_host": intent.destination_host,
        "bandwidth_mbps": intent.bandwidth_mbps,
        "max_latency_ms": intent.max_latency_ms,
    }
