# VM security features: Trusted Launch, secure boot, vTPM, integrity monitoring and confidential VMs

An attacker who gets administrator rights on a VM installs a bootkit: malware that loads before the operating system, below where antivirus can see it. A reboot doesn't remove it, and the VM looks healthy from inside. The defence has to start before the operating system does. That's what a VM's **security type** decides.

## Three security types

| Security type | What it protects | Use it for |
|---|---|---|
| **Standard** | Basic platform protections only | Gen1 images or sizes that don't support the others |
| **Trusted Launch** | The boot chain: secure boot, vTPM, boot integrity monitoring | Almost every Gen2 VM; it's the default |
| **Confidential VM** | Data **in use**: memory encrypted by the CPU, isolated from the host | Highly sensitive workloads where you don't want to trust the host or operator |

**Trusted Launch is the default** for new Gen2 VMs and scale sets created in the Azure portal, Azure CLI and PowerShell, and for templates and SDKs using compute API version 2025-11-01 or later when the image and size support it. It costs nothing extra.

## Trusted Launch, piece by piece

- **Secure boot**: firmware checks that the boot loader, kernel and kernel drivers are signed by trusted publishers. An unsigned component stops the boot. This blocks bootkits and rootkits.
- **vTPM**: a virtual Trusted Platform Module (TPM 2.0) dedicated to the VM, running outside the VM's reach. It stores keys and records **measurements** of each boot component (measured boot), which enables **attestation**: proof that the VM booted in a known-good state. Windows uses it for BitLocker and features such as Credential Guard.
- **Boot integrity monitoring**: the **Guest Attestation extension** sends the vTPM's measurements for remote attestation. **Microsoft Defender for Cloud** reports the attestation status and raises an alert if attestation fails: either the boot log deviates from a trusted baseline, or the attestation quote can't be verified as coming from that VM's vTPM. Attestation needs secure boot on.

### Requirements and upgrades

- **Gen2** images and a supported VM size (most current B, D, E, F and L families; some older and confidential families aren't supported). Check the supported list.
- **Existing Gen2 VMs** can be switched to Trusted Launch after creation (deallocate, change the security type, start).
- **Gen1 VMs** can be upgraded to Gen2 with Trusted Launch, with preparation of the OS disk.
- Not supported with Trusted Launch: managed images (use Azure Compute Gallery) and Linux VM hibernation.

## Confidential VMs

**Confidential VMs** are a separate security type in **Azure confidential computing**. They use hardware-based trusted execution environments: **AMD SEV-SNP** or **Intel TDX**.

- **Memory encryption**: the VM's memory is encrypted with keys the CPU holds; the host, hypervisor and Azure operators can't read it.
- **Confidential OS disk encryption**: the OS disk can be encrypted with keys bound to the VM's vTPM, so it can only be decrypted inside that VM; you can use platform-managed or customer-managed keys.
- **Attestation**: the VM proves it runs on genuine confidential hardware before keys are released to it.

They need specific confidential VM sizes and supported images, and some features differ; check the documentation for the size families and regions.

## Policy and recommendations

Defender for Cloud assesses VMs that support Trusted Launch and recommends you:

- enable **secure boot**;
- enable **vTPM**;
- install the **Guest Attestation extension**.

Azure Policy can audit or require these settings across subscriptions, and the same recommendations count towards your secure score.

## Other VM hardening

- **No public IPs**: reach VMs through Azure Bastion or just-in-time access.
- **Managed identities** instead of stored credentials.
- **Azure Update Manager** for patching on a schedule.
- **Microsoft Defender for Endpoint** (through Defender for Servers) for antimalware, EDR and vulnerability management.

## Worked example

Contoso creates a Linux VM with Trusted Launch and integrity monitoring:

```bash
az vm create \
  --resource-group rg-contoso-sec \
  --name vm-web01 \
  --image Ubuntu2204 \
  --size Standard_D2s_v5 \
  --security-type TrustedLaunch \
  --enable-secure-boot true \
  --enable-vtpm true \
  --enable-integrity-monitoring \
  --public-ip-address "" \
  --generate-ssh-keys
```

`--enable-integrity-monitoring` installs the Guest Attestation extension and turns on a system-assigned managed identity. `--public-ip-address ""` creates no public IP. In Defender for Cloud, the VM shows a healthy attestation status. When a test kernel module that isn't signed is loaded, it's blocked by secure boot and Defender for Cloud raises a low-severity alert about an untrusted Linux kernel module.

## Try it

1. In Cloud Shell, create a resource group and run the command above with your own names.
2. Open the VM's **Overview** and check **Security type**: Trusted launch, with secure boot and vTPM enabled.
3. Check **Extensions + applications** for the Guest Attestation extension.
4. Clean up: `az group delete --name rg-contoso-sec --yes`.

## Exam tips

- Bootkits and rootkits: **secure boot**. Attestation and measured boot: **vTPM**. Monitoring: **Guest Attestation extension** plus Defender for Cloud.
- Trusted Launch is the default for new Gen2 VMs and doesn't cost extra.
- Data in use, protected from the host: **confidential VMs** (AMD SEV-SNP or Intel TDX).
- Attestation fails if secure boot is disabled.

## Key terms

- **Measured boot**: recording a hash of each boot component in the TPM.
- **Attestation**: cryptographic proof of a VM's boot state or hardware.
- **Trusted execution environment**: hardware-isolated memory for a workload.
