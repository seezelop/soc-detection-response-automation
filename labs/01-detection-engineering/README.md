# Lab 01 - Detection Engineering

## Objective

Detect and investigate suspicious authentication and privilege changes in an Active Directory environment using Windows Security telemetry, then validate detection logic in Microsoft Sentinel (KQL).

## Detection scenarios

| ID | Scenario | Local validation | Sentinel / KQL |
|---|---|---|---|
| DET-001 | Password guessing (brute force) | Validated | Pending |
| DET-002 | Password spraying | Validated | Pending |
| DET-003 | Successful login after repeated failures | Validated | Pending |
| DET-004 | Privileged group membership change | Validated | Pending |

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

## DET-003 - Successful Login After Repeated Failures

### Security scenario

A controlled network authentication exercise simulated repeated incorrect password submissions followed by a successful logon using the standard `it.user` account. Unlike DET-001 and DET-002, requests originated from the Kubuntu host rather than from the domain controller itself.

### Simulation methodology

The SMB client on Kubuntu was used to establish an authenticated connection to the domain controller without changing domain logon rights or supplying passwords on the command line.

```bash
smbclient '//192.168.122.10/IPC$' -U 'CORP/it.user' -c 'quit'
```

An initial successful connection established a baseline. Two intentionally incorrect passwords were submitted, followed by the correct lab password. Windows Security events were retrieved on DC01 using PowerShell and correlated by the target account, source IP address, logon type and time.

### Investigation results

Date: 2026-12-26. Displayed timestamps are local to DC01 (UTC-03:00).

| Time | Event ID | Record ID | Target account | Source | Logon type | Substatus |
|---|---|---|---|---|---|---|
| 13:41:07 | 4624 | 6413 | it.user | 192.168.122.1 | 3 | N/A |
| 13:42:34 | 4625 | 6417 | it.user | 192.168.122.1 | 3 | 0xC000006A |
| 13:42:42 | 4625 | 6419 | it.user | 192.168.122.1 | 3 | 0xC000006A |
| 13:42:59 | 4624 | 6422 | it.user | 192.168.122.1 | 3 | N/A |

The initial successful logon (record 6413) is a baseline, not part of the suspicious sequence. The two failures were followed by a successful network logon approximately 25 seconds after the first failure, using the same account and source IP. The exported events confirm NTLM authentication and network logon type 3. The successful event identifies NTLM V2. Source ports differ between connections and are not used as a correlation key.

### Evidence

![Successful network logon after repeated failures](evidence/det-003/success-after-failures.png)

- [Event 4625: failed network logon (record 6417)](evidence/det-003/event-4625-failed-logon.txt)
- [Event 4624: successful network logon (record 6422)](evidence/det-003/event-4624-successful-logon.txt)

The XML records are sanitized and reformatted for readability. The second failed logon (record 6419) is represented in the correlation table and screenshot; a separate XML export was not collected for this record.

### Proposed detection logic

- Select failed logons (4625) with wrong-password substatus `0xC000006A` and successful logons (4624).
- Correlate by target domain, target account, source IP, computer and logon type.
- Identify at least two failures preceding a success within five minutes; do not count the baseline success as part of the sequence.
- Investigate identity context, subsequent activity and whether the source is expected.

The threshold is specific to this lab and should be tuned against normal authentication behavior. KQL implementation and Sentinel validation remain pending.

### MITRE ATT&CK

