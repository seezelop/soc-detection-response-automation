# Azure ingestion and detection evidence

Reference session: 2026-12-27. This is a textual record of the lab operator's reported and observed setup checks; it is not an exported Azure log or a CI test report.

| Check | Result |
|---|---|
| Sentinel trial activation | Confirmed in portal |
| Workspace connected to Defender | Confirmed in portal |
| Arc agent services running | Confirmed in Windows PowerShell |
| Arc server connected | Confirmed by lab operator |
| DCR wizard validation | Passed; DC01 selected; Custom events |
| AMA extension installation | Confirmed by lab operator |
| SecurityEvent count (last 24 hours requested in guide) | 41, reported by lab operator |
| Recent events and grouped counts queries | Reported successful; individual results not recorded here |
| Live detection rules and incidents | See the subsequent DET-001 record below |

Initial count query:

```kql
SecurityEvent
| count
```

The reported result was 41. The exact execution timestamp, individual EventID counts, raw rows and full cloud schema were not retained for this record. No initial-session screenshot or fabricated JSON is included. The live count is not a regression-test expectation: it will differ on another machine or time range.

## Optional evidence for community contributions

Collect a minimal redacted screenshot or query export only if useful: connected Arc resource, AMA provisioning, DCR configuration, count and grouped event distribution. Hide email addresses, tenant/subscription IDs, resource IDs, account secrets, personal machine names, domain-specific SID values and any unrelated identity/IP data before publication. Never publish raw cloud telemetry or the personalized onboarding script.

Record the UTC query time/range, source machine, query, result, and limitations. These details allow others to repeat the check without needing to reproduce the number 41.

## DET-001 follow-up (2026-12-28 and 2026-12-29 local time)

See the [cloud investigation](../det-001.md) for event counts, observed incident and variant-specific limitations. The following nine image files are present in the PR branch. The descriptions reflect the intended evidence; review the images for personal details before publishing to a wider audience.

| Filename | Evidence |
|---|---|
| [01-windows-security-event-xpath-validation.webp](01-windows-security-event-xpath-validation.webp) | Local XPath validation; 497 success and 3 failure records in the selected 500 |
| [02-sentinel-event-4625-ingestion.webp](02-sentinel-event-4625-ingestion.webp) | First wrong-password event received in Azure |
| [03-sentinel-event-4625-analysis.webp](03-sentinel-event-4625-analysis.webp) | Wrong-password substatus, loopback and initial ingestion delay |
| [04-det001-windows-brute-force-simulation.webp](04-det001-windows-brute-force-simulation.webp) | Finance account failures and lockout |
| [05-det001-sentinel-brute-force-events.webp](05-det001-sentinel-brute-force-events.webp) | Seven cloud events, including lockout and later blocked attempt |
| [06-det001-kql-detection-result.webp](06-det001-kql-detection-result.webp) | Query correlation |
| [07-det001-incident-created.webp](07-det001-incident-created.webp) | Defender incident 1 |
| `08-det001-alert-investigation.webp` | HR account, DC01 and five attempts; mask assigned analyst email |
| `09-det001-incident-resolved.webp` | Closure evidence; classification must be checked separately |

Choose a compact subset for publication. Configuration wizard screenshots are unnecessary; document settings as text. Do not publish a screenshot of the alert with the analyst's email visible. The operator subsequently provided a Cases overview showing incident 1 Closed and incident 2 New, both Medium severity. The operator reported that incident 2 resulted from the tuned-rule retest. That overview was reviewed separately, not added as an additional repository image. It does not establish the individual alert's target identity or query results.
