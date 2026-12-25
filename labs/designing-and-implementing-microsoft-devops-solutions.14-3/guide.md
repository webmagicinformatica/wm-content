# Lab: Inspect CPU, memory, disk and network with VM insights and KQL, and ask Azure Copilot why a VM is busy

## Goal

Turn on VM insights for a small Linux VM, put it under CPU and disk load, and read the infrastructure indicators three ways: the VM insights charts, KQL over the `InsightsMetrics` table, and a natural-language question to Azure Copilot.

## Where and cost

- Azure Cloud Shell and the Azure portal in your subscription.
- About 40 minutes.
- A few US cents: a `Standard_B1s` VM and its public IP cost about a US cent an hour (it may be covered by your account's free services), and VM insights sends a small amount of performance data to Log Analytics (inside the free monthly allowance). Delete everything at the end.

## Before you start

- Lab 01-1 is done. The workspace `law-az401` from lab 14-2 is reused if you kept it; otherwise step 1 creates it.
- Watch the lessons on infrastructure indicators and Azure Monitor in this section.

## Step 1: Create the VM and the workspace

The VM goes into its own resource group so that one command removes it and everything it brings (disk, network card, network). It gets a public IP only for outbound traffic: new virtual networks have private subnets by default (no default outbound access), and the monitoring agent must reach Azure endpoints. `--nsg-rule NONE` leaves no inbound port open; you run commands on it through Run Command.

```bash
LOC=centralindia            # a region near you
az group create --name rg-az401-vm --location $LOC

az vm create --resource-group rg-az401-vm --name az401-vm \
  --image Ubuntu2404 --size Standard_B1s \
  --admin-username azureuser --generate-ssh-keys \
  --public-ip-sku Standard --nsg-rule NONE

az monitor log-analytics workspace show -g rg-az401-labs -n law-az401 --query name -o tsv 2>/dev/null \
  || az monitor log-analytics workspace create -g rg-az401-labs -n law-az401 --location $LOC
```

`az vm create` prints `"powerState": "VM running"`.

If `Standard_B1s` isn't available in your region, the error lists alternatives; `Standard_B2ats_v2` is a similar small size.

## Step 2: Enable VM insights with logs-based metrics

The portal's monitoring setup offers two kinds of performance data: **OpenTelemetry metrics** (sent to an Azure Monitor workspace) and **logs-based metrics** (the classic VM insights data, written to the `InsightsMetrics` table in a Log Analytics workspace). This lab queries `InsightsMetrics`, so you turn on logs-based metrics. The wording of the pages changes often; look for these options.

1. In the portal, open the VM `az401-vm` > **Monitoring** (or **Monitor**) and select **Configure** (or **Enable**).
2. Choose to customise the infrastructure monitoring settings, then:
   - Tick **Log-based metrics** (classic VM insights) and select the workspace `law-az401`. Create a new data collection rule and name it `dcr-az401-vminsights` if you're asked for a name.
   - Untick **OpenTelemetry metrics** if you don't need it (it's the default and would also create an Azure Monitor workspace).
   - Leave **Processes and dependencies (Map)** off.
   - Untick **Enable recommended alerts** (it would create alert rules and an action group).
3. Select **Review + enable** (or **Configure**). Azure installs the **Azure Monitor Agent** extension on the VM and links the data collection rule to it.
4. After 5 to 10 minutes, the VM's insights performance view shows charts for CPU utilisation, available memory, logical disk space and bytes sent and received.

## Step 3: Put the VM under load

Run a CPU burner and a disk write for a few minutes, through Run Command:

```bash
az vm run-command invoke --resource-group rg-az401-vm --name az401-vm --command-id RunShellScript \
  --scripts "nohup timeout 600 sh -c 'while :; do :; done' >/dev/null 2>&1 &" \
            "dd if=/dev/zero of=/tmp/az401.bin bs=1M count=1024 oflag=direct status=none; rm -f /tmp/az401.bin; echo done"
```

The output's `message` contains `done`. The CPU loop keeps running in the background for 10 minutes.

## Step 4: Read the indicators

1. The VM's insights performance view: after a few minutes, the CPU utilisation chart climbs towards 100% (B-series VMs can be throttled once their CPU credits run out, which is itself something to spot). The logical disk charts (IOPS and bytes written) show the spike from `dd`.
2. **Metrics** on the VM shows platform metrics that need no agent: select **Percentage CPU** and add **Disk Write Bytes** and **Network In Total** to the chart. Platform metrics come from the host; guest metrics (like logical disk free space) need the agent.
3. In `law-az401` > **Logs** (KQL mode), run:

   ```kusto
   InsightsMetrics
   | where TimeGenerated > ago(30m)
   | where Namespace == "Processor" and Name == "UtilizationPercentage"
   | summarize avgCpu = avg(Val) by bin(TimeGenerated, 1m), Computer
   | render timechart
   ```

   The chart shows the CPU step up when the load started.
4. Look at memory, disk and network together:

   ```kusto
   InsightsMetrics
   | where TimeGenerated > ago(30m)
   | where (Namespace == "Memory" and Name == "AvailableMB")
       or (Namespace == "LogicalDisk" and Name == "FreeSpacePercentage")
       or (Namespace == "Network" and Name in ("ReadBytesPerSecond", "WriteBytesPerSecond"))
   | summarize avg(Val) by Namespace, Name, bin(TimeGenerated, 5m)
   | order by TimeGenerated desc
   ```

   Each row is one indicator's 5-minute average. Available memory on a 1 GiB VM is low; free disk space is high.

## Step 5: Ask Azure Copilot

1. Open the VM in the portal and select **Copilot** in the top bar.
2. Ask: `Why is CPU high on this VM in the last 30 minutes?` and then `Show me a KQL query for this VM's CPU from VM insights.`
3. Compare its answer and query with yours. Check the table, the filters and the time range before you trust a generated query; run it to confirm.

## Check your work

- The insights performance view for `az401-vm` shows CPU near 100% during the load.
- Your first KQL query renders a time chart with a clear step up; the second returns memory, disk and network rows.
- You can explain the difference between platform metrics (**Metrics**) and guest metrics collected by the agent (`InsightsMetrics`).

## Clean up

Delete the VM's resource group (VM, disk, network card and virtual network) and the data collection rule:

```bash
az group delete --name rg-az401-vm --yes --no-wait
az monitor data-collection rule delete --name dcr-az401-vminsights --resource-group rg-az401-labs --yes
```

If the rule has another name or resource group, find it in **Monitor > Data Collection Rules** and delete it there. If the wizard also created an Azure Monitor workspace, alert rules or an action group, delete them too (**Monitor > Alerts > Alert rules**, **Monitor > Action groups**). Delete `law-az401` if you're done with lab 14-2's queries: `az monitor log-analytics workspace delete -g rg-az401-labs -n law-az401 --yes --force true`.

## Troubleshooting

- **The VM shows as not monitored after enabling:** wait 10 minutes; the agent extension must install and send its first data. Check **Extensions + applications** on the VM for `AzureMonitorLinuxAgent` with status **Provisioning succeeded**.
- **`InsightsMetrics` returns nothing:** logs-based metrics weren't selected (only OpenTelemetry metrics), or the rule sends to another workspace. Open the rule and check its **Data sources** and **Destination**.
- **`az monitor data-collection rule delete` isn't recognised:** run `az extension add --name monitor-control-service`, then retry.
- **Run Command times out:** another Run Command may still be running. Wait a minute and try again.
