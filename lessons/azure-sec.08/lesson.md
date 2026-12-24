# Defender for Key Vault and secrets scanning with Defender CSPM

A developer leaves a storage connection string in a config file on a VM. A month later, someone reads secrets from the production vault from an IP address nobody recognises. One secret never reached a vault; the other vault is being misused. Microsoft Defender for Cloud covers both, with two separate features.

## Microsoft Defender for Key Vault

**Defender for Key Vault** is a workload protection plan in Defender for Cloud. It watches access to your vaults and raises a security alert when something looks unusual.

- **Billing**: per vault per month. Check the current pricing page for the price.
- **Agentless**: you turn it on for a subscription (or a resource); nothing is installed and you don't need to enable diagnostic logs for it to work.
- **Where alerts appear**: the vault's **Security** page, the Defender for Cloud **Security alerts** page and the Microsoft Defender portal.

Typical detections include:

- access from a **suspicious IP address** or a **Tor exit node**;
- an **unusual application** or **unusual user** accessing a vault;
- an **unusually high volume of operations**, such as many secrets listed or read in a short time;
- **suspicious policy changes** followed by secret queries, a classic sign of someone giving themselves access and then reading everything.

Enable it in the portal under **Defender for Cloud > Environment settings > your subscription > Defender plans > Key Vault**, or from the CLI:

```bash
az security pricing create --name KeyVaults --tier Standard
```

## Triage a Key Vault alert

Every alert answers three questions: **who** (the object ID or user principal name; an application has no UPN), **from where** (the caller IP; traffic from outside Azure has no object ID) and **which operations** (for example `SecretGet` or `SecretList`, and which objects were read).

Then work through four steps:

1. **Identify the source.** Ask the user or the application's owner. Don't dismiss an alert because you recognise the name: stolen credentials look like a known user.
2. **Respond.** For an unknown IP, turn on the vault firewall and allow only trusted networks or private endpoints. For an unauthorised user or app, remove its role assignment or access policy. If the caller holds a Microsoft Entra role, involve the identity team.
3. **Measure the impact.** The alert lists the secrets accessed and when; diagnostic logs show earlier operations.
4. **Take action.** **Rotate every secret, key and certificate** the caller read, and disable the old versions.

## Secrets scanning in Defender CSPM

**Secrets scanning** finds secrets **outside** a vault: connection strings, SSH private keys, SAS tokens, cloud access keys and other plaintext credentials.

| Where it scans | How | Plan needed |
| --- | --- | --- |
| **Machines** (Azure VMs, AWS EC2, GCP VM instances) | Agentless machine scanning reads a disk snapshot; no agent, no performance impact | Defender CSPM, or Defender for Servers Plan 2 |
| **Code repositories** | DevOps security scanning of connected repositories, for example Azure DevOps | Defender CSPM |
| **Cloud deployments** | Agentless scanning of infrastructure-as-code deployment resources, such as ARM templates and resource definitions | Defender CSPM |

Supported platforms and secret types change, so check the current documentation.

### Foundational CSPM vs Defender CSPM

The **foundational CSPM** capabilities are free and on for every subscription: recommendations against the Microsoft cloud security benchmark and the secure score. They **don't** include secrets scanning, attack paths or the cloud security explorer. Those come with the paid **Defender CSPM** plan (machine scanning also comes with Defender for Servers Plan 2).

### Where the findings appear

- **Recommendations**, under the *Remediate vulnerabilities* control: **Machines should have secrets findings resolved** for Azure, with equivalents for EC2 and GCP VM instances.
- **Asset inventory**: the secrets found on a specific machine.
- **Attack paths**, for example *Exposed Vulnerable VM has insecure secrets that are used to authenticate to a storage account*.
- **Cloud security explorer** templates, such as *VM with plaintext secret that can authenticate to a storage account*.

The attack path shows what a leaked secret **unlocks**.

## Fixing an exposed secret

Always in this order:

1. **Rotate** the credential at its source, because anyone who read the file may already have it.
2. **Move** the new value into Key Vault, and delete it from the disk, repository history or template.
3. **Remove the need for a secret** where you can: use a **managed identity** for Azure-to-Azure access, and Key Vault references in App Service or deployment parameters.

## Worked example

Defender for Cloud shows *Machines should have secrets findings resolved* on `vm-web-01`. The finding is a plaintext storage account connection string in `/opt/app/appsettings.json`, and an attack path links it to `stcontosodata`. The same week, Defender for Key Vault raises *Access from a suspicious IP address to a key vault* for `kv-contoso-prod`: `SecretList` and `SecretGet` from 203.0.113.45 by a service principal.

The engineer confirms 203.0.113.45 isn't theirs. She removes the principal's **Key Vault Secrets User** assignment, enables the vault firewall and rotates the three secrets that were read. On the VM, she rotates the storage key, gives the VM a managed identity with **Storage Blob Data Reader**, and deletes the string. The next scan clears the recommendation.

## Try it

1. In a test subscription, open **Defender for Cloud > Environment settings > your subscription > Defender plans**. Note the cost shown, then turn on **Key Vault**.
2. Open a test vault's **Security** page. To see an alert, follow Microsoft's current guidance for simulating one, then read its fields.
3. If Defender CSPM is on, open **Recommendations** and search for *secrets findings*, then open **Cloud security explorer** and run a secrets template.
4. Clean up: turn the Key Vault plan back to **Off** if you enabled it only for this test.

## Exam tips

- Defender for Key Vault is **agentless**, billed **per vault per month**, and alerts on unusual access patterns, not on vault misconfigurations.
- After a confirmed alert: restrict network access, remove the caller's access, then **rotate** what was read.
- Secrets scanning needs **Defender CSPM** (or Defender for Servers Plan 2 for machines); foundational CSPM doesn't include it.
- Fix exposed secrets by rotating, moving them to Key Vault and replacing them with **managed identities**.

## Key terms

- **Defender for Key Vault**: the Defender for Cloud plan that detects unusual access to vaults.
- **Agentless machine scanning**: snapshot-based scanning of VM disks with no agent.
- **Attack path**: a chain of exploitable steps from an exposed asset to a high-impact one.
- **Cloud security explorer**: a query tool over the cloud security graph.
