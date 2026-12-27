import subprocess
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]

runner = root / "scripts/kusto_query.py"
loader = root / "scripts/load_kusto_events.py"
schema = root / "labs/01-detection-engineering/kusto/schema.kql"

print("Waiting for Kusto Emulator...")

deadline = time.monotonic() + 60

while time.monotonic() < deadline:
    try:
        subprocess.run(
            [sys.executable, str(runner), "print Ready=1"],
            capture_output=True,
            check=True,
            timeout=5
        )
        break
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        time.sleep(2)
else:
    sys.exit("[ERROR] Kusto Emulator did not become available.")

print("[OK] Kusto Emulator is ready")

subprocess.run(
    [sys.executable, str(runner), "--management",
     "--file", str(schema)],
    check=True,
    stdout=subprocess.DEVNULL
)

print("[OK] SecurityEvent schema initialized")

subprocess.run(
    [sys.executable, str(loader)],
    check=True
)

print("[OK] KUSTO LAB INITIALIZATION PASSED")
