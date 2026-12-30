import json
from pathlib import Path

ITEMS = {i["id"]: i for i in json.loads(Path(__file__).with_name("catalog.json").read_text())}

# A made-up rate card. Change it to yours.
RATES = {"currency": "NGN", "day": 60_000, "team": 2, "contingency": 0.2, "setup_days": 2}
