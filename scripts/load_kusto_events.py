import csv
import io
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]

dataset = (
    root / "labs/01-detection-engineering"
    / "datasets/security-events.csv"
)

runner = root / "scripts/kusto_query.py"


def run_kusto(query, *options):
    result = subprocess.check_output(
        [sys.executable, str(runner), *options, query],
        text=True
    )
    return json.loads(result)


def count_events():
    return run_kusto("SecurityEvent | count")["Rows"][0][0]


if count_events() != 0:
    sys.exit("[ERROR] Table is not empty. Ingestion cancelled.")

with dataset.open(encoding="utf-8-sig", newline="") as source:
    reader = csv.reader(source)
    header = next(reader)
    rows = list(reader)

buffer = io.StringIO()
writer = csv.writer(buffer, lineterminator="\n")
writer.writerows(rows)

query = (
    '.ingest inline into table SecurityEvent '
    'with (format="csv") <|\n'
    + buffer.getvalue()
)

run_kusto(query, "--management")

actual = count_events()

print(f"Expected events: {len(rows)}")
print(f"Ingested events: {actual}")

if actual != len(rows):
    sys.exit("[ERROR] Event count mismatch.")

print("[OK] DATASET INGESTION PASSED")
