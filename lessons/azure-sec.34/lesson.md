# Microsoft Purview DSPM for AI: discovering Copilot and AI app risks and acting on them

Your compliance officer asks three questions. Which AI apps are people using? Are they pasting customer data into them? And can Microsoft 365 Copilot summarise documents marked Highly Confidential? Network logs answer the first question badly and the other two not at all. **Data Security Posture Management (DSPM) for AI** in Microsoft Purview answers all three, and lets you switch on policies from the same place.

## Where it lives now

DSPM for AI started as its own solution in the **Microsoft Purview portal**. Microsoft has since released a new, unified **Data Security Posture Management** (**Solutions > DSPM**) that covers AI apps and agents alongside other data, with **data security objectives**, an **AI observability** page for agents, reports and activity explorer. The original is now called **DSPM for AI (classic)**. New features go to the unified version, and portal names change often, so check the current documentation. The concepts below apply to both.

You need a role such as **Compliance Administrator** (or the Purview Compliance Administrator role group).

## Prerequisites

| To see... | You need |
|---|---|
| Microsoft 365 Copilot and agent interactions | **Microsoft Purview Audit** on (default for new tenants) and users with Copilot licences |
| Third-party generative AI sites (for example ChatGPT, Gemini) | Devices **onboarded to Microsoft Purview**, and the **Microsoft Purview browser extension** (for Chrome; Edge has built-in integration with a configuration policy) |
| Other AI apps (for example apps built on Microsoft Foundry) | Collection policies and, for some, **pay-as-you-go billing** |

## One-click policies and recommendations

The **Recommendations** page offers preconfigured policies you can create with one click. They are created in the solution that owns them, and you edit them there:

| Policy | Solution | What it does |
|---|---|---|
| DSPM for AI: Detect sensitive info added to AI sites | DLP (audit only) | Finds sensitive data pasted or uploaded to AI sites in browsers |
| DSPM for AI - Detect when users visit AI sites | Insider Risk Management | Records visits to AI sites |
| DSPM for AI - Detect risky AI usage | Insider Risk Management | Raises user risk for risky prompts and responses |
| DSPM for AI - Block sensitive info from AI sites | DLP with Adaptive Protection | Block with override for elevated-risk users |
| DSPM for AI - Protect sensitive data from Copilot processing | DLP | Stops Microsoft 365 Copilot and agents processing items with chosen labels |
| DSPM for AI - Capture interactions for enterprise AI apps | Collection policy | Captures prompts and responses from enterprise AI apps, including Foundry apps |

Allow at least 24 hours for results to appear.

## Reports and activity explorer

- **Reports** group activity into **Copilot experiences and agents** (Microsoft 365 Copilot, Copilot Studio agents), **Enterprise AI apps** (such as ChatGPT Enterprise and apps connected through Entra or Foundry) and **Other AI apps** (third-party sites).
- **Activity explorer** shows events such as **AI interaction** (with prompts and responses, if you have permission to see them), **Sensitive info types**, **AI website visit** and **DLP rule match**: who, when, which app, and which sensitive information types or files were involved.
- **Apps and agents** lists AI apps and agents and the sensitive data they accessed.

## Data risk assessments

**Data risk assessments** (oversharing assessments) find SharePoint sites where Copilot could surface overshared data. A default assessment runs weekly for the top 100 sites by usage; custom assessments target chosen users or sites. Remediation options include DLP by label, Restricted Content Discovery, auto-labelling, retention and site access reviews.

## How it connects

- **DLP for Microsoft 365 Copilot**: a DLP policy using the Microsoft 365 Copilot location can block Copilot from processing items with selected sensitivity labels, and can block prompts that contain chosen sensitive information types.
- **Defender for AI Services** in Defender for Cloud can send Foundry prompts and responses to Purview with its **data security for AI interactions** setting.
- **Microsoft Defender for Cloud Apps** handles **shadow AI**: its cloud app catalog includes a generative AI category, so you can discover which AI apps are in use and mark risky ones **unsanctioned** to block them.

## Worked example

Contoso turns on DSPM for AI. Audit is already on, so Copilot activity appears after a day. The engineer onboards devices, deploys the browser extension and creates **Detect sensitive info added to AI sites**. A week later, **Reports** show credit card numbers pasted into a third-party chatbot by the sales team. Activity explorer shows the prompts. The engineer creates **Block sensitive info from AI sites** for elevated-risk users and **Protect sensitive data from Copilot processing** for the Highly Confidential label. In Defender for Cloud Apps, two unknown AI sites are marked unsanctioned.

## Try it

1. In the Microsoft Purview portal, open **DSPM** (or **DSPM for AI (classic)**).
2. Check that **Audit** is on in the getting-started tasks.
3. Review the recommendations and open **Detect sensitive info added to AI sites**, without creating it in a production tenant.
4. Open **Activity explorer** and filter to AI interactions.
5. If you created any policy in a test tenant, delete it from its owning solution to clean up.

## Exam tips

- Copilot interactions need **Audit** on; third-party AI sites need **device onboarding** and the **browser extension**.
- One-click policies are created in **DLP**, **Insider Risk Management** and others; edit them there.
- To stop Copilot summarising labelled files: **DLP for Microsoft 365 Copilot** with sensitivity label conditions.
- Shadow AI discovery and blocking: **Defender for Cloud Apps**.

## Key terms

- **DSPM**: Data Security Posture Management.
- **Collection policy**: a Purview policy that captures AI prompts and responses.
- **Shadow AI**: AI apps used without approval.
