# Lab: Collect Syslog and a custom log file into Microsoft Sentinel with the Azure Monitor Agent, and assign Sentinel roles

**Goal:** send a Linux VM's authentication Syslog and an application's own log file to a Sentinel workspace with one data collection rule (DCR), store the file in a custom table you create, query both, and give a colleague read-only Sentinel access.

**Where and cost:** Azure Cloud Shell (Bash), the Azure portal and the Microsoft Defender portal, in your lab subscription. About 45 minutes. A `Standard_B1s` VM costs about a US cent an hour. The lab ingests a few kilobytes into the workspace: that costs a fraction of a cent (check the current Microsoft Sentinel and Log Analytics pricing). Delete the VM and DCR the same day.

**Before you start:** you did the Sentinel onboarding lab of this section. If you deleted its workspace, create `law-sc500-sentinel` in `rg-sc500-labs` (East US) again and add Microsoft Sentinel to it, as that lab shows. The test user `sc500-user` from the Entra lab exists. You are Owner of the subscription.

## Create a VM and a custom table

1. In Cloud Shell, create a small VM with no inbound access:

   ```bash
   RG=rg-sc500-labs
   WS=law-sc500-sentinel
   az vm create -g $RG -n vm-sc500-log --image Ubuntu2404 --size Standard_B1s \
     --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard --nsg-rule NONE
   ```

   The VM gets a public IP only for outbound traffic: new virtual networks have private subnets by default (no default outbound access), and the agent needs to reach Azure endpoints. `--nsg-rule NONE` leaves no inbound rule open; you manage the VM with Run Command.

2. Create a custom table for the application's log file. Tables fed from text files need `TimeGenerated` and `RawData`; custom table names end in `_CL`:

   ```bash
   az monitor log-analytics workspace table create -g $RG --workspace-name $WS -n SC500App_CL \
     --columns TimeGenerated=datetime RawData=string FilePath=string Computer=string
   az monitor log-analytics workspace table show -g $RG --workspace-name $WS -n SC500App_CL --query "{plan:plan, retention:retentionInDays}"
   ```

   The table uses the **Analytics** plan by default, which Sentinel analytics rules can query.

## Create one DCR with two data sources

3. In the portal, open **Monitor > Settings > Data Collection Rules > + Create**:
   - **Rule name:** `dcr-sc500-linux`; **Resource group:** `rg-sc500-labs`; **Region:** East US; **Platform type:** **Linux**
   - If it asks for a **Data collection endpoint**, create one named `dce-sc500` in East US and select it (text file collection has needed one in some configurations).
4. **Resources > + Add resources**: select `vm-sc500-log`. Adding a VM installs the **Azure Monitor Agent** on it and gives it a system-assigned identity.
5. **Collect and deliver > + Add data source**:
   - **Data source type:** **Linux Syslog**. Set **LOG_AUTH** and **LOG_AUTHPRIV** to **LOG_INFO** and every other facility to **none**. **Destination:** Azure Monitor Logs, workspace `law-sc500-sentinel`. Select **Add data source**.
6. **+ Add data source** again:
   - **Data source type:** **Custom Text Logs** (it may be called **Custom text logs** or **Text logs**). **File pattern:** `/var/log/sc500app.log`. **Table name:** `SC500App_CL`. **Transform:** `source`. **Destination:** the same workspace.
7. Select **Review + create** > **Create**.

Collecting only the facilities and levels you need keeps cost down; collecting everything at `LOG_DEBUG` is the classic mistake.

## Generate events

8. Write an authentication event and two application lines on the VM (the file must exist for the agent to pick it up):

   ```bash
   az vm run-command invoke -g $RG -n vm-sc500-log --command-id RunShellScript --scripts \
     "logger -p auth.warning 'sc500 test: failed sudo attempt by labuser'" \
     "touch /var/log/sc500app.log; chmod 644 /var/log/sc500app.log" \
     "echo \"\$(date -Is) login failed user=bob ip=203.0.113.7\" >> /var/log/sc500app.log" \
     "echo \"\$(date -Is) login ok user=asha ip=198.51.100.4\" >> /var/log/sc500app.log"
   ```

   The first data can take 10 to 20 minutes to arrive after the agent installs. Run the command once more after 10 minutes so there are new lines after the agent started watching the file.

