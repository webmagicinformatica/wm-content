# Defender for Storage: activity monitoring, malware scanning and sensitive data threat detection

Contoso's customer portal lets people upload documents to a blob container, and a back-end service opens every file. One day an upload contains malware. If nothing checks it, the storage account becomes a way to deliver malware into your own systems and to your customers. **Microsoft Defender for Storage** is the Defender for Cloud plan that watches storage accounts for threats like this one, and for suspicious access to the data.

## What the plan includes

The current Defender for Storage plan (`DefenderForStorageV2`) covers Azure Blob Storage, Azure Files and Azure Data Lake Storage, agentlessly. It has three parts:

- **Activity monitoring**: analyses data-plane and control-plane telemetry, with no need to turn on resource logs, and raises alerts for suspicious access.
- **Malware scanning**: scans blobs with Microsoft Defender Antivirus, **on upload** or **on demand**.
- **Sensitive data threat detection**: uses the sensitive data discovery engine (the same one Defender CSPM uses) to find accounts that hold sensitive data, such as Microsoft Purview sensitive information types, and prioritises alerts on them. It has no extra cost.

### Pricing model

- The plan is billed **per storage account per month**. Accounts with very high transaction volumes pay extra for transactions above a monthly threshold.
- **Malware scanning** is an add-on billed **per GB scanned**. Set a **monthly cap per storage account** so a large upload can't run up a surprise bill; Defender for Cloud alerts at 75 percent of the cap and when scanning stops.
- Scanning also adds normal charges for storage reads, blob index tags and Event Grid events. Check the current pricing page.

Accounts still on the old **Defender for Storage (classic)** plan should migrate to get malware scanning and the current pricing.

## Enabling it

- **Subscription level** (recommended): every existing and new account is covered. New accounts are protected within 24 hours.
- **Per-account overrides**: a storage account can carry its own settings (`overrideSubscriptionLevelSettings`), for example a different scan cap, or the plan turned off for a test account.
- **At scale**: assign the built-in policy **Configure Microsoft Defender for Storage to be enabled** at a management group, or deploy it as code:

```bicep
targetScope = 'subscription'

resource storagePlan 'Microsoft.Security/pricings@2023-01-01' = {
  name: 'StorageAccounts'
  properties: {
    pricingTier: 'Standard'
    subPlan: 'DefenderForStorageV2'
    extensions: [
      {
        name: 'OnUploadMalwareScanning'
        isEnabled: 'True'
        additionalExtensionProperties: { CapGBPerMonthPerStorageAccount: '5000' }
      }
      { name: 'SensitiveDataDiscovery', isEnabled: 'True' }
    ]
  }
}
```

Enabling it needs **Security Admin** or **Owner** on the subscription.

## Malware scanning results

**On-upload** scanning checks each blob when it's uploaded or modified. **On-demand** scanning checks existing blobs and files: a whole account, a container, a path prefix or one blob, useful for a baseline or during an investigation. Blobs up to 50 GB and archives such as ZIP are scanned; client-side encrypted blobs can't be.

Results arrive in four ways:

| Method | Use it for |
| --- | --- |
| **Blob index tags** (`No threats found`, `Malicious`, `Error`, `Not scanned`, plus the scan time) | Quick filtering. Tags aren't tamper-resistant, so don't use them as your only control. |
| **Defender for Cloud alerts** (*Malicious file uploaded to storage account*) | Investigation and workflow automation |
| **Event Grid custom topic** | Near-real-time automated response for every result |
| **Log Analytics** (`StorageMalwareScanningResults` table) | Audit trail and compliance |

## Activity monitoring alerts

Examples of alerts include access from a **suspicious IP address** or a Tor exit node, **unusual data extraction** or unusual deletion, **anonymous access attempts** and scanning of containers, and access with a suspicious or over-permissive **SAS token**. Each alert maps to **MITRE ATT&CK** tactics, such as Exfiltration or Initial access, so you can see where it sits in an attack.

## Automated response

- **Built-in soft delete of malicious blobs**: turn it on, and blobs found malicious are soft-deleted automatically (the account needs blob soft delete).
- **Event Grid and a function**: subscribe an Azure Functions app to the custom topic; on `Malicious`, it moves the blob to a quarantine container or deletes it. Forward clean files to the processing container only after a clean result.
- **Block access with ABAC**: a condition on the readers' role allows reading only blobs tagged `No threats found`.
- **Workflow automation**: an Azure Logic Apps workflow triggered by the alert opens a ticket or notifies the owner.
- **Microsoft Sentinel**: alerts flow into Sentinel through the Defender for Cloud connector for correlation with other signals.

## Worked example

Contoso enables the plan at the subscription with a 5,000 GB monthly scan cap. The upload container's storage account sends results to an Event Grid custom topic. A customer uploads `invoice.zip`. Within moments the scan tags it **Malicious**, Defender for Cloud raises *Malicious file uploaded to storage account*, and the Event Grid event triggers a function that moves the blob to the `quarantine` container, which only the security team can read. The back-end service reads only blobs tagged `No threats found`, so it never opens the file. Because sensitive data discovery found customer data in the account, the alert is marked high priority.

## Try it

1. In a test subscription, open **Defender for Cloud > Environment settings > your subscription > Defender plans**, turn on **Storage**, and under **Settings** set a low malware scanning cap. Note the cost shown.
2. Create a test storage account and container. Wait until the account shows as protected (this can take time).
3. Upload the EICAR anti-malware test file (from eicar.org), which is harmless but detected as malware.
4. Check the blob's index tags, then **Security alerts** in Defender for Cloud.
5. Clean up: delete the storage account and set the Storage plan back to **Off** if you enabled it only for this test.

## Exam tips

- Defender for Storage is billed **per storage account**; malware scanning is **per GB** with a **monthly cap**.
- Enable at the **subscription**, with per-account overrides; use Azure Policy for scale.
- Scan results: **index tags**, **alerts**, **Event Grid** for automation, **Log Analytics** for audit.
- Sensitive data threat detection uses **sensitive data discovery** to prioritise alerts.

## Key terms

- **On-upload malware scanning**: scanning each blob as it's written.
- **On-demand scanning**: scanning existing data when you choose.
- **Blob index tags**: key-value tags that store scan results on each blob.
- **Sensitive data discovery**: the engine that finds sensitive data in storage.
