# Lab: Put a Foundry model behind an API Management AI gateway with managed identity, a subscription key and limits

**Goal:** import a Microsoft Foundry model deployment into Azure API Management, so callers use an API Management subscription key while API Management reaches the model with its own managed identity (no model key handed out), then add a rate limit and an IP filter, and see the token-limit policy that higher tiers support.

**Where and cost:** the Azure portal and Azure Cloud Shell (Bash), in your lab subscription. About 45 minutes. API Management **Consumption** tier bills per call (check the current pricing page); a handful of tiny chat calls to a small model cost a fraction of a cent. Delete everything at the end.

**Before you start:** you did the Foundry guardrail lab of this section. If you deleted its project, create a Foundry resource and project in `rg-sc500-labs` again and deploy a small chat model (for example `gpt-5.4-mini`, Global Standard, lowest tokens-per-minute) as that lab shows. Note the deployment name. You are Owner of the subscription.

## Create the API Management instance

1. In the portal, search for **API Management services** and select **+ Create**:
   - **Resource group:** `rg-sc500-labs`; **Region:** East US
   - **Resource name:** `apim-sc500-<your initials>` (unique)
   - **Organization name** and **Administrator email:** yours
   - **Pricing tier:** **Consumption**
   Select **Review + create** > **Create**. A Consumption instance is ready in a few minutes.

## Import the Foundry API

2. Open the instance > **APIs > APIs > + Add API**, and under **Create from Azure resource** select **Microsoft Foundry**.
3. On **Select AI Service**, pick your subscription and the Foundry resource, then **Next**.
4. On **Configure API**: **Display name** `foundry-chat`, **Base path** `foundry`, **Client compatibility** **Azure OpenAI**. Select **Next**.
5. On **Manage token consumption**, the token-limit options need the Developer, Basic, Standard or Premium tiers (classic or v2); leave them off on Consumption. Skip semantic caching and content safety, then **Review** > **Create**.

The wizard creates the API, a backend that points at the Foundry endpoint, a system-assigned managed identity for the instance, and a role assignment that lets that identity call the model. Check it:

```bash
APIM_ID=$(az apim show -g rg-sc500-labs -n apim-sc500-<your initials> --query identity.principalId -o tsv)
az role assignment list --assignee $APIM_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

The role is **Cognitive Services User** (or **Cognitive Services OpenAI User**) on the Foundry resource. No model key is stored in API Management.

## Call the model through the gateway

6. Open the API > **Test**, select the **Creates a completion for the chat message** operation, set `deployment-id` to your deployment name and `api-version` to a version the operation lists, and send:

   ```json
   { "messages": [ { "role": "user", "content": "Say hello in five words." } ], "max_completion_tokens": 200 }
   ```

   The response is `200` with the model's answer and a `usage` block.
7. Call it from Cloud Shell as a client would. Get the built-in all-access subscription key from **APIs > Subscriptions > Built-in all-access subscription > Show/hide keys** (for a real client, create a product-scoped subscription instead):

   ```bash
   GW=https://apim-sc500-<your initials>.azure-api.net
   read -s APIM_KEY
   curl -s "$GW/foundry/openai/deployments/<deployment>/chat/completions?api-version=<api-version>" \
     -H "api-key: $APIM_KEY" -H "Content-Type: application/json" \
     -d '{"messages":[{"role":"user","content":"Say hello in five words."}],"max_completion_tokens":200}' | head -c 400; echo
   ```

   Check the header name first: open the API > **Settings > Subscription > Header name**. The command above uses `api-key` (what Azure OpenAI clients send); if the page shows another name, such as `Ocp-Apim-Subscription-Key`, use that in `-H` instead. Without the key you get `401`. If the reply has an empty `content`, the model spent the token budget on reasoning: raise `max_completion_tokens` to 1000. If it reports an unsupported API version, use a recent `api-version` from the model's page in Foundry.

## Add a rate limit and an IP filter

8. Open the API > **All operations > Inbound processing > Policy code editor (</>)** and make the `inbound` section look like this, keeping the wizard's existing lines (such as `set-backend-service` and `authentication-managed-identity`) after `<base />`:

   ```xml
   <inbound>
       <base />
       <ip-filter action="allow">
           <address>YOUR.CLOUD.SHELL.IP</address>
       </ip-filter>
       <rate-limit calls="3" renewal-period="60" />
       <!-- the wizard's set-backend-service and authentication-managed-identity lines stay here -->
   </inbound>
   ```

   Replace the address with the output of `curl -s https://api.ipify.org` in Cloud Shell. Save.
9. Call the API four times quickly from Cloud Shell: the fourth call returns `429 Too Many Requests` with a `Retry-After` header. The same call from your own computer's terminal (a different address) returns `403 Forbidden` from the IP filter.

## Know the token-limit policy

10. On Developer, Basic, Standard or Premium tiers (classic or v2), the AI gateway can limit tokens instead of calls, per subscription or per caller, and emit token metrics:

    ```xml
    <llm-token-limit counter-key="@(context.Subscription.Id)"
                     tokens-per-minute="2000" estimate-prompt-tokens="false"
                     remaining-tokens-header-name="x-remaining-tokens" />
    <llm-emit-token-metric>
        <dimension name="Subscription ID" />
    </llm-emit-token-metric>
    ```

    Exceeding `tokens-per-minute` returns `429`; exceeding a `token-quota` returns `403`. You don't need to apply this on Consumption.

## Check your work

- The instance's managed identity has a Cognitive Services role on the Foundry resource, and no model key is in API Management.
- A client call with the subscription key returns the model's answer; without it, `401`.
- The fourth call in a minute returns `429`, and calls from other addresses return `403`.

## Clean up

11. Delete the API Management instance (`az apim delete -g rg-sc500-labs -n apim-sc500-<your initials> --yes`) and, if you created it for this lab, the model deployment and the Foundry project or resource. Remove the instance's role assignment if it remains as **Identity not found** on the Foundry resource's **Access control (IAM)**.

## Troubleshooting

- **The wizard doesn't list your Foundry resource:** it must be in the same subscription and have at least one deployment.
- **`401` from the backend (not the gateway):** the managed identity's role assignment can take a few minutes to apply.
- **`404 Resource not found`:** check the path: base path `foundry`, then `/openai/deployments/<deployment>/chat/completions`, and an `api-version` the API defines.
- **Deleted instance name can't be reused:** API Management soft-deletes instances; purge with `az apim deletedservice purge --service-name <name> --location eastus`.
