# SOC Detection & Response Automation

Hands-on SOC portfolio: detect, investigate and respond to threats using reproducible labs and security automation.

## Start here

- [Local KQL lab](QUICKSTART.md): Docker, Python and real sanitized Windows events. No Azure subscription needed.
- [Microsoft Sentinel lab](labs/01-detection-engineering/sentinel/QUICKSTART.md): connect a local Active Directory server using Azure Arc and AMA.

## Roadmap

| Lab | Technologies | Status |
|---|---|---|
| [01 - Detection Engineering](labs/01-detection-engineering/README.md) | Active Directory, KQL, Sentinel | 4 of 4 scenarios validated locally; 4 of 4 scenarios validated through Sentinel incident creation; 6 cases closed (Completed) |
| 02 - Endpoint Detection & Response | Defender, XDR | Planned |
| 03 - Incident Management | Python, REST APIs, Jira | Planned |
| 04 - SOAR Automation | Tracecat, Temporal, Python | Planned |

## Validation

Controlled lab scenarios, MITRE ATT&CK mappings, versioned detections and sanitized evidence. [GitHub Actions](.github/workflows/ci.yml) checks documentation, evidence, dataset consistency and all four local KQL regressions. Live cloud tests are documented separately.

Changes to the protected main branch are reviewed through pull requests.