## Query both in Sentinel

9. Open the Microsoft Defender portal (`security.microsoft.com`) > **Investigation & response > Hunting > Advanced hunting** (or the workspace's **Logs** in the Azure portal) and run:

   ```kusto
   Syslog
   | where TimeGenerated > ago(1h)
   | where Facility in ("auth", "authpriv")
   | project TimeGenerated, Computer, Facility, SeverityLevel, SyslogMessage
   ```

   Your `sc500 test: failed sudo attempt` line appears with severity `warning`.
10. Parse the custom log at query time:

    ```kusto
    SC500App_CL
    | where TimeGenerated > ago(1h)
    | parse RawData with * "login " outcome " user=" user " ip=" ip
    | project TimeGenerated, outcome, user, ip
    ```

    You see `failed bob 203.0.113.7` and `ok asha 198.51.100.4`. In production you'd move the parsing into the DCR's transformation so the table has real columns.

11. Note how Sentinel connectors use the same mechanism: the **Syslog via AMA** and **Common Event Format (CEF) via AMA** connectors (from the **Syslog** and **Common Event Format** content hub solutions) create DCRs like this one. CEF devices send to a Linux log forwarder VM that runs the agent; Windows Security events use **Windows Security Events via AMA** with a DCR that picks event sets.

## Assign Sentinel roles

12. Give `sc500-user` read-only Sentinel access on the workspace's resource group:

    ```bash
    USER_ID=$(az ad user list --filter "startswith(userPrincipalName,'sc500-user')" --query "[0].id" -o tsv)
    az role assignment create --assignee-object-id $USER_ID --assignee-principal-type User \
      --role "Microsoft Sentinel Reader" --scope $(az group show -n $RG --query id -o tsv)
    ```

    The other built-in roles: **Microsoft Sentinel Responder** (also manage incidents), **Microsoft Sentinel Contributor** (also create rules and workbooks), **Microsoft Sentinel Automation Contributor** (for Sentinel to run playbooks) and **Logic App Contributor** for playbook authors.

## Check your work

- `Syslog` has your auth warning, and `SC500App_CL` has both application lines.
- `dcr-sc500-linux` has two data sources and `vm-sc500-log` as a resource.
- `sc500-user` has **Microsoft Sentinel Reader** on `rg-sc500-labs`.

## Clean up

13. Delete the VM's resources, the DCR and the role assignment. Keep the workspace and table if you continue with section 19's lab; otherwise delete the workspace too.

    ```bash
    az role assignment delete --assignee $USER_ID --role "Microsoft Sentinel Reader" --scope $(az group show -n $RG --query id -o tsv)
    az vm delete -g $RG -n vm-sc500-log --yes
    az network nic delete -g $RG -n vm-sc500-logVMNic
    az network public-ip delete -g $RG -n vm-sc500-logPublicIP
    az network nsg delete -g $RG -n vm-sc500-logNSG
    az disk list -g $RG --query "[?starts_with(name,'vm-sc500-log')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
    ```

    In the portal, delete `dcr-sc500-linux` (and `dce-sc500` if you created it) under **Monitor > Data Collection Rules** / **Data Collection Endpoints**. If `az vm create` made a VNet `vm-sc500-logVNET`, delete it too.

## Troubleshooting

- **No Syslog rows after 20 minutes:** check the VM's **Extensions** for `AzureMonitorLinuxAgent` with **Provisioning succeeded**, and that the DCR lists the VM under **Resources**.
- **No `SC500App_CL` rows:** the agent only sends lines written after it started watching the file; add new lines. The table name in the DCR must match exactly, including `_CL`.
- **`table create` fails:** custom table names must end in `_CL`, and `TimeGenerated` is required.
