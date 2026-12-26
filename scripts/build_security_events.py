"""Build the local SecurityEvent CSV fixture from sanitized Windows event XML."""
import argparse
import csv
import io
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "labs/01-detection-engineering/datasets"
SOURCE = DATA / "security-events.xml"
OUTPUT = DATA / "security-events.csv"
NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
SYSTEM_COLUMNS = ("TimeGenerated", "EventID", "EventRecordId", "Computer")
DATA_COLUMNS = (
    "TargetUserName", "TargetDomainName", "TargetSid", "TargetUserSid",
    "SubjectUserName", "SubjectDomainName", "SubjectUserSid", "SubjectLogonId",
    "IpAddress", "IpPort", "LogonType", "Status", "SubStatus", "MemberName",
    "MemberSid", "AuthenticationPackageName", "WorkstationName"
)
COLUMNS = SYSTEM_COLUMNS + DATA_COLUMNS


def build_csv(source):
    raw = source.read_text(encoding="utf-8")
    if re.search(r"\bS-1-5-21-\d+-\d+-\d+\b", raw, re.I):
        raise ValueError("Unredacted domain SID in source XML")
    events = ET.fromstring(raw).findall("e:Event", NS)
    if not events:
        raise ValueError("No Windows events found")

    rows = []
    seen = set()
    for event in events:
        system = event.find("e:System", NS)
        if system is None:
            raise ValueError("Missing System element")
        timestamp = system.find("e:TimeCreated", NS)
        row = {
            "TimeGenerated": timestamp.get("SystemTime", "") if timestamp is not None else "",
            "EventID": system.findtext("e:EventID", namespaces=NS),
            "EventRecordId": system.findtext("e:EventRecordID", namespaces=NS),
            "Computer": system.findtext("e:Computer", namespaces=NS),
        }
        if not all(row.values()):
            raise ValueError("Missing required System field")
        key = (row["Computer"], row["EventRecordId"])
        if key in seen:
            raise ValueError(f"Duplicate event record: {key}")
        seen.add(key)
        fields = {
            field.get("Name"): field.text or ""
            for field in event.findall("e:EventData/e:Data", NS)
        }
        row.update({name: fields.get(name, "") for name in DATA_COLUMNS})
        rows.append(row)

    rows.sort(key=lambda row: (row["TimeGenerated"], int(row["EventRecordId"])))
    result = io.StringIO(newline="")
    writer = csv.DictWriter(result, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return result.getvalue(), len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify committed CSV is reproducible")
    args = parser.parse_args()
    try:
        generated, count = build_csv(SOURCE)
        if args.check:
            if OUTPUT.read_bytes() != generated.encode("utf-8"):
                raise ValueError("CSV differs from XML source; regenerate it")
        else:
            OUTPUT.write_bytes(generated.encode("utf-8"))
    except (OSError, ET.ParseError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    print(f"[OK] {count} events {'verified' if args.check else 'exported'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
