
from intent_schema import NetworkIntent
from mock_controller import apply_intent

intent = NetworkIntent(
    intent_type="bandwidth_guarantee",
    source_host="h1",
    destination_host="h2",
    bandwidth_mbps=5,
)

result = apply_intent(intent)

print(result)
