# Sentinel Evidence

Initial ingestion, 2026-12-27: Arc, AMA and the DCR were configured; the operator reported 41 SecurityEvent records. No raw initial query export was retained.

## DET-001

See the [investigation](../det-001.md) for results and incident status.

| Screenshot | Evidence |
|---|---|
| [01](01-windows-security-event-xpath-validation.webp) | Local XPath validation |
| [02](02-sentinel-event-4625-ingestion.webp) | First 4625 received in Azure |
| [03](03-sentinel-event-4625-analysis.webp) | Substatus and ingestion delay |
| [04](04-det001-windows-brute-force-simulation.webp) | Local failures and lockout |
| [05](05-det001-sentinel-brute-force-events.webp) | Cloud event sequence |
| [06](06-det001-kql-detection-result.webp) | KQL correlation |
| [07](07-det001-incident-created.webp) | Incident created |
| [08](08-det001-alert-investigation.webp) | Alert details |
| [09](09-det001-incident-resolved.webp) | Closure |

## DET-002

See the [investigation](../../detections/det-002.md).

| Screenshot | Evidence |
|---|---|
| [10](10-det002-kql-password-spraying-result.webp) | KQL correlation |
| [11](11-det002-incident-created.webp) | Incident and grouped alerts |

## DET-003

See the [investigation](../../detections/det-003.md).

| Screenshot | Evidence |
|---|---|
| [12](12-det003-kql-success-after-failures-result.webp) | KQL correlation |
| [13](13-det003-incident-created.webp) | Incident created |
| [14](14-det003-incident-resolved.webp) | Incident graph and closure |

## DET-004

See the [investigation](../../detections/det-004.md).

| Screenshot | Evidence |
|---|---|
| [15](15-det004-kql-privileged-group-change-result.webp) | Membership addition and removal |
| [16](16-det004-incident-created.webp) | High alert and triggering event |
| [17](17-det004-incident-resolved.webp) | Incident graph and closure |

## Final incident overview

[18](18-finals-dets.webp): six closed cases across all four detections, classified Benign Positive / Security Testing.

Before sharing, review screenshots for analyst email, tenant/subscription and resource IDs, unrelated identities and secrets. No additional screenshot is needed for routine configuration steps.
