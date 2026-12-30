"""Validate repository documentation and sanitized event evidence."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$")
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\s]+)\)")
DOMAIN_SID = re.compile(r"\bS-1-5-21-\d+-\d+-\d+(?:-\d+)?\b", re.I)
NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
ERRORS = []


def fail(path, message):
    ERRORS.append(f"{path.relative_to(ROOT)}: {message}")


def check_markdown(path):
    fence = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = FENCE.match(line)
        if match:
            marker, tail = match.groups()
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not tail.strip():
                fence = None
            continue
        if fence is not None:
            continue
        for target in LINK.findall(line):
            uri = urlsplit(target)
            if uri.scheme or uri.netloc or not uri.path:
                continue
            destination = (path.parent / unquote(uri.path)).resolve()
            if not destination.is_relative_to(ROOT) or not destination.exists():
                fail(path, f"line {number}: invalid local link {target}")
    if fence is not None:
        fail(path, "unclosed Markdown code fence")


def check_event(path):
    content = path.read_text(encoding="utf-8")
    if DOMAIN_SID.search(content):
        fail(path, "unredacted domain SID")
    start = content.find("<Event ")
    if start == -1:
        fail(path, "missing event XML")
        return
    try:
        event = ET.fromstring(content[start:])
    except ET.ParseError as exc:
        fail(path, f"invalid event XML: {exc}")
        return
    event_id = event.findtext("e:System/e:EventID", namespaces=NS)
    record_id = event.findtext("e:System/e:EventRecordID", namespaces=NS)
    expected = re.match(r"event-(\d+)-", path.name)
    if not event_id or not record_id:
        fail(path, "missing event ID or record ID")
    elif expected and event_id != expected.group(1):
        fail(path, "event ID does not match filename")



def check_lab_consistency():
    path = ROOT / "labs/01-detection-engineering/README.md"
    if not path.is_file():
        return
    content = path.read_text(encoding="utf-8")
    for heading in ("## Evidence handling", "## References"):
        if content.splitlines().count(heading) != 1:
            fail(path, f"expected exactly one heading: {heading}")

    required_evidence = {
        "DET-001": ["brute-force-account-lockout.png", "event-4625-failed-logon.txt",
                    "event-4740-account-lockout.txt"],
        "DET-002": ["password-spraying-correlation.png"],
        "DET-003": ["success-after-failures.png", "event-4625-failed-logon.txt",
                    "event-4624-successful-logon.txt"],
        "DET-004": ["privileged-group-membership-change.png",
                    "event-4728-group-member-added.txt", "event-4729-group-member-removed.txt"],
    }
    validated = 0
    for scenario, names in required_evidence.items():
        rows = re.findall(r"^\| " + scenario + r" \|[^|]+\|\s*([^|]+)\|", content, re.M)
        if len(rows) != 1:
            fail(path, f"{scenario}: missing or duplicate status row")
            continue
        evidence_dir = path.parent / "evidence" / scenario.lower()
        is_validated = rows[0].strip() == "Validated"
        if not is_validated:
            if evidence_dir.is_dir() and any(evidence_dir.iterdir()):
                fail(path, f"{scenario}: evidence exists but local validation is not documented")
            continue
        validated += 1
        # The lab README is an index; each scenario has one investigation document.
        doc_rel = ("sentinel/det-001.md" if scenario == "DET-001"
                   else f"detections/{scenario.lower()}.md")
        doc = path.parent / doc_rel
        if f"]({doc_rel})" not in content or not doc.is_file():
            fail(path, f"{scenario}: missing investigation document or index link")
            continue
        report = doc.read_text(encoding="utf-8")
        if not re.search(r"^# " + scenario + r" - .+$", report, re.M):
            fail(doc, f"{scenario}: missing investigation heading")
        targets = set()
        for target in LINK.findall(report):
            uri = urlsplit(target)
            if not uri.scheme and not uri.netloc and uri.path:
                targets.add((doc.parent / unquote(uri.path)).resolve())
        for name in names:
            destination = evidence_dir / name
            if not destination.is_file() or destination.resolve() not in targets:
                fail(doc, f"{scenario}: missing file or evidence link {name}")

    root_readme = ROOT / "README.md"
    if root_readme.is_file():
        expected = f"{validated} of {len(required_evidence)} scenarios validated locally"
        if expected not in root_readme.read_text(encoding="utf-8"):
            fail(root_readme, f"expected roadmap progress: {expected}")


def main():
    required = [
        "README.md",
        ".gitignore",
        "labs/01-detection-engineering/README.md",
    ]
    for name in required:
        path = ROOT / name
        if not path.is_file() or not path.stat().st_size:
            fail(path, "missing or empty required file")

    for path in [ROOT / "README.md", ROOT / "QUICKSTART.md", *sorted((ROOT / "labs").rglob("*.md"))]:
        if path.is_file():
            check_markdown(path)
    for path in sorted((ROOT / "labs").glob("*/evidence/**/event-*.txt")):
        check_event(path)

    check_lab_consistency()

    if ERRORS:
        for error in ERRORS:
            print(f"[ERROR] {error}", file=sys.stderr)
        return 1
    print("[OK] REPOSITORY VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
