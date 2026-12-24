# Data residency and sovereignty: Assured Workloads, resource locations and sovereign cloud options

A European insurer moves its claims system to the cloud. The data protection officer has three questions. Will customer data stay in the EU? Can a foreign authority, or the cloud provider's own staff, reach it without our say? Who operates and supports the system, and from where? Each question is a different kind of control, and Google Cloud has a different tool for each.

## Three ideas that are easy to mix up

| Idea | The question | Typical controls |
|---|---|---|
| **Data residency** | Where is the data stored and processed? | Region choice, the resource locations constraint |
| **Data sovereignty** | Who controls access to the data, and under which law? | Keys you control (Cloud EKM), Access Approval, Key Access Justifications |
| **Operational sovereignty** | Who operates and supports the platform, from where? | Assured Workloads personnel controls, partner-operated sovereign clouds |

A design can meet residency without meeting sovereignty: data stored in an EU region is still readable by anyone who holds the keys and the access.

## Resource locations: an organization policy

The **resource locations** constraint, `gcp.resourceLocations`, limits where new resources can be created. You set it on the organization, a folder or a project, and it is inherited. Instead of listing every region, use **value groups** such as `in:eu-locations` (all EU locations) or `in:europe-west1-locations`.

```yaml
name: folders/FOLDER_ID/policies/gcp.resourceLocations
spec:
  rules:
  - values:
      allowedValues:
      - in:eu-locations
```

Apply it with `gcloud org-policies set-policy policy.yaml`. Three limits to remember: it applies to **new** resources, not existing ones; it covers only services that support it; and some global services store metadata outside the chosen locations. Check the list of supported services.

## Assured Workloads

**Assured Workloads** creates a folder with a **control package** for a regime, for example the EU data boundary packages, FedRAMP Moderate or High, or IL4 for US defence workloads. The package sets, on that folder:

- **location** controls (the resource locations constraint, set for you);
- **service** restrictions, so only services that meet the regime can be used;
- **personnel** controls, so support is given only by staff who meet the regime's rules, such as location or citizenship;
- **key** controls, such as requiring CMEK or offering Cloud EKM, depending on the package.

Assured Workloads also **monitors** the folder and reports violations, such as someone changing a policy it set. Which packages exist, and what each includes, changes over time: check the current list before you design.

## Controlling Google's own access

- **Access Transparency** writes near real-time logs when Google staff access your content, with the reason, such as a support case you opened.
- **Access Approval** goes further: for supported services, staff must get your explicit approval before access.

## Keys you hold

**Cloud External Key Manager (Cloud EKM)** keeps keys outside Google. With **Key Access Justifications**, every request to use the key carries a reason, and your external key manager can refuse requests you don't accept. If you refuse, the data cannot be decrypted, which gives you a technical veto rather than a contractual promise.

## Beyond the public cloud

- **Sovereign cloud offerings with local partners**: in some countries Google works with a local company that operates a sovereign version of Google Cloud under local control. Availability differs by country.
- **Google Distributed Cloud air-gapped**: Google Cloud services on hardware in your own or a partner's facility, with **no connection** to Google Cloud or the internet, for defence, intelligence and other disconnected needs.

## Check before you design

Not every service is available in every region or under every control package. Before you commit, check the product locations page, the Assured Workloads supported products list for your package, and whether the features you need (such as a specific AI model) are offered in your chosen locations.

## Worked example: the insurer

- **Residency**: an Assured Workloads folder with an EU data boundary package sets EU-only locations for all projects inside it.
- **Sovereignty**: claims data uses CMEK, with the most sensitive tables protected by Cloud EKM and Key Access Justifications. Access Approval is on.
- **Evidence**: Access Transparency logs flow to a central logging project.
- **Result**: a request to create a bucket in a US region is refused by the policy; a Google support engineer's access waits for the insurer's approval.

## Try it

1. Without an organization: open the Google Cloud locations documentation and find which regions are in the EU.
2. Run `gcloud compute regions list` and note the European regions.
3. Optional, with an organization and the Organization Policy Administrator role: apply the YAML above to a test folder, then try to create a bucket in `us-central1` in a project under it and read the error.
4. Clean up (optional step only): `gcloud org-policies delete gcp.resourceLocations --folder=FOLDER_ID`. Otherwise nothing to clean up.

## Exam tips

- "Data must stay in the EU" points to the resource locations constraint, often through Assured Workloads.
- "Only staff in a region may support us" or "FedRAMP" or "IL4" points to Assured Workloads control packages.
- "Approve before Google staff access" is Access Approval; "log Google staff access" is Access Transparency.
- "Keys never in Google, with a reason for each use" is Cloud EKM with Key Access Justifications; "fully disconnected" is Google Distributed Cloud air-gapped.

## Key terms

- **Data residency:** where data is stored and processed.
- **Value group:** a named set of locations, such as `in:eu-locations`.
- **Control package:** the set of controls Assured Workloads applies for a regime.
- **Access Approval:** your consent required before Google staff access content.
