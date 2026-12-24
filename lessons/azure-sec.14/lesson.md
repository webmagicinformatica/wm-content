# Defender for Cloud security standards and recommendations: the Microsoft cloud security benchmark, custom standards, exemptions and governance rules

Defender for Cloud shows about 300 open recommendations for your subscriptions. Some are critical, some don't apply, and many have sat untouched for months because nobody knew whose job they were. Recommendations only improve security when they are prioritised, owned and either fixed or consciously excused. This lesson covers the pieces that make that happen.

## Standards, controls and recommendations

When you enable Defender for Cloud, the **foundational CSPM** capabilities are on for free: asset inventory, recommendations, the secure score and the **Microsoft cloud security benchmark (MCSB)**, which is the default **security standard** for Azure, AWS and GCP.

- A **security standard** is a set of **recommendations**, grouped into **controls** such as *Enable MFA*, *Secure management ports* or *Encrypt data in transit*.
- For Azure, most recommendations are **Azure Policy assessments**: the MCSB is an Azure Policy initiative assigned to each subscription, and each policy result becomes a recommendation's healthy or unhealthy resources.
- Each recommendation has a **severity**, and with Defender CSPM a **risk level** that also weighs internet exposure, data sensitivity and attack paths. Sort by risk to fix what matters first.

## Secure score

The classic **secure score** in the Azure portal is calculated per control:

- Each control has a **max score** (for example *Enable MFA* is worth 10 points).
- **Current score** = max score ÷ (healthy + unhealthy resources) × healthy resources.
- You get a control's full points only when **all** its recommendations are fixed on **all** resources.
- Only built-in MCSB recommendations count. **Preview** recommendations don't.
- **Exempted** resources don't lower the score: a **Mitigated** exemption counts the resource as healthy, a **Waiver** removes it from the calculation.

The Microsoft Defender portal adds a newer **Cloud secure score**, a risk-based model that weighs asset risk factors and criticality. It is a different calculation with different values, so compare like with like.

## Custom standards and recommendations

When the MCSB doesn't cover your rule, you can add your own in **Defender for Cloud > Environment settings > your subscription > Security policies**:

- **Custom recommendations based on KQL** work across Azure, AWS and GCP. You write a query over the cloud security graph's resource data that marks each resource `HEALTHY` or `UNHEALTHY`. These need **Defender CSPM** and the **Security Admin** role.
- **Custom recommendations based on Azure Policy** (the older approach, for Azure only) come from your own policy definitions and initiatives. Any customer can use them.
- A **custom standard** groups built-in and custom recommendations, for example "Contoso production baseline", so you can track them together. Creating a standard needs **Owner** on the subscription.

## Exemptions

Sometimes a recommendation doesn't apply, or the risk is handled another way. An **exemption** removes resources (or a whole subscription or management group) from a recommendation:

- **Mitigated** (resolved through a third-party service): the risk is handled by something Defender for Cloud doesn't track.
- **Waiver** (risk accepted): you accept the risk.
- Set an **expiration date**, so the decision is reviewed instead of forgotten.

Creating one needs **Owner** or **Security Admin** (plus permission to write policy exemptions), and the MCSB must be assigned. You can't exempt custom recommendations, and some preview recommendations can't be exempted. Use **Environment settings > Exemptions** to create them at scale.

If a recommendation should never apply to a scope, **disable** it instead: in the standard's settings under **Security policies**, set that recommendation to **Disabled**, which changes the underlying policy assignment. Exempt for exceptions; disable for policy decisions.

## Governance rules

**Governance rules** make recommendations someone's job. They need **Defender CSPM**. In **Environment settings > Governance rules**, a rule:

- matches recommendations **by severity**, **by risk level**, **by category** or **by specific recommendations**;
- assigns an **owner**, by email address or from a **resource tag** such as `owner`;
- sets a **remediation time frame** of 7, 14, 30 or 90 days, giving each recommendation a due date;
- can apply a **grace period**, so a recommendation doesn't affect the secure score until it's overdue;
- sends **weekly emails** to owners with open and overdue tasks, and tells their managers about overdue ones.

Rules run in priority order (1 is highest), and rules at management group scope win over subscription rules. The **governance report** shows on-time, overdue and unassigned work by owner.

## Fixing at scale

- **Fix**: on many recommendations, a button that remediates selected resources directly.
- **Enforce**: deploys a DeployIfNotExists policy so new resources are fixed automatically.
- **Deny**: assigns the policy with a Deny effect so new non-compliant resources can't be created.
- **Workflow automation**: runs an **Azure Logic Apps** workflow when a recommendation, alert or compliance result changes, for example to open a ticket in your ITSM tool.

## Worked example

Contoso filters recommendations by risk level and starts with *Critical*. One storage recommendation flags a legacy account that a partner reads through a third-party gateway with its own controls; the team adds a **Mitigated** exemption expiring in 90 days. A governance rule assigns every High and Critical recommendation to the owner in the resource's `owner` tag, with a 14-day time frame and weekly emails. A KQL custom recommendation, added to the custom standard "Contoso production baseline", checks that every production VM carries a `costcenter` tag.

## Try it

1. Open **Defender for Cloud > Recommendations** and sort by **Risk level** (or severity if Defender CSPM is off).
2. Open one recommendation, review its affected resources, then select **Exempt**: choose one test resource, **Risk accepted (waiver)**, and an expiry date a week away.
3. Open **Environment settings > your subscription > Security policies** and review the MCSB standard.
4. If Defender CSPM is on, open **Governance rules** and review the rule wizard without saving.
5. Clean up: in **Environment settings > Exemptions**, delete the test exemption.

## Exam tips

- The **MCSB** is the default standard, and foundational CSPM is free.
- A **Mitigated** exemption counts as healthy; a **Waiver** is excluded from the score; preview recommendations never count.
- **KQL** custom recommendations and **governance rules** need **Defender CSPM**.
- Governance rules set an **owner**, a **due date** and an optional **grace period**.

## Key terms

- **Security standard**: a set of recommendations Defender for Cloud assesses.
- **Secure score**: a measure of posture based on healthy resources per control.
- **Exemption**: a recorded decision to excuse resources from a recommendation.
- **Governance rule**: a rule that assigns owners and due dates to recommendations.
