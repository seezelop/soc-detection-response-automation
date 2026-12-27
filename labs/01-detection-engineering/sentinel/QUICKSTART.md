# Quick Start: Microsoft Sentinel with a local Windows Server

This guide reproduces the hybrid ingestion phase using your own Azure subscription and an isolated Windows lab. If you only want to practice KQL without cloud resources, use the [local Quick Start](../../../QUICKSTART.md).

## 1. Prerequisites and costs

- A Windows Server machine you control (the reference lab uses Windows Server 2025 Evaluation, DC01, on KVM/libvirt NAT).
- Local administrator access, Windows Security auditing for the scenarios you want to observe, internet egress, working DNS and correct system time.
- An Azure subscription, an Entra tenant, MFA and permissions to create resources, add Sentinel, onboard Arc and configure data collection. The reference deployment used the subscription Owner for initial setup; use scoped permissions when feasible.
- No public inbound ports or Azure-hosted VMs are required for this design.

Check current offers and pricing before deployment. An eligible new Azure free account includes USD 200 credit over 30 days; the separate Sentinel trial covers eligible Analytics-plan ingestion and Sentinel analysis up to 10 GB/day for 31 days from enablement, subject to conditions. These periods overlap rather than extend each other. Other services, overages and retention settings may incur costs. Do not upgrade to pay-as-you-go just to follow this guide. Review [Azure free account charges](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/avoid-charges-free-account) and [Sentinel billing](https://learn.microsoft.com/en-us/azure/sentinel/billing).

Use a dedicated resource group. Monitor Azure Cost Management and remaining credits, where available. Budgets are notifications, not hard spending limits; an optional [daily ingestion cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) is not an exact hard limit and can interrupt security visibility. Keep the default retention for this short exercise unless you have a reason to change it. Plan cleanup before the earlier of your trial/credit expiration or departure from the lab.

## 2. Create the Azure resources

In [Azure Portal](https://portal.azure.com), sign in to the tenant that owns your subscription. Use your own tenant and subscription IDs, never those of another lab.

| Setting | Example |
|---|---|
| Resource group | rg-soc-sentinel-lab |
| Log Analytics workspace | law-soc-sentinel-lab |
| Region | East US |
| Arc server | DC01 (existing local machine) |
| Collection rule | dcr-soc-windows-security |

Choose a supported region; the reference lab used East US consistently. Names are examples and can be adapted to your environment.

1. Search for Resource groups, select Create and create the dedicated group.
2. Search for Log Analytics workspaces, select Create and choose that group, workspace name and region.
3. Search for Microsoft Sentinel, select Create/Add and select the existing workspace. Confirm activation and record your own trial dates.
4. Open [Microsoft Defender](https://security.microsoft.com). If required, choose Connect a workspace, select the existing workspace, set it as primary and finish. Confirm Connected under Settings > Microsoft Sentinel > Workspaces. If your account opens the wrong directory, see [troubleshooting](troubleshooting.md).

The Defender portal is the operations interface for Sentinel; a separate Defender XDR or E5 license is not required to use Sentinel there. Azure still manages the underlying resources. Review the current [Sentinel onboarding guide](https://learn.microsoft.com/en-us/azure/sentinel/quickstart-onboard) as portal labels can change.

## 3. Register the local server with Azure Arc

In Azure Portal, open Azure Arc > Infrastructure > Machines > Onboard/Create > Onboard existing machines.

- Select your subscription, lab resource group, East US (or your selected region), Windows.
- Disable automatic SQL Server connection; leave TPM-backed identity preview off for this reference VM; keep automatic agent upgrades enabled.
- Select Public endpoint, leave proxy and Arc gateway empty when internet access is direct.
- Leave optional Azure Monitor Insights and other management services off.
- Optional tags: Project=soc-detection-response-automation, Environment=lab, Purpose=detection-engineering.

Generate and download the PowerShell onboarding script from your own portal. Review the tenant, subscription, group, endpoints and options. The script can contain deployment-specific identifiers; do not publish it. On DC01, open PowerShell as administrator. Check initial connectivity:

```powershell
hostname
Test-NetConnection login.microsoftonline.com -Port 443
Test-NetConnection management.azure.com -Port 443
Test-NetConnection gbl.his.arc.azure.com -Port 443
```

These are initial probes, not a full network requirements test. Review the [Arc network requirements](https://learn.microsoft.com/en-us/azure/azure-arc/servers/network-requirements) for the complete endpoint list. No inbound firewall exceptions are needed for the agent's outbound communication.

Copy the reviewed script to the server (for example, C:\Lab\OnboardingScript.ps1) and execute in an elevated PowerShell session:

```powershell
cd C:\Lab
.\OnboardingScript.ps1
```

If the downloaded script is blocked, review it first, then use Unblock-File on that specific file; if permitted by your lab policy, use RemoteSigned at Process scope only. Do not bypass organizational execution policies. Complete the interactive sign-in and MFA for your tenant.

Validate:

```powershell
& "$env:ProgramFiles\AzureConnectedMachineAgent\azcmagent.exe" show
Get-Service himds, GCArcService, ExtensionService
```

Expected: Agent Status Connected, services Running, server listed as connected under Azure Arc > Machines. See the [Arc script onboarding guide](https://learn.microsoft.com/en-us/azure/azure-arc/servers/onboard-portal).

## 4. Install the Sentinel solution and configure collection

In Microsoft Defender, go to Microsoft Sentinel > Content management > Content hub. Find and install the Microsoft Windows Security Events solution into your lab workspace. Open Configuration > Data connectors > Windows Security Events via AMA. Do not configure the deprecated Legacy Agent connector.

Choose Create data collection rule:

1. Basic: name, subscription, resource group from step 2.
2. Resources: select only the Arc server DC01; check the selected resource list before creating. The wizard also uses a system-assigned managed identity and installs AMA if absent.
3. Collect: select Custom and paste the expression from [security-events.xpath](config/security-events.xpath), then select Add.
4. Review + create: confirm only the intended machine is listed and Custom collection is selected. Create the rule.

The filter collects 4624 (success), 4625 (failure), 4740 (account lockout), 4728 (global security group member added) and 4729 (removed) only. This is a narrow learning filter, not a production recommendation. The Windows Security Events via AMA connector routes events to the SecurityEvent table; a generic Windows event collection rule can route to a different table.

Wait for Azure Arc > DC01 > Extensions to show AzureMonitorWindowsAgent with a successful provisioning state. The connector may take time to show received data. See [Microsoft Windows agent connector guidance](https://learn.microsoft.com/en-us/azure/sentinel/connect-services-windows-based).

## 5. Validate telemetry before detections

Keep the VM running. In Azure Portal > Log Analytics workspace > Logs, choose the last 24 hours and execute each block of [validate-ingestion.kql](queries/validate-ingestion.kql) individually. A nonzero record count from the intended server is the initial milestone. The total varies with activity and time. Verify the EventID values and relevant fields against Windows Event Viewer; do not assume every scenario event is already present or that historical local logs will be backfilled. Newly generated events are the most reliable basis for validation.

Do not treat ingestion success as detection success. Test the four detection queries separately with recent authorized lab events, validate their schema and timing, then implement analytics rules. Those steps are tracked as pending in this iteration.

## 6. Cleanup when finished

Cleanup is a documented procedure, not yet performed in the reference deployment.

1. Export only sanitized configuration, queries, and necessary evidence. Do not commit raw event exports or tenant-specific onboarding scripts.
2. Remove the lab DCR association from DC01 and remove the lab DCR. Verify there are no other lab collection rules still collecting unwanted data.
3. In Azure Arc, remove the Azure Monitor extension and any other extensions from this lab server while it is connected. Wait for removal to complete.
4. Disconnect the Connected Machine agent on DC01 using its full path and the disconnect command. Complete authentication if required. This guide applies to a local KVM VM registered as an Arc-enabled server, not an Azure Local VM.

```powershell
& "$env:ProgramFiles\AzureConnectedMachineAgent\azcmagent.exe" disconnect
```

5. Uninstall Azure Connected Machine Agent from Windows when no longer needed. See the [official extension removal and uninstall procedure](https://learn.microsoft.com/en-us/azure/azure-arc/servers/uninstall-agent).
6. Verify the group contains only disposable resources belonging to this exercise; remove Sentinel and delete the dedicated resource group, workspace and remaining lab resources. Resource deletion can remove stored data and configuration. Check for retained/deleted workspaces or resources in other groups and review Cost Management and credits for residual costs. Do not delete your subscription or unrelated resources indiscriminately.

The local Windows Server and Kusto exercises can continue independently of the cloud resources.