- Potential Credential Access: [Password Guessing (T1110.001)](https://attack.mitre.org/techniques/T1110/001/).
- Potential use of valid credentials: [Valid Accounts (T1078)](https://attack.mitre.org/techniques/T1078/).

These mappings describe the simulated threat hypothesis, not confirmed compromise.

### CompTIA Security+ applied concepts

- Authentication and identity management.
- Log correlation and monitoring.
- Threat detection and incident triage.

### False positives and limitations

- A legitimate user correcting a mistyped password can generate the same sequence.
- Shared source addresses can obscure the identity of the originating client.
- A successful logon establishes that a session was authenticated; it does not prove malicious access.
- The scenario uses NTLM within a controlled virtual network and does not cover every authentication protocol.

## DET-004 - Privileged Group Membership Change

### Security scenario

An authorized administrator temporarily added the dedicated lab account `it.admin` to the privileged Active Directory group `Domain Admins` and then removed that membership. The scenario simulates an observable account manipulation pattern without demonstrating unauthorized access or use of elevated privileges. No sign-in with the temporarily elevated account was performed in the exercise.

### Simulation methodology

An administrator used the Active Directory PowerShell module on DC01 to add the test account to the group and immediately remove it. The existing membership was checked before the change, and the removal was part of the controlled cleanup. The Security Group Management audit subcategory recorded both operations.

### Investigation results

Date: 2026-12-26. Displayed timestamps are local to DC01 (UTC-03:00).

| Time | Event ID | Record ID | Actor | Member | Target group | Operation |
|---|---|---|---|---|---|---|
| 14:02:35 | 4728 | 6492 | Administrator | IT Admin | Domain Admins | Add |
| 14:02:35 | 4729 | 6494 | Administrator | IT Admin | Domain Admins | Remove |

The UTC timestamps in the exported XML are 17:02:35.0377035 and 17:02:35.2235821, respectively. The removal event followed the addition by approximately 186 milliseconds. Both records have the same initiating logon ID (`0x67492`), member SID and target group SID. The group has RID 512, while the member has RID 1108.

The Subject fields identify the initiating administrator, the Member fields identify the affected account, and the Target fields identify the group. The removal event establishes that the membership was removed; it does not independently establish whether any privileged session or token had been issued.

### Evidence

![Privileged group membership addition and removal](evidence/det-004/privileged-group-membership-change.png)

- [Event 4728: privileged group member added (record 6492)](evidence/det-004/event-4728-group-member-added.txt)
- [Event 4729: privileged group member removed (record 6494)](evidence/det-004/event-4729-group-member-removed.txt)

Both XML exports are sanitized and formatted for readability. The domain-specific portions of SubjectUserSid, MemberSid and TargetSid are replaced with `REDACTED_DOMAIN_SID`, retaining the RID suffixes.

### Proposed detection logic

- Detect event 4728 when the target group is a monitored privileged global security group, such as Domain Admins.
- Use the group's actual SID from the monitored domain inventory in production, rather than relying solely on a display name.
- Identify the initiating account, affected member, computer and timestamp.
- Correlate event 4729 on the same member and group to identify subsequent removal.
- Investigate change authorization, ticket records, the actor's activity and any subsequent privileged logons. Removal should not automatically suppress an addition alert.

KQL implementation and Sentinel validation remain pending.

### MITRE ATT&CK

- Tactics: Persistence (TA0003) and Privilege Escalation (TA0004).
- Technique: [Additional Local or Domain Groups (T1098.007)](https://attack.mitre.org/techniques/T1098/007/).
- Detection strategy: [Suspicious Addition to Local or Domain Groups (DET0310)](https://attack.mitre.org/detectionstrategies/DET0310/).

The mapping describes the simulated behavior, not a confirmed malicious privilege escalation.

### CompTIA Security+ applied concepts

- Identity and access management.
- Least privilege and separation of duties.
- Privileged access monitoring.
- Change management and incident triage.

### False positives and limitations

- Approved administrative changes, planned maintenance and authorized provisioning may produce the same events.
- These records establish group membership changes, not whether the change was malicious or the privileges were used.
- The scenario monitors a global domain group; local and universal security groups generate different event IDs.
- The lab uses a single domain controller and does not test multi-domain or replication-related alerting.

## Local detection dataset

The [Windows SecurityEvent dataset](datasets/README.md) contains the 16 selected source records for reproducible KQL development. The Python conversion and dataset consistency are validated in CI. KQL and Sentinel rule validation remain pending.

## Evidence handling

The text exports are sanitized and formatted for publication. Domain-specific SID portions in the exported events are replaced with `REDACTED_DOMAIN_SID`, retaining RID suffixes. DET-001 also uses a placeholder for its ActivityID. For DET-003, the physical client hostname is replaced with LAB-CLIENT. Well-known SIDs, synthetic lab host and account names, event record IDs and timestamps are retained for analysis. Credentials are not included in the published text exports.

## References

- [Microsoft: Event 4624, successful logon](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624)
- [Samba: smbclient](https://www.samba.org/samba/docs/current/man-html/smbclient.1.html)
- [Microsoft: Event 4625, failed logon](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625)
- [Microsoft: Event 4740, account lockout](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4740)
- [Microsoft: runas](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/runas)

## Local KQL Validation

The Microsoft Kusto Emulator provides a local environment
for developing and validating KQL detections before
deployment to Microsoft Sentinel.

### Implementation

- Docker-based Kusto Emulator.
- SecurityEvent schema aligned with Microsoft Azure Monitor.
- Dataset containing 16 real, sanitized Windows Security Events.
- Python-based data ingestion and query execution.
- Interactive query execution using Kusto Explorer for VS Code.
- Version-controlled KQL detection rules.

### Validation Status

- DET-001: KQL validated locally.
- DET-002: KQL validated locally.
- DET-003: KQL validated locally.
- DET-004: KQL validated locally.
- Microsoft Sentinel validation pending for all detections.

### DET-001 KQL Validation Results

- Failed authentication attempts: 5.
- Target account: finance.user.
- Source address: ::1.
- Observed duration: 34.48 seconds.
- Detection results: 1.
- Account lockout: confirmed through Event ID 4740.

The detection uses a sliding five-minute window to
correlate failed authentication attempts.

This validation demonstrates detection-as-code principles
using a reproducible local dataset.

![KQL account lockout investigation](evidence/det-001/kql-account-lockout-correlation.png)

### References

- [KQL detection rule](detections/det-001-brute-force.kql)
- [KQL detection output](evidence/det-001/kql-brute-force-result.json)
- [SecurityEvent dataset](datasets/security-events.csv)
- [Microsoft Kusto Emulator](https://learn.microsoft.com/en-us/azure/data-explorer/kusto-emulator-overview)


### DET-002 KQL Validation Results

The detection identified three failed authentication
attempts targeting three distinct accounts from the same
source within a five-minute sliding window.

| Metric | Observed Result |
|---|---|
| Failed attempts | 3 |
| Distinct accounts | 3 |
| Target accounts | it.user, finance.user, hr.user |
| Source address | ::1 |
| MITRE ATT&CK | T1110.003 |

The detection distinguishes password spraying patterns
from repeated password guessing against a single account.

The source address is local loopback. The observed events
do not independently prove password reuse.

![KQL password spraying detection](evidence/det-002/kql-password-spraying-result.png)

- [KQL detection rule](detections/det-002-password-spraying.kql)
- [Detection output](evidence/det-002/kql-password-spraying-result.json)


### DET-003 KQL Validation Results

The detection correlated two failed network authentication
attempts followed by a successful logon from the same
source and target account within a five-minute window.

| Metric | Observed Result |
|---|---|
| Target account | it.user |
| Source address | 192.168.122.1 |
| Failed attempts | 2 |
| Logon type | 3 (Network) |
| Time from last failure to success | 17.328 seconds |
| Successful logon record ID | 6422 |

The correlation excludes successful authentication events
that occurred before the failed attempts.

This pattern may indicate credential compromise, but
legitimate password typing errors can produce similar
behavior. Further investigation is required.

![KQL successful logon after failures](evidence/det-003/kql-success-after-failures-result.png)

- [KQL detection rule](detections/det-003-success-after-failures.kql)
- [Detection output](evidence/det-003/kql-success-after-failures-result.json)


### DET-004 KQL Validation Results

The detection identified two privileged group membership
changes involving the Domain Admins group.

| Metric | Observed Result |
|---|---|
| Actor | Administrator |
| Target group | Domain Admins |
| Affected member | IT Admin |
| Member added event | 4728 |
| Member removed event | 4729 |
| Time between changes | Approximately 187 ms |
| Detection results | 2 |

The detection identifies the privileged group using its
name or its relative identifier (RID 512).

Temporary membership in privileged groups may represent
a security risk even when the membership is subsequently
removed.

The observed changes were generated intentionally within
the controlled laboratory environment.

![KQL privileged group membership changes](evidence/det-004/kql-privileged-group-change-result.png)

- [KQL detection rule](detections/det-004-privileged-group-change.kql)
- [Detection output](evidence/det-004/kql-privileged-group-change-result.json)


## Reproduce the Local KQL Lab

### Requirements

- Docker and Docker Compose.
- Python 3.
- Compatible x86-64 host.
- At least 4 GB of memory available for Kusto.

No Azure subscription or Active Directory installation
is required to reproduce the KQL detection exercises.

### Start the environment

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml up -d
```

### Initialize the database

```bash
python3 scripts/init_kusto.py
```

The initialization script expects an empty SecurityEvent table.

### Run detection regression tests

```bash
python3 tests/test_kql_detections.py
```

### Interactive KQL development

Use the Microsoft Kusto Explorer extension for VS Code.

Connection string:

```text
Data Source=http://localhost:18080;Initial Catalog=NetDefaultDB
```

### Continuous Integration

GitHub Actions is configured to deploy Kusto Emulator,
initialize the dataset and execute the four KQL detection
regression tests.

### Stop the environment

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml stop
```

### Remove the environment

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml down
```

Removing the container also removes its locally ingested
data. The environment can be recreated from the
version-controlled dataset.

### Limitations

Kusto Emulator is intended for development and testing.
It does not provide authentication and is not a
replacement for Microsoft Sentinel.

The emulator is exposed only through the local
loopback interface.

