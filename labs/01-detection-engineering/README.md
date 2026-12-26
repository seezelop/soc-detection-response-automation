# Lab 01 - Detection Engineering

## Objective

Detect and investigate suspicious authentication and privilege
changes in an Active Directory environment.

## Detection scenarios

| ID | Scenario | Status |
|---|---|---|
| DET-001 | Brute Force | Locally validated |
| DET-002 | Password Spraying | Pending |
| DET-003 | Successful login after repeated failures | Pending |
| DET-004 | Privileged group membership change | Pending |


## DET-001 - Brute Force Detection

### Security Scenario

A controlled password guessing simulation was performed
against a standard Active Directory account.

### Investigation Results

Five failed authentication attempts were recorded within
34 seconds, triggering an account lockout.

| Metric | Observed Result |
|---|---|
| Target account | finance.user |
| Failed attempts | 5 |
| Time window | 34 seconds |
| Source address | ::1 |
| Failure substatus | 0xC000006A |
| Account lockout | Confirmed |

### Event Correlation

| Time | Event ID | Record ID | Description |
|---|---|---|---|
| 04:59:48 | 4625 | 6125 | Failed logon |
| 05:00:11 | 4625 | 6129 | Failed logon |
| 05:00:14 | 4625 | 6132 | Failed logon |
| 05:00:18 | 4625 | 6135 | Failed logon |
| 05:00:22 | 4740 | 6138 | Account lockout |
| 05:00:22 | 4625 | 6139 | Failed logon |

Date: 2026-12-26. Timestamps are local to DC01 (UTC-3).

### Evidence

![Failed logons and account lockout](evidence/det-001/brute-force-account-lockout.png)

- [Event 4625](evidence/det-001/event-4625-failed-logon.txt)
- [Event 4740](evidence/det-001/event-4740-account-lockout.txt)

### MITRE ATT&CK

- Tactic: Credential Access (TA0006)
- Technique: Password Guessing (T1110.001)

### CompTIA Security+ Applied Concepts

- Identity and Access Management
- Account Lockout Policy
- Detective and Preventive Controls
- Logging and Monitoring
- Defense in Depth

### False Positives

- Repeated password typing errors.
- Applications using outdated credentials.
- Misconfigured authentication processes.

### Limitations

The simulation originated locally within DC01.
It does not represent an external network attack.

Sensitive identifiers were anonymized before publication.

Local investigation: validated.
KQL and Microsoft Sentinel validation: pending.