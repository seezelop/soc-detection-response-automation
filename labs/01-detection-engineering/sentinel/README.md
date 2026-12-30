# Microsoft Sentinel - hybrid Windows telemetry

This is the cloud extension of [Lab 01](../README.md). It connects an existing on-premises Active Directory domain controller to Microsoft Sentinel and makes live Windows Security events available to KQL. The [local Quick Start](../../../QUICKSTART.md) remains an independent, cloud-free path for learning and testing detections.

## Architecture

```mermaid
flowchart LR
  subgraph Local["Local lab · Kubuntu / KVM"]
    DC["DC01 · Windows Server 2025 / AD DS"]
    WIN["Windows Security log"]
    ARC["Connected Machine agent"]
    AMA["Azure Monitor Agent"]
    DC --> WIN --> AMA
    DC --- ARC
  end
  subgraph Azure["Azure · dedicated lab resource group"]
    AR["Azure Arc server resource"]
    DCR["Data Collection Rule"]
    LAW["Log Analytics · SecurityEvent"]
    SIEM["Microsoft Sentinel"]
    UI["Microsoft Defender portal"]
    AR -. "Manages extension" .-> AMA
    DCR -. "Collection configuration" .-> AMA
    LAW --> SIEM --> UI
  end
  ARC -->|"Outbound HTTPS"| AR
  AMA -->|"Filtered events · outbound HTTPS"| LAW
```

The diagram is an architectural representation, not a screenshot. The virtual machine remains on the local host. Arc provides the management plane; AMA collects events, using the DCR as configuration. The data is stored in Log Analytics and Sentinel uses it for security analysis.

## Reproduce

- [Cloud Quick Start](QUICKSTART.md): prerequisites, deployment, ingestion, cost controls and cleanup.
- [XPath collection filter](config/security-events.xpath): the five event IDs used by the local scenarios.
- [Ingestion validation queries](queries/validate-ingestion.kql): run individually in Log Analytics.
- [DET-001 cloud detection and investigation](det-001.md): observed incident, diagnostic and tuned rule variants.
- [Troubleshooting](troubleshooting.md): tenant selection, agent installation and missing data.
- [Validation record](evidence/README.md): observed outcome and evidence limitations.

## Scope and status

| Milestone | Status |
|---|---|
| Azure resource group and Log Analytics workspace | Created |
| Sentinel enabled and connected to Defender portal | Validated |
| DC01 registered in Azure Arc | Confirmed by lab operator |
| AMA extension and custom DCR | Confirmed by lab operator |
| SecurityEvent ingestion and basic KQL queries | Confirmed by lab operator |
| DET-001 detection query against live Sentinel data | Validated |
| DET-002 to DET-004 against live Sentinel data | Planned |
| Scheduled analytics rule, alert and incident (DET-001 diagnostic variant) | Demonstrated |
| Unrestricted tuned rule | Retest reported successful; second incident observed (alert-level correlation not captured) |
| Cloud resource teardown | Pending |

The operator reported a count of 41 SecurityEvent records during the initial cloud validation on 2026-12-27. This is not a fixed fixture or an expected count for other deployments. The existing local CI runs the four detections against a deterministic sanitized dataset; it does not provision Azure or validate live Sentinel.

## Extending the lab

Select a defensive scenario from Lab 01, identify its required events, extend the collection filter only when necessary, generate controlled test telemetry, then validate the query before creating a scheduled analytics rule. Document expected results, false positives, data requirements and limitations. Keep additional tests confined to systems and accounts you own or are authorized to use.

This is a learning configuration, not a production SOC baseline. The collection filter deliberately excludes other security events; production monitoring requires a broader risk-based telemetry strategy.
