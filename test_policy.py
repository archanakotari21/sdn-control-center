
from intent_schema import NetworkIntent
from policy_engine import check_policy


# Test 1: A normal request should be allowed
intent1 = NetworkIntent(
    intent_type="connectivity",
    source_host="host1",
    destination_host="host2",
    bandwidth_mbps=100,
)

print("Test 1:", check_policy(intent1))


# Test 2: Same source and destination should be rejected
intent2 = NetworkIntent(
    intent_type="connectivity",
    source_host="host1",
    destination_host="host1",
)

print("Test 2:", check_policy(intent2))


# Test 3: Excessive bandwidth should be rejected
intent3 = NetworkIntent(
    intent_type="bandwidth_guarantee",
    source_host="host1",
    destination_host="host2",
    bandwidth_mbps=1500,
)

print("Test 3:", check_policy(intent3))
