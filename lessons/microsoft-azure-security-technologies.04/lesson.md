# Scenario review: compute, containers, apps and AI

"Secure compute" (20–25% of SC-500) is the widest skill area: virtual machines, hybrid servers, containers, app platforms, and now AI workloads and agents. Questions often list four genuine security features for the same resource, and only one answers the exact requirement. This review lists the clue words, then works through five scenarios, explaining each wrong answer.

## Clue words and what they point to

| Clue in the question | Points to |
|---|---|
| "bootkits", "rootkits", "measured boot" | **Trusted Launch**: secure boot and vTPM |
| "protect data in use from the host" | **confidential VM** |
| "encrypt temp disks and caches", "no guest CPU cost" | **encryption at host** (Azure Disk Encryption retires 15 September 2028) |
| "RDP or SSH without a public IP" | **Azure Bastion** |
| "open management ports only on request" | **just-in-time VM access** (needs **Defender for Servers Plan 2**) |
| "on-premises or other-cloud servers" | **Azure Arc**, then Defender for Servers |
| "settings inside the OS" | **Azure Machine Configuration** |
| "every cluster action traced to a person" | **Entra ID + Azure RBAC + disable local accounts** on AKS |
| "pods reach Azure without secrets" | **workload identity** |
| "shared registry credentials" | **disable the ACR admin user**; private endpoints need **Premium** |
| "users must sign in before code runs" | App Service **built-in authentication** |
| "only through our Front Door" | access restriction with **AzureFrontDoor.Backend** plus the **X-Azure-FDID** header |
| "secrets out of app settings" | **managed identity + Key Vault references** |
| "validate tokens at the gateway" | **validate-azure-ad-token** or **validate-jwt** in API Management |
| "leaked Logic Apps trigger URL" | **regenerate the access keys** |
| "limit tokens per app" for Foundry models | **llm-token-limit** in the AI gateway, with **managed identity** to the back end |
| "prompt injection hidden in documents or tool output" | Foundry guardrail **indirect attacks** at the **tool response** intervention point |
| "runtime threats to AI apps" | **Defender for AI Services** |
| "stop one agent now" | **disable its agent identity** (Entra Agent ID) |
| "block risky agents" | Conditional Access with the **agent risk** condition (preview) |
| "Copilot shows an overshared site" | **Restricted Content Discovery** (hides, doesn't change access), then **site access reviews** |
| "block a Copilot Studio agent's tool call in real time" | **runtime protection** through Microsoft Defender |

## Five worked scenarios

**1. Hardening a VM.** A new Windows VM must resist bootkits, encrypt its temp disk, and allow RDP only from admins who request it, never from the internet.
- Right: **Trusted Launch** (secure boot, vTPM), **encryption at host**, and **JIT** with **Defender for Servers Plan 2** (or **Azure Bastion** with no public IP).
- Wrong: Azure Disk Encryption (retiring; migrate to encryption at host); a confidential VM (protects data in use, more than asked); an NSG rule allowing 3389 from the admins' office (standing access).

**2. AKS identities.** Auditors want every `kubectl` action tied to a named person, and pods must read Key Vault without stored secrets.
- Right: **Microsoft Entra ID integration with Azure RBAC**, **local accounts disabled**, and **workload identity** with a federated credential.
- Wrong: authorized IP ranges (limit the network, not the identity); a service principal secret in a Kubernetes secret (still a secret); the ACR admin user (a shared credential, and the wrong service).

**3. App behind Front Door.** An App Service app must accept traffic only from the company's own Azure Front Door profile.
- Right: an access restriction with the **AzureFrontDoor.Backend** service tag **and** an **X-Azure-FDID** header check for your profile's ID.
- Wrong: the service tag alone (any Front Door customer could reach the app); WAF in **Detection** mode (logs only); an allow list of Front Door IP addresses (they change and are shared).

**4. An AI agent and its gateway.** A Foundry agent reads supplier documents, and one contained hidden instructions that made it call a tool. Separately, each internal app must be capped in tokens per minute.
- Right: an agent **guardrail** with **Prompt Shields indirect attacks** at the **tool response** point, and **llm-token-limit** in the API Management AI gateway, authenticating to Foundry with a **managed identity**.
- Wrong: a content filter on user input only (the attack came from a document); **rate-limit-by-key** (counts requests, not tokens); Defender for AI Services alone (detects and alerts, but doesn't stop the tool call at that point).

**5. Copilot and agents.** Copilot summarises an HR site to everyone, a Copilot Studio agent, misled by hidden text in an email, must be stopped from emailing data to an outside address, and one custom agent's identity looks compromised.
- Right: **Restricted Content Discovery** on the site at once, then a **site access review**; Copilot Studio **runtime protection** to block the tool call; **disable the agent identity**.
- Wrong: turning off Copilot for all users (far too broad); a Power Platform data policy alone (it decides which connectors are allowed, but doesn't inspect each planned action); deleting the agent's blueprint (stops every agent from it, not just the one).

## Try it

1. Cover the right-hand column of the clue table and name each control from memory.
2. For each worked scenario, explain to a study partner why the first wrong answer fails.
3. Repeat the JIT, AKS or Foundry guardrail lab if a scenario surprised you.

Nothing is created, so there is nothing to clean up.

## Exam tips

- VMs: **Trusted Launch** for boot integrity, **encryption at host** instead of ADE, **JIT** needs **Defender for Servers Plan 2**.
- AKS: **Entra ID + Azure RBAC + no local accounts**, **workload identity** for pods.
- App Service behind Front Door: **service tag plus X-Azure-FDID**.
- AI: tokens are limited with **llm-token-limit**; indirect prompt injection is caught at the **tool response** point.
- Agents: **disable the agent identity** to stop one agent; **Restricted Content Discovery** hides a site from Copilot without changing access.

## Key terms

- **Intervention point**: where a Foundry guardrail checks content (user input, tool call, tool response, output).
- **Runtime protection**: a real-time check of a Copilot Studio agent's planned action.
