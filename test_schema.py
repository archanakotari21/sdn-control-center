
from intent_schema import NetworkIntent
from pydantic import ValidationError

try:
    NetworkIntent(
        intent_type="connectivity",
        source_host="   ",
        destination_host="host2",
    )
    print("ERROR: Invalid host was accepted!")

except ValidationError:
    print("SUCCESS: Invalid host was rejected!")

