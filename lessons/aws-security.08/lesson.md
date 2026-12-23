# Compliance on AWS: AWS Artifact, compliance programs and data residency

A hospital group wants to move its patient booking system to AWS. Before anyone writes code, its auditor asks two questions: "Can you show me AWS's security reports?" and "Where will the patient data physically live?" This topic answers both.

## Compliance programs

AWS is audited by independent third parties against many security and privacy standards. Common examples are:

- **ISO 27001**, an international standard for information security management.
- **SOC 1, SOC 2 and SOC 3**, reports on a service organisation's controls.
- **PCI DSS**, for handling payment card data.
- **HIPAA eligibility**, for health data in the United States, used with a signed agreement.
- **FedRAMP**, for United States government workloads.
- **GDPR** support, for personal data of people in the European Union.

The full, current list is on the **AWS Compliance Programs** page.

## AWS Artifact

**AWS Artifact** is a self-service portal in the AWS Management Console that gives you on-demand access to AWS's compliance documents. It has two parts.

| Part | What you get | Example |
|---|---|---|
| **Artifact Reports** | AWS's audit reports and certificates from third-party auditors | SOC 2 report, ISO 27001 certificate, PCI DSS attestation |
| **Artifact Agreements** | Agreements you can review, accept and manage for your account or organisation | Business Associate Addendum (BAA) for HIPAA |

Think of Artifact as the landlord's file of building safety certificates. It proves the building passed inspection. It does not prove that your own flat is tidy.

## Not every service is in scope

Compliance varies by service. A standard covers a specific list of AWS services, and a new service may not be on that list yet. Before you use a service for regulated data, check the **AWS Services in Scope by Compliance Program** page.

## Inheriting controls doesn't make you compliant

Under the shared responsibility model, you inherit AWS's certified controls for the infrastructure. Your workload is still your part. You must configure it correctly (encryption, access, logging) and produce evidence for your auditor. Running on a PCI DSS compliant platform does not make your payment application compliant by itself.

## Data residency and sovereignty

- **Data residency** means keeping data in a particular country or region, often because a law or contract requires it.
- **Data sovereignty** means the data is subject to the laws and control of that place.

On AWS you meet these needs mainly by **choosing Regions**. Your content stays in the Region you choose unless you move or copy it yourself. AWS also offers sovereignty options; for example, the **AWS European Sovereign Cloud** is a separate cloud located in the European Union for customers with strict sovereignty needs.

## Tools that help you evidence compliance

| Tool | How it helps |
|---|---|
| **AWS Config** | Records resource configurations and checks them against rules |
| **AWS Audit Manager** | Collects evidence continuously and maps it to frameworks for audits |
| **AWS Security Hub** | Checks your accounts against security standards and shows the results in one place |

## Worked example: the hospital group

1. The compliance officer signs in to **AWS Artifact**, downloads the SOC 2 report and reviews and accepts the Business Associate Addendum under Artifact Agreements.
2. The architect checks **AWS Services in Scope by Compliance Program** and confirms each service the design uses is HIPAA eligible.
3. The team picks a Region in the required country and keeps all patient data there.
4. They turn on encryption, restrict access, and use **AWS Config** and **AWS Audit Manager** to gather evidence for their own part.

## Try it

1. Sign in to the AWS Management Console and search for **AWS Artifact**.
2. Open **Reports** and search for "SOC". Read the description of a report (downloading needs you to accept its terms).
3. Open **Agreements** and look at what is offered, without accepting anything.
4. Open the **AWS Services in Scope by Compliance Program** page and find one service under PCI DSS. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Download a SOC or PCI report" or "access AWS compliance documents" points to **AWS Artifact**.
- A BAA or other agreement with AWS is in **Artifact Agreements**; audit reports are in **Artifact Reports**.
- Data residency requirements are met by **choosing the Region**; data stays there unless you move it.
- AWS being certified does not make your workload compliant: your configuration is your responsibility.

## Key terms

- **Compliance program**: a standard or regulation AWS is audited or assessed against.
- **AWS Artifact**: the portal for AWS's compliance reports and agreements.
- **Business Associate Addendum (BAA)**: an agreement needed before handling protected health information under HIPAA.
- **Data residency**: keeping data in a specific geographic location.
- **Data sovereignty**: data being subject to the laws of where it is held.
