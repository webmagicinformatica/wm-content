# Securing Azure Logic Apps: managed identities, trigger access, secure inputs and outputs, and network isolation

A workflow in **Azure Logic Apps** receives orders over HTTP, looks up the customer in a database and calls a payment API. Its trigger URL was pasted into a team chat. Its HTTP action uses an API key typed into the designer. And anyone who can open the run history can read every customer's card token in the inputs and outputs. Securing a logic app means answering three questions: who can start it, how does it authenticate to other services, and what does its history reveal.

## Consumption or Standard

| | Consumption | Standard |
|---|---|---|
| Hosting | Multitenant, pay per execution | Single-tenant, runs on the App Service-based Functions runtime, one app with many workflows |
| Inbound restrictions | Workflow settings (allowed inbound IP addresses) | App Service **access restrictions**, **private endpoints** |
| Outbound to private resources | Not through your virtual network | **Virtual network integration** |
| Inbound OAuth | **Microsoft Entra ID authorization policies** | Built-in authentication (Easy Auth) on the Request trigger |
| RBAC roles | **Logic App Contributor**, **Logic App Operator** | **Logic Apps Standard Reader**, **Operator**, **Developer**, **Contributor** |

If a workflow must reach private resources or be reachable only privately, choose **Standard**.

## Who can start the workflow

A **Request** trigger has a callback URL that includes a **shared access signature (SAS)** in its query string (`sp`, `sv`, `sig`). Anyone with the URL can call it, so treat the URL as a secret.

- **Regenerate access keys** on a schedule or after exposure; old URLs stop working.
- **Restrict callers by IP.** In Consumption, set **Allowed inbound IP addresses** in workflow settings to specific ranges, or to *Only other Logic Apps*. In Standard, use access restrictions.
- **Require OAuth with Microsoft Entra ID.** In Consumption, add an **authorization policy** with the required **Issuer** and **Audience** claims (and others if you like). A call must present a token that matches every claim in at least one policy. A request can use SAS or OAuth, not both; you can disable SAS entirely with a SAS authentication policy. In Standard, use built-in authentication on the Request trigger.
- **Front it with Azure API Management**, which validates tokens, applies rate limits and calls the workflow, so callers never see the trigger URL.

## How the workflow authenticates

Use a **managed identity** (system-assigned or user-assigned) wherever the connector supports it: the HTTP action, Azure Resource Manager, Key Vault, Storage, Service Bus, SQL and many managed connectors. The identity gets a role on the target, and no password or key is stored in the workflow.

Avoid stored credentials in **API connections**. Where a secret is unavoidable, keep it in **Azure Key Vault** and read it with the Key Vault connector using the managed identity, with secure outputs turned on for that action.

Remember that anyone who can edit a workflow can make it call any endpoint with its identity, so restrict editing rights.

## What the run history reveals

Run history stores the inputs and outputs of every trigger and action. Two controls protect it:

- **Secure inputs** and **Secure outputs**, per trigger or action, hide the data in run history and keep it out of Log Analytics. Actions that use secured outputs have their inputs hidden automatically, but you still turn on secure outputs on them if they produce sensitive data. Built-in actions such as Compose and Parse JSON have limited support, so check what each action hides.
- In Consumption, **restrict calls to get input and output messages from run history** to specific IP ranges, or to `0.0.0.0-0.0.0.0` to block everyone until an administrator lifts it.

## Access and monitoring

- Give operators **Logic App Operator** in Consumption (read, enable and disable workflows) or **Logic Apps Standard Operator** in Standard (start, stop and restart the app, resubmit runs). Neither can edit workflows. Give developers **Logic App Contributor** or **Logic Apps Standard Developer**.
- API connections are separate resources; control who can use or edit them.
- Send **diagnostic logs** to Log Analytics to track runs, failures and trigger calls, and alert on unusual activity.
- Use resource locks on production workflows.

## Worked example

Contoso's order workflow (Consumption) is cleaned up:

1. Regenerate the access keys, so the leaked URL stops working.
2. Add an authorization policy: issuer `https://sts.windows.net/<tenant-id>/`, audience `api://orders-workflow`. Disable SAS, so only Entra ID tokens work.
3. Set allowed inbound IP addresses to the partner's range, 203.0.113.0/24.
4. Replace the API key in the HTTP action with the system-assigned managed identity, which has a role on the payment API's app registration.
5. Turn on secure inputs and outputs for the database lookup and the payment call.
6. Restrict run history content to the operations team's range.

The payment team later needs private connectivity, so the workflow moves to **Standard** with virtual network integration and a private endpoint.

## Try it

1. Create a Consumption logic app with a **When an HTTP request is received** trigger and a **Compose** action.
2. Copy the URL and call it with `curl -X POST "<url>" -H "Content-Type: application/json" -d '{}'`.
3. Regenerate the access keys and call the old URL again: it fails.
4. Turn on **Secure inputs** on an action, run the workflow and look at run history.
5. Clean up: delete the resource group.

## Exam tips

- Leaked trigger URL: **regenerate the access keys**.
- Only Entra ID callers: **authorization policy** (Consumption) or Easy Auth (Standard).
- Hide sensitive values in run history: **secure inputs and outputs**.
- Private endpoints and VNet integration need **Standard**.

## Key terms

- **SAS**: shared access signature, the key embedded in a trigger URL.
- **Authorization policy**: Consumption rule that requires matching Entra ID token claims.
- **Run history**: stored inputs, outputs and status of each run.
