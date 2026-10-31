
from intent_schema import NetworkIntent
from mock_controller import apply_intent

intent = NetworkIntent(
    intent_type="bandwidth_guarantee",
    source_host="host1",
    destination_host="host2",
    bandwidth_mbps=100,
)

result = apply_intent(intent)

print(result)
