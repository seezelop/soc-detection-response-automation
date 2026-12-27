# Initial Azure ingestion validation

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
| Live detection rules and incidents | Not yet validated |

Initial count query:

```kql
SecurityEvent
| count
```

The reported result was 41. The exact execution timestamp, individual EventID counts, raw rows and full cloud schema were not retained for this record. No screenshots or fabricated JSON are included. The live count is not a regression-test expectation: it will differ on another machine or time range.

## Optional evidence for community contributions

Collect a minimal redacted screenshot or query export only if useful: connected Arc resource, AMA provisioning, DCR configuration, count and grouped event distribution. Hide email addresses, tenant/subscription IDs, resource IDs, account secrets, personal machine names, domain-specific SID values and any unrelated identity/IP data before publication. Never publish raw cloud telemetry or the personalized onboarding script.

Record the UTC query time/range, source machine, query, result, and limitations. These details allow others to repeat the check without needing to reproduce the number 41.
