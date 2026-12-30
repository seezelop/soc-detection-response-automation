# SOC Detection & Response Automation

A hands-on cybersecurity portfolio focused on SOC operations, detection engineering, incident response and security automation.

## Get started

[Quick Start: run the local KQL detection lab](QUICKSTART.md) with Docker, Python and 16 sanitized Windows Security events. No Azure subscription or Windows Server VM is needed for these exercises.

[Quick Start: connect a local Windows Server to Microsoft Sentinel](labs/01-detection-engineering/sentinel/QUICKSTART.md) using Azure Arc, AMA and a custom collection rule. Requires an Azure subscription; live ingestion and the DET-001 incident workflow have been demonstrated.

## Roadmap

| Lab | Focus | Technologies | Status |
|---|---|---|---|
| [01](labs/01-detection-engineering/README.md) | Detection Engineering | Active Directory, Sentinel, KQL | 4 of 4 scenarios validated locally; Sentinel ingestion validated; DET-001 incident workflow demonstrated; other live detections planned |
| 02 | Endpoint Detection & Response | Microsoft Defender, XDR | Planned |
| 03 | Incident Management | Python, REST APIs, Jira | Planned |
| 04 | SOAR Automation | Tracecat, Temporal, Python | Planned |

## Original event collection environment

- Host: Kubuntu with KVM/libvirt.
- Domain controller: Windows Server 2025 Evaluation (`DC01.corp.test`).
- Identity and telemetry: Active Directory Domain Services, Group Policy and Windows Security event logs.
- All scenarios use dedicated lab accounts in a libvirt NAT network.

## Methodology

- Controlled security scenarios and real security event analysis.
- MITRE ATT&CK mapping and CompTIA Security+ applied concepts.
- Reproducible investigations with event IDs, timestamps, correlation and limitations.
- Sanitized evidence without credentials or domain-specific SID values.
- Detection rules and integrations are marked as pending until validated.

## Validation

[GitHub Actions](.github/workflows/ci.yml) runs repository baseline checks on pushes and pull requests. The workflow validates README links, Markdown code fences and exported event XML, verifies the reproducible dataset, starts Kusto Emulator, initializes the database and executes all four KQL detection regression tests. Live Microsoft Sentinel rules and incident response integrations remain outside the scope of these checks.


## Repository Governance

- Protected main branch.
- Mandatory pull requests.
- Required GitHub Actions status checks.
- Automated documentation and evidence validation.
- Merge blocked when required CI checks fail.
