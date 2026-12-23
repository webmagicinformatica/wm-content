# Lab: Go keyless with a role assignment and read your deployment metrics

**Goal:** check the role that lets you call models without keys, call your deployment through the OpenAI v1 endpoint with a Microsoft Entra ID token, generate a little traffic, and read it back in Azure Monitor metrics.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Twenty short requests cost well under a cent. Metrics are free; an alert rule has a small monthly charge, so you delete it if you create one.

**Before you start:** continue with `rg-ai103-labs`, your Foundry resource and the `~/ai103` virtual environment from the earlier labs (`source ~/ai103/bin/activate`, with `MODEL_DEPLOYMENT` set: check with `echo $MODEL_DEPLOYMENT`).

## 1. Check your role

1. In the Azure portal, open your Foundry resource (in `rg-ai103-labs`) and select **Access control (IAM)** > **View my access**.
2. Look for **Foundry User** (or a role that includes it, such as **Foundry Owner**). Owner or Contributor alone manage the resource but are not data roles for calling models and agents.
3. If you don't have a data role, select **Add** > **Add role assignment**, search for **Foundry User**, select it, choose **User, group, or service principal**, select yourself, and select **Review + assign**. Role assignments can take a few minutes to apply.

CLI fallback (the long ID is the Foundry User role; Microsoft recommends the ID while the renamed role names roll out):

```bash
AI_ID=$(az cognitiveservices account show -g rg-ai103-labs -n ai103-xx-foundry --query id -o tsv)
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" --scope "$AI_ID"
```

## 2. Call the model with a token, not a key

1. Set the OpenAI v1 endpoint of your resource (on the project **Home** page it is the Azure OpenAI endpoint; add `openai/v1/`):

   ```bash
   export AOAI_BASE_URL="https://ai103-xx-foundry.openai.azure.com/openai/v1/"
   ```

2. Create the script:

   ```bash
   cat > keyless.py <<'PY'
   import os, time
   from openai import OpenAI
   from azure.identity import DefaultAzureCredential, get_bearer_token_provider

   token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
   client = OpenAI(base_url=os.environ["AOAI_BASE_URL"], api_key=token_provider)

   for i in range(20):
       start = time.time()
       r = client.responses.create(
           model=os.environ["MODEL_DEPLOYMENT"],
           input=f"In five words, give bike tip number {i + 1}.",
           reasoning={"effort": "low"},
       )
       print(f"{i + 1:2} {time.time() - start:5.2f}s in={r.usage.input_tokens} out={r.usage.output_tokens} {r.output_text}")
   PY
   python keyless.py
   ```

   Expect 20 lines, each with the time taken, token counts and a short tip. The `api_key` argument receives a token provider, so the client sends a fresh Microsoft Entra ID token with each request: no key is stored anywhere. If your chat deployment is not a reasoning model, remove the `reasoning` line.

3. If you get **401** or **403**, wait a few minutes after the role assignment and try again.

## 3. Read the metrics

1. In the Azure portal, open your Foundry resource and select **Monitoring** > **Metrics**.
2. Set the time range to **Last 30 minutes**.
3. Add a metric for requests (for example **Model Requests** or **Azure OpenAI Requests**; names vary slightly), aggregation **Sum**.
4. Select **Apply splitting** and split by **ModelDeploymentName**. Expect a bar or line for `gpt-5.4-mini` showing your 20 requests.
5. Add a second chart for tokens (for example **Processed Inference Tokens**) and one for latency (for example **Time to Response**). Look at how latency varies between requests.

## 4. Review an alert rule

1. From the requests chart, select **New alert rule**.
2. Change the signal to the throttled or rate-limited requests metric if one is listed (otherwise keep requests), condition **Greater than** `0`, aggregation granularity **5 minutes**.
3. Look at the **Actions** tab: an action group decides who is notified (email, SMS, a webhook). You can stop here and cancel, or create the rule to see it listed.

## Check your work

You're done when `keyless.py` prints 20 answers with token counts using only a Microsoft Entra ID token, and the Metrics chart shows your requests and tokens for the `gpt-5.4-mini` deployment.

## Clean up

- If you created an alert rule, delete it: **Monitor** > **Alerts** > **Alert rules**, select it, **Delete**. Delete any action group you created for it.
- Keep the **Foundry User** role assignment, `keyless.py` and both deployments: later labs use them.
