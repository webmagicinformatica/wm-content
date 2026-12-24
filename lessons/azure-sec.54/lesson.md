# Collecting syslog, CEF and Windows Security events with the Azure Monitor Agent and data collection rules

Your firewalls, proxies and Linux servers all speak syslog. Your domain controllers write Windows Security events. Some branch offices already funnel their Windows events to a central collector. Microsoft Sentinel can take all of it, through one agent, the **Azure Monitor Agent (AMA)**, and one configuration object, the **data collection rule (DCR)**.

## AMA and data collection rules

- The **Azure Monitor Agent** runs on Azure VMs, Virtual Machine Scale Sets and **Azure Arc-enabled servers** (so on-premises and other-cloud machines need the Azure Arc agent first).
- A **data collection rule** says **what** to collect, **from which machines** (DCR associations) and **to which workspace and table**.
- A DCR can include a **transformation**: a KQL statement that filters rows or removes columns before the data is stored, for example `source | where SeverityLevel != "info"`.

The **legacy Log Analytics agent (MMA/OMS)** retired on **31 August 2024**. Connectors that used it ("Syslog (legacy)", "CEF via Legacy Agent", "Security Events via Legacy Agent") must be replaced by their AMA versions.

Deploying the agent and creating DCRs needs roles such as **Virtual Machine Contributor** or **Azure Connected Machine Resource Administrator** (to install the agent) and **Monitoring Contributor** (to create or edit DCRs).

## Syslog via AMA

For Linux machines' own logs. In the **Syslog via AMA** connector, select **Create data collection rule**, pick the machines, then choose a **minimum log level per facility** (for example `auth` at `LOG_DEBUG`, `daemon` at `LOG_WARNING`). A level includes everything more severe: choosing `LOG_ERR` also collects `LOG_CRIT`, `LOG_ALERT` and `LOG_EMERG`. Data lands in the **Syslog** table.

## CEF via AMA

Appliances such as firewalls send **Common Event Format (CEF)** messages, which are syslog messages with a structured payload. You can't install an agent on the appliance, so you build a **Linux log forwarder**:

1. Create a Linux VM (or an Azure Arc-enabled Linux server) with `rsyslog` or `syslog-ng`.
2. In the **Common Event Format (CEF) via AMA** connector, create a DCR that targets the forwarder. The agent is installed for you.
3. Run the installation script from the connector page on the forwarder. It configures the daemon and opens **port 514** on **TCP and UDP**:

```bash
sudo wget -O Forwarder_AMA_installer.py https://raw.githubusercontent.com/Azure/Azure-Sentinel/master/DataConnectors/Syslog/Forwarder_AMA_installer.py && sudo python3 Forwarder_AMA_installer.py
```

4. Point the appliances at the forwarder on port 514. CEF data lands in the **CommonSecurityLog** table.

Don't use the same facility for both syslog and CEF in your DCRs, or the same messages can be ingested twice. For appliances on the internet side, configure the daemon for TLS.

## Windows Security Events via AMA

The **Windows Security Events via AMA** connector creates a DCR for Windows machines. Choose an **event set**:

| Event set | What it collects |
|---|---|
| **All** | Every Windows Security and AppLocker event |
| **Common** | A standard set for auditing and investigation |
| **Minimal** | A small set that can indicate threats, for lower cost |
| **Custom** | Exactly the events you choose, with **XPath** queries |

A custom XPath example: `Security!*[System[(EventID=4624 or EventID=4625)]]` collects successful and failed logons. Data lands in the **SecurityEvent** table.

## Windows Forwarded Events and WEF

**Windows Event Forwarding (WEF)** sends events from many Windows machines to a **Windows Event Collector** server, into its **ForwardedEvents** channel. Install AMA on the collector, then use the **Windows Forwarded Events** connector to create a DCR that reads that channel. Data lands in the **WindowsEvent** table. This suits environments where you can't put an agent on every machine.

## Checking the data

```kusto
Heartbeat | summarize LastSeen = max(TimeGenerated) by Computer
Syslog | summarize count() by Facility, SeverityLevel
CommonSecurityLog | where TimeGenerated > ago(1h) | summarize count() by DeviceVendor, DeviceProduct
SecurityEvent | where EventID == 4625 | summarize count() by Account
```

Logs can take up to about 20 minutes to appear the first time. On the forwarder, `sudo systemctl status azuremonitoragent.service` checks the agent.

## Worked example

Contoso has two firewalls, ten Linux web servers and twenty Windows servers, plus a branch office that already uses WEF.

1. Linux web servers: a **Syslog via AMA** DCR collecting `auth` and `authpriv` at `LOG_INFO` and above.
2. Firewalls: a Linux forwarder `vm-logfwd01` with a **CEF via AMA** DCR on the `local4` facility only, the installer script run, and both firewalls sending to `10.0.5.4:514`.
3. Windows servers: a **Windows Security Events via AMA** DCR with the **Common** set, plus a transformation that drops noisy event 4688 for one service account.
4. Branch office: AMA on the WEF collector and a **Windows Forwarded Events** DCR.
5. Checks: `Heartbeat` shows all machines; `CommonSecurityLog` shows both firewall products.

## Try it

1. Create a small Linux VM in a test resource group.
2. Install the **Syslog** solution and open **Syslog via AMA**; create a DCR for the VM with `auth` at `LOG_DEBUG`.
3. On the VM, run `logger -p auth.warning "test from lab"`, wait, then query `Syslog | where SyslogMessage has "test from lab"`.
4. Clean up: delete the DCR, the VM and the resource group.

## Exam tips

- New collection uses **AMA plus a DCR**; the Log Analytics agent retired on **31 August 2024**.
- **CEF** from appliances goes through a **Linux forwarder** on port **514**, into **CommonSecurityLog**.
- **Windows Security Events via AMA** uses event sets **All, Common, Minimal, Custom (XPath)** into **SecurityEvent**; WEF collectors use **Windows Forwarded Events** into **WindowsEvent**.
- Use a DCR **transformation** to filter data before ingestion and cut cost.

## Key terms

- **DCR**: data collection rule, what to collect and where to send it.
- **Log forwarder**: a Linux machine that receives syslog and CEF from appliances.
- **XPath**: the query language for selecting Windows events in a custom set.
