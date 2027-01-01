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
- [DET-001](det-001.md), [DET-002](../detections/det-002.md), [DET-003](../detections/det-003.md) and [DET-004](../detections/det-004.md) investigations.
- [Troubleshooting](troubleshooting.md) and [evidence index](evidence/README.md).

## Status

Hybrid ingestion and all four detections validated. On 2027-01-01, [six observed incidents were closed](evidence/18-finals-dets.webp) as Benign Positive / Security Testing. This is a selective lab collection policy, not a production SOC baseline.
