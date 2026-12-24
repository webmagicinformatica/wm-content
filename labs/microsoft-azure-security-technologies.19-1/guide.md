# Lab: Automate a Sentinel incident with an automation rule and a playbook

**Goal:** make Microsoft Sentinel handle a new incident on its own: an automation rule assigns an owner, adds a tag and runs a playbook that writes a comment on the incident.

**Where and cost:** the Microsoft Defender portal and the Azure portal, in your lab subscription. About 30 minutes, plus waits for the rule to fire. A Consumption Logic App costs fractions of a cent per run; check the current Azure Logic Apps pricing page.

**Before you start:** continue with `law-sc500-sentinel` from the Sentinel onboarding lab, with the **Azure Activity** connector sending data. You are Owner of the subscription (Owner is needed to grant Sentinel permissions on a resource group).

## Create the playbook

1. In the [Azure portal](https://portal.azure.com), search for **Logic apps** and select **+ Add**. Choose **Consumption** (multi-tenant).
2. **Resource group:** `rg-sc500-labs`, **Logic App name:** `pb-sc500-comment`, **Region:** East US. Select **Review + create > Create**, then **Go to resource**.
3. Open **Settings > Identity**. On **System assigned**, set **Status** to **On** and select **Save**.
4. Open **Development Tools > Logic app designer** and select **Add a trigger**. Search for **Microsoft Sentinel** and choose **Microsoft Sentinel incident**.
5. When asked for a connection, choose **Connect with managed identity**, give it the name `sentinel-mi`, and select **Create new**.
6. Select **+ (Insert a new step) > Add an action**, search for **Microsoft Sentinel** and choose **Add comment to incident (V3)**.
7. Fill in: **Incident ARM id:** select the dynamic content **Incident ARM ID** from the trigger. **Incident comment message:** `Triaged automatically by pb-sc500-comment.`
8. Select **Save**.

You can also start from a template: in the Defender portal, **Microsoft Sentinel > Configuration > Automation > Playbook templates** lists ready-made playbooks.

## Give the playbook's identity a role

9. Open **Resource groups > rg-sc500-labs > Access control (IAM) > Add > Add role assignment**.
10. **Role:** `Microsoft Sentinel Responder`. **Assign access to:** Managed identity, **Members:** select the Logic App `pb-sc500-comment`. Select **Review + assign**.

Responder lets the playbook read and update incidents, including adding comments, in the workspace that lives in this resource group.

## Let Sentinel run playbooks in the resource group

11. In the Defender portal, go to **System > Settings > Microsoft Sentinel**, select your workspace, and open **Playbook permissions** (in the Azure portal: **Microsoft Sentinel > Configuration > Settings > Settings tab > Playbook permissions**).
12. Select **Configure permissions**, tick `rg-sc500-labs`, and select **Apply**.

This gives Sentinel's own service account the **Microsoft Sentinel Automation Contributor** role on the resource group, so that automation rules can run any playbook in it.

## Create the analytics rule

13. In the Defender portal, go to **Microsoft Sentinel > Configuration > Analytics > + Create > Scheduled query rule**.
14. **General:** **Name:** `SC500 tag change`, **Severity:** Low. Select **Next**.
15. **Set rule logic:** use this query, and set **Run query every** to 5 minutes and **Lookup data from the last** to 1 hour. Activity log records can arrive several minutes late; the `ingestion_time()` filter picks up each record once, in the first run after it arrives:

    ```kusto
    AzureActivity
    | where ingestion_time() > ago(5m)
    | where OperationNameValue contains "tags/write"
    | project TimeGenerated, Caller, ResourceGroup, OperationNameValue
    ```

16. On **Incident settings**, keep **Create incidents from alerts triggered by this analytics rule** on. Finish the wizard with **Review + create > Save**.

## Create the automation rule

17. Go to **Microsoft Sentinel > Configuration > Automation > + Create > Automation rule**.
18. **Name:** `SC500 triage tag change`. **Trigger:** When incident is created. **Conditions:** **Analytic rule name** contains `SC500 tag change`.
19. **Actions**, in this order:
    - **Assign owner:** yourself.
    - **Add tags:** `sc500-lab`.
    - **Run playbook:** `pb-sc500-comment`. If it is greyed out, the playbook permissions from the earlier step are missing.
20. Keep **Order** at the default and select **Apply**.

## Trigger an incident

21. In Cloud Shell, add a tag to the resource group with the Tags API, which records a `Microsoft.Resources/tags/write` operation:

    ```bash
    RG_ID=$(az group show -n rg-sc500-labs --query id -o tsv)
    az tag update --resource-id $RG_ID --operation Merge --tags purpose=sc500-auto
    ```

22. Wait 15 to 30 minutes: the activity log needs time to arrive, the rule runs every 5 minutes, and the Defender portal can take a few more minutes to run automation.
23. Open **Investigation & response > Incidents & alerts > Incidents** and find the incident from **SC500 tag change**. Check the **Assigned to** field (you), the tag `sc500-lab`, and the **Activity log** or comments, which show the comment from the playbook. If the comment is missing, open the Logic App's **Run history** to see whether it ran and why it failed.

## Check your work

A new incident shows you as the owner, the `sc500-lab` tag, and the comment `Triaged automatically by pb-sc500-comment.`

## Clean up

1. In **Analytics**, disable and delete `SC500 tag change`. In **Automation**, delete `SC500 triage tag change`.
2. Delete the Logic App `pb-sc500-comment` and its `sentinel-mi` API connection (**Resource groups > rg-sc500-labs**, type **API Connection**).
3. Remove the test tag: `az tag update --resource-id $(az group show -n rg-sc500-labs --query id -o tsv) --operation Delete --tags purpose=sc500-auto`.
4. In **Resource groups > rg-sc500-labs > Access control (IAM) > Role assignments**, remove the Microsoft Sentinel Responder assignment of the deleted playbook (it now shows as an unknown identity), and the Microsoft Sentinel Automation Contributor assignment for Microsoft Sentinel if you no longer run playbooks here.
5. If you no longer need Sentinel, disconnect the workspace in the Defender portal and delete it:

   ```bash
   az monitor log-analytics workspace delete -g rg-sc500-labs -n law-sc500-sentinel --yes --force true
   ```

   Also delete the Azure Activity policy assignment and diagnostic setting if you kept them from the onboarding lab.
