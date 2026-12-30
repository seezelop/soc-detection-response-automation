# Troubleshooting the hybrid Sentinel lab

## Personal account opens the wrong tenant

Observed during reference deployment: Azure Portal showed Microsoft Services rather than the lab's Entra tenant; Defender returned a sign-in error stating the account did not exist in the selected tenant. The same personal identity could still access the correct lab tenant directly.

From Microsoft Entra ID > Overview, copy your own tenant ID and primary domain. Use the correct tenant-specific URL, replacing the placeholders:

```text
https://portal.azure.com/<your-domain>.onmicrosoft.com
https://security.microsoft.com/?tid=<your-tenant-id>
```

If necessary, use a private browser window and authenticate using the correct account. Verify the tenant name and that your existing lab group and workspace are visible. Do not create a second subscription to resolve a session-selection issue. The reference lab recovered access using these tenant-specific links.

- [Microsoft troubleshooting AADSTS50020](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/app-integration/error-code-aadsts50020-user-account-identity-provider-does-not-exist)
- [Defender tenant-specific URL format](https://learn.microsoft.com/en-us/defender-endpoint/access-mssp-portal)

## Defender Content hub returns to Workspaces

The reference session initially showed Workspaces instead of the catalog. Confirm the workspace is Connected, refresh the page and retry Content hub. If needed, use Microsoft Sentinel > Content management > Content hub in Azure Portal where available. Do not disconnect a working workspace solely to refresh the UI.

## azcmagent is not recognized in PowerShell

A pre-existing PowerShell session may not contain the updated PATH after installation. The reference deployment resolved command execution using the installed executable's full path:

```powershell
& "$env:ProgramFiles\AzureConnectedMachineAgent\azcmagent.exe" show
Get-Service himds, GCArcService, ExtensionService
```

Confirm Connected and the three services Running. If the executable does not exist, inspect installation errors before retrying. A successful MSI installation does not itself prove successful Arc registration.

## No SecurityEvent data

1. Verify DC01 is powered on and Arc reports Connected.
2. Confirm AzureMonitorWindowsAgent provisioning succeeded and the DCR is associated with the intended machine and workspace.
3. Check that the required security events are actually being generated and that the DCR filter is correct.

```powershell
$XPath = '*[System[(EventID=4624 or EventID=4625 or EventID=4740 or EventID=4728 or EventID=4729)]]'
Get-WinEvent -LogName Security -FilterXPath $XPath -MaxEvents 10 |
    Select-Object TimeCreated, Id, RecordId
```

This validates the local event selection, not cloud transmission. An empty selection can simply mean there are no matching events. Confirm audit policy and generate a benign authorized test logon if needed.

4. Verify the Windows Security Events via AMA connector is configured, rather than the generic Event table or deprecated connector. Allow time for ingestion.
5. Check the Logs workspace, time picker, network egress and account permissions. Review the [AMA troubleshooting documentation](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-troubleshoot-windows-vm).

## Different data counts

The cloud table is not a replay of the local 16-event CSV. Live counts change over time, and timestamps are generally queried in UTC. Compare the selected time range and source before interpreting results. Do not assume a nonzero count means all five event types or detection fields are present.

## SecurityEvent ingestion or scheduled alert is not immediately visible

The reference deployment initially displayed only historical 4624 events. Check `Heartbeat`, the local event log, effective XPath, and the last event's generation and ingestion timestamps. A first wrong-password event took approximately 9m48s to arrive; later events in a separate test arrived within about 25–42s. Do not reinstall working agents merely because a single recent query returns nothing.

For DET-001, the wide diagnostic query returned both target accounts. The temporary one-hour, account-specific rule generated incident 1. The original ingestion-age gate was removed during diagnosis, but its role in the earlier absence of alerts was not conclusively established. In Defender Cases, remove restrictive priority filters and refresh; the observed incident had priority 2, below the prior 15–100 filter. The Rule runs preview stated that run history becomes visible 90 minutes after completion; this is not detection latency.

- [Analytic rule execution monitoring](https://learn.microsoft.com/en-us/azure/sentinel/monitor-optimize-analytics-rule-execution)
- [Ingestion delay](https://learn.microsoft.com/en-us/azure/sentinel/ingestion-delay)
- [Defender AlertInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertinfo-table) for incident-associated Sentinel alerts in Advanced hunting.
