# Designing for compliance: health records, children's privacy, payment cards and SOC 2

A sales team closes a deal with a hospital group. The contract says patient data must be handled under health privacy law, the payment page must meet the card industry standard, and the hospital's auditors want a SOC 2 report. Someone asks: "Google Cloud is certified, so we're compliant, right?" Not quite. Google's certifications cover the platform. Your workload is compliant only when you configure and operate it that way. The architect's job is to turn each requirement into specific controls and to be clear about who owns each one.

## Kinds of requirements

**Legislation and regulation**

- **Health record privacy**: for example HIPAA in the US. Google signs a **Business Associate Agreement (BAA)** with customers, and only the services listed as covered may hold protected health information.
- **Children's privacy**: for example COPPA in the US, which requires parental consent before collecting personal information from young children. This is about how your application collects and uses data, so it is almost entirely your design.
- **Data privacy**: GDPR in the EU and similar laws elsewhere set rules for lawful processing, data subject rights, breach notification and transfers. Google offers data processing terms; you decide what data you collect, where it lives and how long you keep it.
- **Data ownership and sovereignty**: who owns the data and which country's law applies to it. Location controls handle where data lives.

**Commercial obligations**

- **PCI DSS** applies to anyone who stores, processes or transmits payment card data. Google Cloud is assessed as a service provider; your cardholder data environment still needs its own assessment.
- **Personally identifiable information (PII)**: contracts often require you to find, protect and minimise it.

**Industry certifications**

SOC 1, SOC 2 and SOC 3 reports, and ISO/IEC 27001 (security management), 27017 (cloud security) and 27018 (protecting PII in the cloud). You download Google's reports and certificates from the **Compliance Reports Manager**. Your auditors use them for the platform part; they still test your controls.

## Shared responsibility

| Google is responsible for | You are responsible for |
|---|---|
| Physical data centres, hardware, the global network | Which services you use, and in which regions |
| Platform certifications (SOC, ISO, PCI DSS as a provider) | Your own audit and assessment scope |
| Encryption by default, platform patching | IAM, network design, keys you manage, logging settings |
| Signing a BAA for covered services | Using only covered services for health data, and configuring them correctly |

The more managed the service, the more Google handles; but data, identities and configuration always stay yours.

## Design patterns that satisfy auditors

- **Isolate regulated data** in its own projects and folders, inside a VPC Service Controls perimeter. A smaller regulated area means a smaller audit scope.
- **CMEK** where the requirement asks you to control keys.
- **Tokenise card numbers** so most systems never see a real card number. Only the tokenisation service sits in PCI DSS scope.
- **Least privilege** through groups and predefined roles, with separation of duties.
- **Logging**: Cloud Audit Logs, including Data Access logs for sensitive services, kept as long as the rules require.

## Sensitive Data Protection

**Sensitive Data Protection** (formerly Cloud DLP) helps with PII:

- **Discovery** profiles BigQuery and Cloud Storage data and shows where sensitive data lives and how risky it is.
- **Inspection** finds specific types of data, such as card numbers, national ID numbers or email addresses.
- **De-identification** masks, redacts or replaces values with tokens, including format-preserving tokens that can be reversed by authorised systems.

## Worked examples

- **A health records provider** (as in the EHR Healthcare case study) signs a BAA, keeps patient data only in covered services, isolates it in dedicated projects with CMEK, and centralises audit logs with long retention.
- **A manufacturer handling EU drivers' data** (as in the KnightMotives case study) keeps that data in EU regions, minimises what it collects, and uses Sensitive Data Protection to de-identify data before analysts or partners see it.
- **An online retailer** (as in the Cymbal case study) tokenises card numbers so only the payment service is in PCI DSS scope, and inspects chat transcripts from its virtual agents for PII before they are stored for analysis.

## Try it

1. Open the Compliance Reports Manager (search for "Google Cloud Compliance Reports Manager") and find the SOC 3 report and the ISO/IEC 27018 certificate. Both are publicly available.
2. In a test project, create a bucket and upload a text file with fake data, such as a well-known test card number and an `example.com` email address.
3. Open **Security > Sensitive Data Protection**, create an inspection job for that bucket, and review the findings. Check the current pricing page first.
4. Clean up: delete the inspection job and the bucket.

## Exam tips

- "Google is certified" does not make your workload compliant: the exam expects the shared responsibility split.
- Health data in the US: a BAA plus only covered services. Card data: shrink PCI DSS scope by isolating and tokenising.
- Find or mask PII in BigQuery or Cloud Storage: Sensitive Data Protection.
- Auditors asking for Google's SOC 2 or ISO reports: the Compliance Reports Manager.

## Key terms

- **BAA:** Business Associate Agreement, the contract under HIPAA for handling protected health information.
- **Cardholder data environment:** the systems that store, process or transmit card data.
- **Tokenisation:** replacing a sensitive value with a stand-in token.
- **Audit scope:** the systems an assessment must cover.
