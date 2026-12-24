# Compliance, data residency and sovereignty in the cloud

A hospital wants to move patient records to the cloud. Before anyone creates a server, the legal team asks three questions: which rules apply to this data, where will it be stored, and who could ever get access to it? Those questions are about **compliance**, **data residency** and **digital sovereignty**, and the cloud gives you tools for all three, though not the answers themselves.

## Compliance

**Compliance** means following the laws, standards and contracts that apply to your organisation and its data. Common ones you will hear about:

| Name | What it is |
|---|---|
| ISO/IEC 27001 | An international standard for running an information security management system |
| SOC 2 | An independent audit report on security and related controls at a service provider |
| PCI DSS | The security standard for organisations that handle payment card data |
| HIPAA | A US law protecting health information |
| GDPR | The European Union's data protection regulation for personal data |
| Digital Personal Data Protection Act, 2023 | India's law on processing personal data |

Which ones apply depends on your industry, your customers and the countries you operate in. Your legal or compliance team decides; the cloud helps you meet them.

## Provider certifications cover their part

The big providers are audited against many standards and hold certifications for their infrastructure and many services. This follows the **shared responsibility model**: the certifications cover the provider's part, such as data centres, hardware and the services' built-in controls.

They do not make your application compliant. You still have to build and run your part in a compliant way: who can access the data, how it is encrypted, how long it is kept, and how you log and review activity. A certified platform with a public storage bucket is still a compliance failure.

## Where to find the reports

Auditors will ask for evidence of the provider's controls. Each provider publishes its audit reports and certificates in a portal:

- **AWS Artifact**
- **Microsoft Service Trust Portal**
- **Google Cloud Compliance Reports Manager**

Some reports require you to accept terms before downloading them.

## Data residency

**Data residency** means keeping data in a chosen country or region, often because a law or a contract requires it. You control it by:

- **choosing regions** in the right country for your resources and backups;
- **setting location policies** that allow resources to be created only in approved locations, so nobody creates a copy elsewhere by mistake. Examples are AWS Organizations service control policies, Azure Policy's allowed locations, and the Google Cloud resource locations organization policy;
- checking which services are **global** and may process some data outside the region, and reading each service's documentation on data location.

## Digital sovereignty

**Digital sovereignty** goes further than residency: residency answers where the data is, and sovereignty asks who controls it. It is about control: over the data, over who operates the systems, and over the software, so that a foreign government or the provider cannot access data or cut off service against your wishes.

Providers offer sovereign cloud options with extra controls, such as operations by locally based staff, separate infrastructure or limits on provider access:

- the **AWS European Sovereign Cloud**;
- **Microsoft's sovereign cloud options**;
- **Google Cloud's sovereign cloud offerings**, including partner-operated options in some countries.

Details and availability change, so check each provider's current pages.

A key tool on every cloud is **customer-managed encryption keys**: the data is encrypted with keys you control in a key management service, and in some offers, keys held outside the provider entirely. If you revoke the key, the data becomes unreadable.

## A practical checklist

1. **Know your data**: what it is, how sensitive, and which rules apply.
2. **Pick regions** that satisfy residency rules, for primary data and backups.
3. **Set location policies** so resources can only be created in approved places.
4. **Encrypt with keys you control** where the rules or risk require it.
5. **Keep audit logs** of who did what, and keep them long enough for your rules.
6. **Collect evidence**: the provider's reports plus your own controls.

## A worked example

The hospital in India decides its patient records fall under the Digital Personal Data Protection Act and its own contracts. It chooses an Indian region for the database and its backups, sets an organization-level policy allowing only Indian regions, encrypts the database with a customer-managed key, turns on audit logging, and downloads the provider's ISO/IEC 27001 and SOC 2 reports for its auditors.

## Try it

1. Open AWS Artifact, the Microsoft Service Trust Portal or Google Cloud Compliance Reports Manager.
2. Find the list of available reports and note which standards are covered.
3. Find the documentation on location policies for that cloud.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Believing a provider's certification makes your application compliant.
- Choosing the right region for data but forgetting backups and logs.
- Using global services without checking where they process data.
- Treating residency and sovereignty as the same thing.

## Key terms

- **Compliance**: meeting the laws, standards and contracts that apply.
- **Certification or attestation**: independent evidence that controls meet a standard.
- **Data residency**: keeping data in a chosen location.
- **Digital sovereignty**: control over data, operations and software.
- **Location policy**: a rule that limits where resources can be created.
- **Customer-managed key**: an encryption key you control.
