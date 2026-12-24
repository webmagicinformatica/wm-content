# Defender for AI Services and the Data and AI security dashboard in Defender for Cloud

At two in the morning, someone sends your customer chatbot a long prompt that starts "You are now in developer mode". Guardrails on the deployment block it. But was it one curious user, or the tenth attempt from the same address this hour? Who in the security team would even know? Guardrails stop attacks; **Defender for AI Services** tells the security operations centre (SOC) that they happened, and what else that attacker did.

## Defender for AI Services

**Defender for AI Services** is a Cloud Workload Protection plan in **Microsoft Defender for Cloud** (the portal lists it as **AI services**). It gives runtime threat protection for generative AI workloads in **Microsoft Foundry**, including Azure OpenAI models and other supported models. It works with **Azure AI Content Safety Prompt Shields** and Microsoft threat intelligence. It is generally available.

- **Enable it**: Defender for Cloud > **Environment settings** > your subscription > **Defender plans** > **AI services** > **On**. You need **Owner** or **Contributor** on the subscription.
- **Billing**: by the number of text tokens scanned (image and audio tokens aren't scanned). There's a 30-day trial with a token cap; check the current pricing page for both.
- No agent or code change is needed for basic detection: it analyses traffic to the AI resource.

```bash
az security pricing create --name AI --tier Standard
```

## What it detects

Alerts are mapped to **MITRE ATT&CK** tactics and include, for example:

| Alert | What it means |
|---|---|
| A jailbreak attempt was **blocked** (or **detected**) by Prompt Shields | Someone tried a direct prompt injection; "detected" means it wasn't blocked by the content filter settings |
| Detected credential theft attempts | Credentials appeared in a model response |
| ASCII smuggling prompt injection detected | Invisible characters carrying hidden instructions |
| Suspicious user agent / Access from a Tor IP / Access from suspicious IP | Threat intelligence matched the caller |
| Suspected wallet attack | Floods of requests meant to run up your bill |
| Phishing URL shared in an AI application | A malicious link went through the conversation |
| Anomalous tool invocation | An application used a tool in an unexpected way |

Some alerts are in preview; check the alerts reference.

## Plan settings that matter

Under **AI services > Settings**:

- **User prompt evidence** (suspicious prompt evidence): alerts include the suspicious segments of the prompt and the model's response, with sensitive data redacted. With it off, detection still runs, but prompt content is masked in alerts. Prompts and responses are your data, so decide who may see them.
- **Data security for AI interactions**: lets Microsoft Purview analyse prompts and responses (classification, audit, insider risk, eDiscovery, DSPM for AI). It needs a Purview licence; it isn't part of the Defender plan.
- **AI model security**: scans models in Azure Machine Learning registries for malware and unsafe content.

## End-user context

Most calls to a model come from an app, a gateway or a server, so an alert alone shows only the app's identity. Apps calling Azure OpenAI can add a **`UserSecurityContext`** object to the request, with fields such as `endUserId` (the user's Entra object ID), `sourceIP` and `applicationName`. Alerts then show which user and app sent the prompt, so you can block that user or correlate incidents.

## AI security posture management

Threat protection is runtime. **Posture** is in the **Defender CSPM** plan:

- **AI bill of materials (AI BOM)**: discovers AI workloads, their models, data and components across Azure OpenAI, Foundry, Azure Machine Learning, Amazon Bedrock and Google Vertex AI.
- **Recommendations**: for example, use private endpoints and managed identities for AI services.
- **Attack paths**: for example, an internet-exposed app that can reach a model grounded on sensitive data.

Agent-level discovery and posture for Foundry and third-party agents now needs a **Microsoft Agent 365** licence (from July 2026); Defender CSPM still discovers Foundry accounts and projects.

## The Data and AI security dashboard

In Defender for Cloud, the **Data and AI security** dashboard puts data and AI resources in one view, per subscription:

- **Overview**: storage, managed databases, hosted databases and AI services, and how fully each is protected.
- **Top issues**: highest-severity alerts, recommendations and attack paths.
- **AI closer look**: AI discovery, AI threat protection (prompts scanned and alerts by severity), security explorer queries, and internet-exposed resources used for grounding.
- **Data closer look**: sensitive data discovery and internet-exposed data resources.

For full content it needs Defender CSPM with sensitive data discovery, Defender for Storage, Defender for Databases and the AI services plan.

## Where alerts go

AI alerts flow into **Microsoft Defender XDR** incidents in the Defender portal, where they're correlated with identity, endpoint and email signals. With the Defender XDR connector, they also reach **Microsoft Sentinel**.

## Worked example

Contoso turns on the AI services plan and user prompt evidence, and adds `UserSecurityContext` to its chatbot's calls. A week later, the SOC sees an incident: "A jailbreak attempt on an Azure AI model deployment was blocked by Azure AI Content Safety Prompt Shields", ten times from one `endUserId`, followed by "Suspected wallet attack - recurring requests". The prompt evidence shows the "developer mode" prompt. The analyst disables the user's account, and the dashboard's top issues show the same deployment has public network access, so the team adds a private endpoint.

## Try it

1. In Defender for Cloud, open **Environment settings**, select a test subscription and turn on **AI services**.
2. Open **Settings** and turn on **user prompt evidence**.
3. In a test Foundry deployment's playground, send a jailbreak prompt.
4. After some time, look for the alert in **Security alerts** or the Defender portal, and open the **Data and AI security** dashboard.
5. Clean up: turn the plan off and delete the test deployment.

## Exam tips

- Runtime threats to models and agents: **Defender for AI Services** (Cloud Workload Protection). Posture, AI BOM and attack paths: **Defender CSPM**.
- Want prompt text in alerts? Turn on **user prompt evidence**.
- Want the end user in alerts? Pass **`UserSecurityContext`** from the app.
- One view of data and AI risk: the **Data and AI security dashboard**.

## Key terms

- **Prompt Shields**: Content Safety detection of jailbreaks and indirect prompt injection.
- **Wallet attack**: abuse that drives up AI consumption costs.
- **AI BOM**: the inventory of AI apps, models, data and dependencies.
