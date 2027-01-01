# Microsoft Sentinel - Hybrid Windows Telemetry

Cloud extension of [Lab 01](../README.md): collect local Active Directory events and investigate them in Sentinel / Defender.

## Architecture

```mermaid
flowchart LR
  DC["DC01 · Windows Server / AD"] --> WIN["Windows Security log"]
  WIN --> AMA["Azure Monitor Agent"]
  AR["Azure Arc"] -. Manages agent .-> AMA
  DCR["Data Collection Rule"] -. Filters events .-> AMA
  AMA --> LAW["Log Analytics · SecurityEvent"]
  LAW --> SIEM["Sentinel"]
  SIEM --> UI["Defender portal"]
```

DC01 remains on the local host. Arc manages the agent; AMA collects events according to the DCR.

## Reproduce

- [Cloud Quick Start](QUICKSTART.md): deployment, cost controls and cleanup.
- [Collection filter](config/security-events.xpath) and [ingestion checks](queries/validate-ingestion.kql).
- [DET-001 investigation](det-001.md), [DET-002 investigation](../detections/det-002.md) and [DET-003 investigation](../detections/det-003.md).
- [Troubleshooting](troubleshooting.md) and [evidence index](evidence/README.md).

## Status

Hybrid ingestion validated; DET-001 through DET-003 produced four observed incidents in total. Other live detections are tracked in the [lab roadmap](../README.md). This is a selective lab collection policy, not a production SOC baseline.
