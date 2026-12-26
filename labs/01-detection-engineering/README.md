# Lab 01 - Detection Engineering

## Objective

Detect and investigate suspicious authentication and privilege changes in an Active Directory environment using Windows Security telemetry, then validate detection logic in Microsoft Sentinel (KQL).

## Detection scenarios

| ID | Scenario | Local validation | Sentinel / KQL |
|---|---|---|---|
| DET-001 | Password guessing (brute force) | Validated | Pending |
| DET-002 | Password spraying | Validated | Pending |
| DET-003 | Successful login after repeated failures | Pending | Pending |
| DET-004 | Privileged group membership change | Pending | Pending |

## Environment

| Component | Configuration |
|---|---|
| Domain controller | DC01, Windows Server 2025 Evaluation |
| Active Directory domain | corp.test (fictional lab domain) |
| Test accounts | it.user, finance.user, hr.user |
| Log source | Windows Security log |
| Audit policy | Logon, Credential Validation and Kerberos Authentication Service: Success and Failure |
| Account lockout threshold | 5 failed attempts |
| Time zone for recorded observations | UTC-03:00 |

All tests were conducted within the lab. The existing administrator session was used to request authentication for a separate standard account without granting additional logon rights on the domain controller.

## DET-001 - Password Guessing (Brute Force)

### Security scenario

A controlled password guessing simulation targeted a standard Active Directory account.

### Simulation methodology

The Windows `runas` utility was used to request authentication for a different account without closing the existing administrator session.

```powershell
runas /user:CORP\finance.user cmd.exe
```

The administrator is the requesting identity (Subject); `finance.user` is the target identity. An earlier test with a reportedly correct password returned error 1385 (the requested logon type was not granted). This illustrates the distinction between authentication and authorization, but is not evidence of a completed successful logon. No logon rights were relaxed.

### Investigation results

Five failed logon events were recorded within 34 seconds, and the account lockout event was recorded during the same sequence.

| Metric | Observed result |
|---|---|
| Target account | finance.user |
| Failed logon events | 5 |
| Time window | 34 seconds |
| Source address | `::1` (IPv6 loopback) |
| Failure substatus | `0xC000006A` (incorrect password) |
| Account lockout | Confirmed by event 4740 |

### Event correlation

Date: 2026-12-26. Timestamps are local to DC01 (UTC-03:00).

| Time | Event ID | Record ID | Description |
|---|---|---|---|
| 04:59:48 | 4625 | 6125 | Failed logon |
| 05:00:11 | 4625 | 6129 | Failed logon |
| 05:00:14 | 4625 | 6132 | Failed logon |
| 05:00:18 | 4625 | 6135 | Failed logon |
| 05:00:22 | 4740 | 6138 | Account lockout |
| 05:00:22 | 4625 | 6139 | Failed logon |

Event 4740 identifies `finance.user` as the locked account and DC01 as the caller computer. Its Audit Success keyword denotes the audited lockout operation, not a successful authentication. Record IDs preserve the recorded order when timestamps have the same displayed precision.

### Evidence

![Failed logons and account lockout in Windows Event Viewer](evidence/det-001/brute-force-account-lockout.png)

- [Event 4625: preliminary failed logon (record 6063)](evidence/det-001/event-4625-failed-logon.txt). This event occurred at 04:39:13 and is not part of the five-event sequence above. It shows the requesting administrator, target account, interactive logon type, Secondary Logon process and wrong-password substatus.
- [Event 4740: account lockout (record 6138)](evidence/det-001/event-4740-account-lockout.txt). This event belongs to the correlated sequence above.

### Proposed detection logic

- Select event 4625 with substatus `0xC000006A`.
- Group by computer, source address and target account.
- Identify at least five failures within five minutes.
- Correlate event 4740 on the target account and a nearby timestamp to confirm lockout.

These thresholds are lab-specific. KQL implementation and Sentinel validation remain pending.

### MITRE ATT&CK

- Tactic: Credential Access (TA0006).
- Technique: [Password Guessing (T1110.001)](https://attack.mitre.org/techniques/T1110/001/).

### CompTIA Security+ applied concepts

- Identity and access management.
- Account lockout policy.
- Detective and preventive controls.
- Logging and monitoring.

### False positives and limitations

- Repeated typing errors, outdated credentials or misconfigured authentication processes can produce similar events.
- The source was local to DC01; the evidence does not represent an external network attack.
- A lockout confirms a protection mechanism was triggered, not that an account was compromised.

## DET-002 - Password Spraying

### Security scenario

A controlled password spraying simulation targeted three standard Active Directory accounts.

### Simulation methodology

One failed authentication request was made per account using the same deliberately incorrect password in the controlled exercise.

### Investigation results

Date: 2026-12-26. Timestamps are local to DC01 (UTC-03:00).

| Time | Event ID | Record ID | Target account | Source | Substatus |
|---|---|---|---|---|---|
| 05:24:23 | 4625 | 6207 | it.user | `::1` | `0xC000006A` |
| 05:24:33 | 4625 | 6210 | finance.user | `::1` | `0xC000006A` |
| 05:24:47 | 4625 | 6218 | hr.user | `::1` | `0xC000006A` |

Three distinct accounts received failed authentication requests from the same local source within 24 seconds.

### Evidence

![Password spraying event correlation](evidence/det-002/password-spraying-correlation.png)

### Proposed detection logic

- Select event 4625 with substatus `0xC000006A`.
- Group by computer and source address.
- Count distinct target accounts, rather than total failed attempts.
- Lab threshold: three distinct accounts within five minutes.

KQL implementation and Sentinel validation remain pending.

### MITRE ATT&CK

- Tactic: Credential Access (TA0006).
- Technique: [Password Spraying (T1110.003)](https://attack.mitre.org/techniques/T1110/003/).

### CompTIA Security+ applied concepts

- Authentication attacks.
- Identity and access management.
- Logging, monitoring and threat detection.

### False positives and limitations

- Shared authentication services, misconfigured applications and multiple users behind one NAT gateway can produce similar patterns.
- Windows authentication logs do not reveal attempted passwords. The pattern is consistent with password spraying but does not independently prove password reuse.
- The source was local to DC01. In a production network, reliable source identification and environment-specific thresholds are needed.

## Evidence handling

The text exports have been sanitized and formatted for publication. The domain-specific SID portions in the 4625 SubjectUserSid and 4740 TargetSid fields are replaced with `REDACTED_DOMAIN_SID`; the original RID suffixes are retained. The malformed ActivityID redaction in event 4625 is replaced with a quoted placeholder. Well-known SIDs, synthetic host and account names, event record IDs and timestamps are kept for analysis. Credentials are not included in the published text exports.

## References

- [Microsoft: Event 4625, failed logon](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625)
- [Microsoft: Event 4740, account lockout](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4740)
- [Microsoft: runas](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/runas)
