# Audit evidence and best-practice reviews: Audit Manager, AWS Artifact and the Well-Architected Tool

An auditor emails you a list: "Show me that AWS's data centres meet PCI DSS. Then show me that your own accounts encrypt cardholder data, log every administrator action and review access every quarter." The first half is about AWS's side of the shared responsibility model. The second half is about yours. AWS has a different service for each half, plus a tool for reviewing a workload against best practice before any auditor arrives.

## AWS Artifact: proof of AWS's side

**AWS Artifact** is a self-service portal in the console for AWS's own compliance documents. There is no charge for it.

- **Reports**: AWS's audit reports and certifications, such as SOC reports, the PCI DSS attestation of compliance and ISO certificates. You download them and give them to your auditor.
- **Agreements**: legal agreements with AWS that you review and accept, such as the **Business Associate Addendum (BAA)** needed for HIPAA workloads. In an organization, the management account can accept an agreement for all accounts.

Access is controlled with IAM, so you can let a compliance team download reports without giving them other permissions. Artifact proves what AWS does. It says nothing about how you configured your own accounts.

## AWS Audit Manager: evidence about your side

**AWS Audit Manager** collects evidence about your own AWS usage and maps it to the controls of a framework.

- **Frameworks**: prebuilt ones for standards such as PCI DSS, CIS AWS Foundations Benchmark, SOC 2, HIPAA and NIST, plus custom frameworks you build.
- **Assessments**: you choose a framework, the accounts and services in scope, and the people who own it. Audit Manager then collects evidence continuously.
- **Automatic evidence** comes from **AWS Config** rule results, **AWS Security Hub** control findings, **AWS CloudTrail** user activity and configuration snapshots from AWS API calls.
- **Manual evidence**: you upload documents for controls that AWS can't see, such as a signed access review.
- **Delegation**: you send a control set to a control owner to review.
- **Assessment reports**: you choose the evidence to include and generate a report in an S3 bucket, ready for the auditor.

Audit Manager organises evidence; it does **not** decide that you are compliant. Your auditor does that. For an organization, use a delegated administrator account, as with other security services.

**Availability**: since 30 April 2026, Audit Manager no longer accepts new customers and gets no new features or frameworks; existing customers can keep using it. AWS suggests AWS Config conformance packs as the alternative for new setups. The exam guide still names Audit Manager, so know what it does.

## The difference in one line

| | AWS Artifact | AWS Audit Manager |
|---|---|---|
| Whose side | AWS's | Yours |
| What you get | AWS's reports and agreements | Evidence from your accounts, mapped to controls |
| Typical request | "Prove AWS is certified" | "Prove your accounts meet control 3.4" |

## The AWS Well-Architected Tool

The **AWS Well-Architected Tool** is a free console tool for reviewing a workload against the AWS Well-Architected Framework. You define a workload, answer questions for each pillar, and the tool lists **high and medium risks** and an **improvement plan**. You can save **milestones** to show progress over time, and add **lenses** for specific workload types.

The **Security pillar** groups its best practices into areas:

- Security foundations
- Identity and access management
- Detection
- Infrastructure protection
- Data protection
- Incident response
- Application security

A Well-Architected review is not an audit. It is a structured self-review that finds gaps early, often before a project goes live, and gives you a plan to fix them.

## Worked example: answering the auditor

1. **AWS's side**: open **AWS Artifact > Reports**, find the PCI DSS attestation of compliance, and download it for the auditor.
2. **Your side**: in **Audit Manager**, create an assessment from the PCI DSS framework, scoped to the accounts that handle cardholder data.
3. Make sure the evidence sources are on: **AWS Config** with relevant rules (for example, encryption checks), **Security Hub** controls, and CloudTrail for administrator activity.
4. Upload manual evidence for process controls, such as the quarterly access review record.
5. Delegate control sets to their owners for review, then generate an **assessment report** and share it with the auditor.
6. Separately, run a **Well-Architected review** of the payment workload and track high risks in the improvement plan.

## Try it

In the console (us-east-1). The Well-Architected Tool and Artifact have no charge.

1. Open **AWS Artifact > Reports** and search for "SOC". Read a report's description (you don't need to download it).
2. Open the **AWS Well-Architected Tool**, choose **Define workload**, name it `demo-review`, pick a Region and environment, and keep the Well-Architected Framework lens.
3. Start reviewing and answer one or two **Security** pillar questions. Look at the risks the tool shows.
4. Clean up: select `demo-review` in **Workloads** and choose **Delete**.

## Exam tips

- "Auditor needs AWS's SOC or PCI report" or "accept a BAA" points to **AWS Artifact**.
- "Collect evidence continuously from our accounts and map it to a framework's controls" points to **AWS Audit Manager**, which takes evidence from Config, Security Hub and CloudTrail.
- Artifact proves AWS's side of the shared responsibility model; Audit Manager collects evidence about yours. Neither makes you compliant on its own.
- "Review a workload against AWS best practices and get an improvement plan" points to the **Well-Architected Tool**.

## Key terms

- **AWS Artifact**: a portal for AWS's compliance reports and agreements.
- **Business Associate Addendum (BAA)**: an agreement needed before running HIPAA workloads on AWS.
- **AWS Audit Manager**: a service that collects and organises audit evidence about your AWS usage.
- **Assessment**: an Audit Manager evidence collection for one framework and scope.
- **Assessment report**: the evidence package you generate for an auditor.
- **Well-Architected review**: a structured self-review of a workload against the framework's pillars.
