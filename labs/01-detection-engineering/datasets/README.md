# Windows SecurityEvent dataset

This fixture contains 16 selected, real Windows Security records exported from the DC01 lab on 2026-12-26. It is not a complete export of the Security log and is not representative of production traffic rates.

| Event ID | Count | Description |
|---|---:|---|
| 4625 | 11 | Failed logon |
| 4624 | 2 | Successful logon |
| 4740 | 1 | Account lockout |
| 4728 | 1 | Global security group member added |
| 4729 | 1 | Global security group member removed |

## Files

- [security-events.xml](security-events.xml): sanitized event XML, wrapped in a single document.
- [security-events.csv](security-events.csv): normalized tabular fixture.
- [Python converter](../../../scripts/build_security_events.py): reproducible XML-to-CSV transformation.

Run from the repository root:

```bash
python3 scripts/build_security_events.py
python3 scripts/build_security_events.py --check
```

## Schema and provenance

The CSV uses a subset of the [Microsoft SecurityEvent table schema](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/securityevent). TimeGenerated comes from the original UTC SystemTime field, EventRecordId from EventRecordID. EventID and LogonType are intended as integers in the local Kusto table; EventRecordId and the remaining fields except TimeGenerated are strings. Empty values represent fields not present in an event.

The layout is intended for local KQL development, not as proof that the Sentinel connector produces identical values. In particular, event 4740's TargetDomainName contains the caller computer name in this export. For group changes TargetUserName is the group and MemberName is the affected account.

Domain SID prefixes and the physical client hostname were anonymized during export; nonzero correlation activity identifiers are replaced with stable placeholders within this dataset. Timestamps, record IDs, lab account names, IP addresses and RID suffixes are retained.

## Expected observations

| Scenario | Relevant record IDs | Expected behavior |
|---|---|---|
| DET-001 | 6125, 6129, 6132, 6135, 6138, 6139 | Five failures and a lockout |
| DET-002 | 6207, 6210, 6218 | Three distinct accounts with failures |
| DET-003 | 6417, 6419, 6422 | Two failures and subsequent network logon |
| DET-004 | 6492, 6494 | Privileged group addition and removal |

Records 6063 and 6413 are preliminary observations and serve as controls. All four KQL rules have been validated locally against this fixture and through regression tests in CI. The dataset also contains overlapping authentication activity, so detection tests must use the intended time windows and correlation keys. Microsoft Sentinel validation remains pending. See the [Quick Start](../../../QUICKSTART.md) to reproduce the tests.
