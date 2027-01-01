# Lab 01 - Detection Engineering

Detect suspicious authentication and privilege changes in a Windows Server 2025 Active Directory lab (`DC01.corp.test`).

## Reproduce

- [Local lab](../../QUICKSTART.md): Kusto Emulator, Python and [16 sanitized Windows events](datasets/README.md).
- [Microsoft Sentinel](sentinel/README.md): hybrid telemetry, scheduled rules and incident investigation.

## Detection scenarios

| ID | Investigation | Local | Sentinel |
|---|---|---|---|
| DET-001 | [Password guessing](sentinel/det-001.md) | Validated | Incidents 1 and 2 closed |
| DET-002 | [Password spraying](detections/det-002.md) | Validated | Incident 3 closed; two alerts grouped |
| DET-003 | [Successful logon after failures](detections/det-003.md) | Validated | Incidents 4 and 5 closed |
| DET-004 | [Privileged group membership change](detections/det-004.md) | Validated | Incident 6 closed; one alert |

**Completed (2027-01-01):** 4 detections validated locally and in Sentinel; [all six incidents closed](sentinel/evidence/18-finals-dets.webp) as Benign Positive / Security Testing.

## Environment

Kubuntu / KVM, Windows Server 2025, domain `corp.test`, test accounts and Windows Security auditing. The lab lockout threshold is five failures. Original observations use UTC-03:00 unless noted. All exercises are authorized and use lab-only identities.

## Evidence handling

Event exports retain synthetic identities, timestamps and record IDs; domain-specific SIDs, physical client hostname and sensitive identifiers are redacted where applicable. No credentials are included in the text exports. Review cloud screenshots for personal details before sharing.

## References

- [Microsoft Kusto Emulator](https://learn.microsoft.com/en-us/azure/data-explorer/kusto-emulator-overview)
- [MITRE ATT&CK](https://attack.mitre.org/)
