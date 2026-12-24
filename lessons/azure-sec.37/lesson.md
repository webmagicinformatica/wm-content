# Disk encryption for VMs: server-side encryption with customer-managed keys, encryption at host, confidential disk encryption and Azure Disk Encryption

An auditor asks Contoso two questions about a database VM. Who controls the keys that encrypt its disks? And is the temporary disk, where the database spills data, encrypted too? Every managed disk in Azure is already encrypted, so the honest answers depend on which of four encryption options the VM uses.

## The four options

| Option | Where encryption happens | Temp disk and caches | Keys |
|---|---|---|---|
| **Server-side encryption (SSE)** | In Azure Storage, always on | Not covered | Platform-managed by default; customer-managed with a **disk encryption set** |
| **Encryption at host** | On the VM's host server, end to end | Encrypted (temp disk with platform-managed keys) | Platform- or customer-managed |
| **Confidential disk encryption** | Keys bound to a confidential VM's vTPM | OS disk; temp disk is opt-in | Platform- or customer-managed |
| **Azure Disk Encryption (ADE)** | Inside the guest, with BitLocker or DM-Crypt | Encrypted | Key Vault, optional key encryption key |

**Azure Disk Encryption is scheduled for retirement on 15 September 2028.** After that date, ADE-encrypted disks fail to unlock when VMs reboot. Microsoft recommends **encryption at host** for new VMs, or confidential VMs for confidential workloads, and existing ADE VMs must migrate before the retirement date.

## Server-side encryption and customer-managed keys

SSE encrypts every managed disk, snapshot and image with 256-bit AES, at no extra cost. By default the keys are **platform-managed**. To control the keys yourself, use **customer-managed keys (CMK)**:

1. Store an RSA key (2,048, 3,072 or 4,096 bits) in **Azure Key Vault** (Premium for HSM keys) or **Managed HSM**. **Purge protection** must be on.
2. Create a **disk encryption set (DES)** that points to the key. It gets a system-assigned managed identity.
3. Give that identity access to wrap and unwrap the key.
4. Associate disks with the DES.

The key protects the data encryption key (envelope encryption), so rotation re-wraps keys without re-encrypting data. Turn on **automatic key rotation** on the DES: disks move to the newest key version within about an hour, without a VM reboot. If the key is disabled, deleted or expired, VMs using it shut down and won't start until access is restored. The key vault and DES must be in the same region as the disks.

**Double encryption at rest** adds a second platform-managed layer with a different algorithm, for disks that also use customer-managed keys.

## Encryption at host

Encryption at host makes encryption start on the host server, so the **temporary disk**, **ephemeral OS disks** and **OS and data disk caches** are encrypted at rest and data flows encrypted to storage. It doesn't use the VM's CPU. Notes:

- Register the **EncryptionAtHost** feature on the subscription first.
- Existing VMs must be deallocated to enable it.
- It can't be enabled on a VM that has ever used ADE.
- Some older VM sizes don't support it.

## Confidential disk encryption

On **confidential VMs**, confidential OS disk encryption binds the disk keys to the VM's vTPM, so the disk can only be decrypted inside that VM. It's the strongest key protection, and you can still use encryption at host for the other disks.

## Azure Disk Encryption

ADE encrypts inside the guest with **BitLocker** (Windows) or **DM-Crypt** (Linux), with keys in Key Vault. It uses the VM's CPU and doesn't work with custom Linux images. It's retiring; know it for existing VMs and for migration.

## Recommendations and policy

Defender for Cloud and Azure Policy check disk encryption, with definitions such as **Virtual machines and virtual machine scale sets should have encryption at host enabled**, and **Windows (or Linux) virtual machines should enable Azure Disk Encryption or EncryptionAtHost**. With SSE alone, the disk encryption status shows as unhealthy.

## Worked example

Contoso encrypts its database VM with its own key, end to end:

```bash
az feature register --namespace Microsoft.Compute --name EncryptionAtHost

az keyvault create -n kv-contoso-disks -g rg-contoso-sec \
  --enable-purge-protection true
kvId=$(az keyvault show -n kv-contoso-disks --query id -o tsv)
me=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee $me \
  --role "Key Vault Crypto Officer" --scope $kvId
az keyvault key create --vault-name kv-contoso-disks -n disk-key \
  --kty RSA --size 3072

keyUrl=$(az keyvault key show --vault-name kv-contoso-disks \
  -n disk-key --query key.kid -o tsv)
az disk-encryption-set create -n des-contoso -g rg-contoso-sec \
  --key-url $keyUrl --enable-auto-key-rotation true

desId=$(az disk-encryption-set show -n des-contoso -g rg-contoso-sec \
  --query identity.principalId -o tsv)
az role assignment create --assignee $desId \
  --role "Key Vault Crypto Service Encryption User" --scope $kvId

desRid=$(az disk-encryption-set show -n des-contoso -g rg-contoso-sec \
  --query id -o tsv)
az vm create -g rg-contoso-sec -n vm-db01 --image Ubuntu2204 \
  --size Standard_D4s_v5 --encryption-at-host \
  --os-disk-encryption-set $desRid --generate-ssh-keys
```

Contoso answers the auditor: its own key, rotated automatically, and the temp disk encrypted by the host.

## Try it

1. Register the feature and wait until `az feature show --namespace Microsoft.Compute --name EncryptionAtHost` shows **Registered**.
2. Run the example in a test resource group (the key vault name must be unique). New vaults use Azure RBAC, which is why you give yourself **Key Vault Crypto Officer** before creating the key; wait a minute for the role if the key creation is refused.
3. Run `az vm show -g rg-contoso-sec -n vm-db01 --query securityProfile.encryptionAtHost` and confirm it's `true`.
4. Clean up: delete the resource group, then purge-protected vaults are removed after their retention period.

## Exam tips

- Temp disk and caches encrypted, no guest CPU: **encryption at host**.
- Your own key for managed disks: a **disk encryption set** with a Key Vault key; purge protection required.
- ADE retires on 15 September 2028; migrate to encryption at host.
- Automatic key rotation is set on the disk encryption set.

## Key terms

- **Disk encryption set**: links managed disks to a customer-managed key.
- **Envelope encryption**: a key encryption key protecting data encryption keys.
- **Purge protection**: stops deleted keys being permanently removed during retention.
