# Regulatory compliance in Defender for Cloud: adding standards, reading assessments and exporting reports

An auditor asks Contoso's payments team for evidence that its Azure environment meets PCI DSS. The team has six weeks, three subscriptions and no idea where they stand. Defender for Cloud can map the framework's controls to automated checks on real resources, show what passes and fails, and export reports. It can't certify you, but it shows you where to work and gives the auditor technical evidence.

## The regulatory compliance dashboard

Open **Defender for Cloud > Regulatory compliance**. Each assigned **standard** appears as a tab or tile, broken down into **controls** and subcontrols, the way the framework itself is organised. Each control maps to one or more Defender for Cloud **assessments** (recommendations).

A control shows one of three states:

- **Green**: resources in scope pass the automated assessments for that control.
- **Red**: one or more resources fail.
- **Grey (unavailable)**: the control can't be assessed automatically. These are usually **customer responsibility** controls about processes and people, such as a documented incident response plan or staff training. You still have to show evidence for them yourself.

A standard with no relevant resources in the scope isn't shown at all, even if it's assigned.

## Adding standards

The **Microsoft cloud security benchmark** is assigned by default. To add others:

1. Go to **Regulatory compliance > Manage compliance policies**.
2. Pick the scope: an Azure subscription or **management group**, an AWS account, or a GCP project. Choose the highest sensible scope so results roll up.
3. Select **Security policies** and switch the standard **On**. Some standards ask for parameters.

Available standards include **ISO/IEC 27001:2022**, **PCI DSS v4.0.1**, **NIST SP 800-53 R5.1.1**, **SOC 2**, **CIS Microsoft Azure Foundations Benchmark**, **HIPAA**, **NIS2**, **DORA**, the **EU AI Act** and many more, with AWS and GCP versions where they apply (for example **CIS AWS Foundations** and **CIS GCP Foundations**). The list changes, so check the current documentation.

**Requirements**: adding standards beyond the default needs at least one paid Defender for Cloud plan on the scope, **other than** Defender for Servers Plan 1 or Defender for APIs Plan 1. In practice, most teams use **Defender CSPM**, which also covers AWS and GCP connectors. You need **Owner** or **Resource Policy Contributor** on the scope. On Azure, the standards are Azure Policy initiatives, so the assignment appears in Azure Policy too.

## Reading assessments

Drill down from a red control:

1. Open the control to see its **assessments**, each with a count of passing and failing resources.
2. Open an assessment to see the **resources** that fail, and the remediation steps (often with **Fix**, **Enforce** or **Deny**).
3. Fixing the resource fixes every standard that uses that assessment, because many frameworks share the same technical checks.

Remember the limits:

- **A green control is not a certification.** It means the automated checks pass now. The auditor still assesses your processes, the grey controls and evidence over time.
- **Shared responsibility**: some controls are Microsoft's responsibility as the cloud provider. Microsoft's own audit reports cover those.
- Assessments refresh on a schedule, so a fix can take some hours to appear.

## Reports and evidence

From the dashboard:

- **Download report**: a summary of a standard's status as **PDF** or **CSV**, useful as point-in-time evidence.
- **Audit reports**: Microsoft's own **attestation reports** (for example ISO and SOC reports for Azure), which come from the **Service Trust Portal**. They show what Microsoft has been audited on for its side of the shared responsibility model.

## Trends and continuous export

A single report shows today. Auditors often want to see **over time**:

- **Continuous export** (Environment settings > Continuous export) sends regulatory compliance data, along with recommendations and alerts, to a **Log Analytics workspace** or **Azure Event Hubs** as it changes. From Event Hubs it can flow to a SIEM or a GRC tool.
- **Azure Workbooks**, including the compliance over time workbook in Defender for Cloud, chart how controls have moved.

## Where Microsoft Purview fits

**Microsoft Purview Compliance Manager** is the Microsoft 365 counterpart. It assesses Microsoft 365 services and organisational controls, tracks improvement actions and gives a compliance score. Defender for Cloud covers cloud infrastructure in Azure, AWS and GCP. Large organisations use both.

## Worked example

Contoso assigns **PCI DSS v4.0.1** at the `mg-payments` management group, which has Defender CSPM. The next day, the dashboard shows 72 percent of controls passing. One red control on protecting stored account data drills down to an assessment requiring customer-managed keys or disabled public access on three storage accounts. The team fixes two and exempts the third, a test account outside the cardholder environment, as a waiver with an expiry date. Continuous export sends compliance data to the security Log Analytics workspace, and a workbook shows the trend week by week. For the audit, the team downloads the PDF report, the Microsoft PCI attestation from the audit reports, and its own evidence for the grey process controls.

## Try it

1. Open **Defender for Cloud > Regulatory compliance** and review the Microsoft cloud security benchmark tab.
2. If a paid plan such as Defender CSPM is on, select **Manage compliance policies**, choose a test subscription, and switch **ISO/IEC 27001:2022** on.
3. After the assessment runs (this can take hours), open one red control and follow it down to a failing resource.
4. Select **Download report** and save the PDF.
5. Clean up: switch the standard back **Off** under **Security policies**, and turn off any plan you enabled only for this test.

## Exam tips

- Adding standards needs a paid Defender plan (not Servers Plan 1 or APIs Plan 1) and **Owner** or **Resource Policy Contributor**.
- **Grey** controls can't be assessed automatically; you provide that evidence.
- Microsoft's attestation reports come from the **Service Trust Portal**, through **Audit reports**.
- Use **continuous export** to Log Analytics or Event Hubs for history and SIEM integration.
- A passing dashboard is **not** a certification.

## Key terms

- **Regulatory compliance standard**: a framework mapped to Defender for Cloud assessments.
- **Assessment**: an automated check against resources.
- **Customer responsibility control**: a control you must evidence yourself.
- **Continuous export**: streaming Defender for Cloud data to Log Analytics or Event Hubs.
