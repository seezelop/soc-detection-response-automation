import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts/kusto_query.py"
DETECTIONS = ROOT / "labs/01-detection-engineering/detections"


def execute_detection(filename):
    output = subprocess.check_output(
        [sys.executable, str(RUNNER), "--file",
         str(DETECTIONS / filename)],
        text=True
    )

    table = json.loads(output)
    columns = [column["ColumnName"] for column in table["Columns"]]

    return [
        dict(zip(columns, row))
        for row in table["Rows"]
    ]


class TestKQLDetections(unittest.TestCase):

    def test_det_001_brute_force(self):
        rows = execute_detection("det-001-brute-force.kql")

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["TargetUserName"], "finance.user")
        self.assertEqual(rows[0]["FailedAttempts"], 5)
        self.assertEqual(rows[0]["IpAddress"], "::1")
        self.assertEqual(
            set(rows[0]["RecordIds"]),
            {"6125", "6129", "6132", "6135", "6139"}
        )

    def test_det_002_password_spraying(self):
        rows = execute_detection("det-002-password-spraying.kql")

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["DistinctAccounts"], 3)
        self.assertEqual(rows[0]["FailedAttempts"], 3)
        self.assertEqual(
            set(rows[0]["TargetAccounts"]),
            {"it.user", "finance.user", "hr.user"}
        )
        self.assertEqual(
            set(rows[0]["RecordIds"]),
            {"6207", "6210", "6218"}
        )

    def test_det_003_success_after_failures(self):
        rows = execute_detection("det-003-success-after-failures.kql")

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["TargetUserName"], "it.user")
        self.assertEqual(rows[0]["FailedAttempts"], 2)
        self.assertEqual(rows[0]["SuccessRecordId"], "6422")
        self.assertEqual(
            set(rows[0]["FailedRecordIds"]),
            {"6417", "6419"}
        )

    def test_det_004_privileged_group_change(self):
        rows = execute_detection("det-004-privileged-group-change.kql")

        self.assertEqual(len(rows), 2)
        self.assertEqual(
            [row["EventID"] for row in rows],
            [4728, 4729]
        )
        self.assertEqual(
            [row["EventRecordId"] for row in rows],
            ["6492", "6494"]
        )

        for row in rows:
            self.assertEqual(row["Actor"], "Administrator")
            self.assertEqual(row["TargetGroup"], "Domain Admins")


if __name__ == "__main__":
    unittest.main(verbosity=2)
