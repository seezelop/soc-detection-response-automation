# SOC Detection & Response Automation

A hands-on cybersecurity portfolio focused on SOC operations, detection engineering, incident response and security automation.

## Roadmap

| Lab | Focus | Technologies | Status |
|---|---|---|---|
| [01](labs/01-detection-engineering/README.md) | Detection Engineering | Active Directory, Sentinel, KQL | 4 of 4 scenarios validated locally; SIEM validation pending |
| 02 | Endpoint Detection & Response | Microsoft Defender, XDR | Planned |
| 03 | Incident Management | Python, REST APIs, Jira | Planned |
| 04 | SOAR Automation | Tracecat, Temporal, Python | Planned |

## Lab environment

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

[GitHub Actions](.github/workflows/ci.yml) runs repository baseline checks on pushes and pull requests. These checks validate documentation links, Markdown code fences and exported event XML. They do not validate live SIEM rules or incident response integrations.


## Repository Governance

- Protected main branch.
- Mandatory pull requests.
- Required GitHub Actions status checks.
- Automated documentation and evidence validation.
- Merge blocked when required CI checks fail.
