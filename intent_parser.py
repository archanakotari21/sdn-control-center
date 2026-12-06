import re

from intent_schema import NetworkIntent


def parse_intent(text: str) -> NetworkIntent:
    """Convert an English network request into a structured intent."""

    text = text.lower().strip()

    # Identify the intent type
    if "isolate" in text or "block" in text:
        intent_type = "isolation"
    elif "resilien" in text or "backup" in text:
        intent_type = "resilience"
    elif "latency" in text:
        intent_type = "latency"
    elif "bandwidth" in text or "mbps" in text:
        intent_type = "bandwidth_guarantee"
    else:
        intent_type = "connectivity"


    # Find hosts h1 through h8
    hosts = re.findall(r"\bh[1-8]\b", text)

    if len(hosts) < 2:
        raise ValueError(
            "Please mention two valid hosts, such as h1 and h2."
        )

    source_host = hosts[0]
    destination_host = hosts[1]

    # Find bandwidth
    bandwidth_mbps = None
    bandwidth_match = re.search(
        r"(\d+(?:\.\d+)?)\s*mbps",
        text,
    )

    if bandwidth_match:
        bandwidth_mbps = float(bandwidth_match.group(1))

    # Find maximum latency
    max_latency_ms = None
    latency_match = re.search(
        r"(\d+(?:\.\d+)?)\s*ms",
        text,
    )

    if latency_match:
        max_latency_ms = float(latency_match.group(1))

    return NetworkIntent(
        intent_type=intent_type,
        source_host=source_host,
        destination_host=destination_host,
        bandwidth_mbps=bandwidth_mbps,
        max_latency_ms=max_latency_ms,
        description=text,
    )
