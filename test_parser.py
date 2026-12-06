from intent_parser import parse_intent

requests = [
    "Connect h1 to h2",
    "Guarantee 5 Mbps bandwidth between h1 and h2",
    "Maintain latency below 20 ms between h1 and h2",
    "Provide resilience with backup between h1 and h2 using 5 Mbps",
    "Isolate h1 from h2",
]

for request in requests:
    intent = parse_intent(request)
    print(f"\nRequest: {request}")
    print(intent.model_dump())
