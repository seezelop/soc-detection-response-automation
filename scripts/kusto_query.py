import argparse
import json
import urllib.request
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Execute KQL statements against the local Kusto emulator"
)
parser.add_argument("statement")
parser.add_argument("--file", action="store_true")
parser.add_argument("--management", action="store_true")
args = parser.parse_args()

statement = (
    Path(args.statement).read_text()
    if args.file else args.statement
)

endpoint = "mgmt" if args.management else "query"

payload = json.dumps({
    "db": "NetDefaultDB",
    "csl": statement
}).encode()

request = urllib.request.Request(
    f"http://127.0.0.1:18080/v1/rest/{endpoint}",
    data=payload,
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(request, timeout=60) as response:
    result = json.load(response)

print(json.dumps(result["Tables"][0], indent=2))
