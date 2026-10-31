
from intent_parser import parse_intent

request = "Connect host1 to host2 with 100 Mbps bandwidth"

intent = parse_intent(request)

print(intent.model_dump())
