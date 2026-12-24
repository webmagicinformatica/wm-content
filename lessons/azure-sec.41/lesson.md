# Azure Machine Configuration: auditing and enforcing settings inside servers

An auditor asks whether every Windows server enforces TLS 1.2, has a minimum password length of 14 characters and has the Guest account disabled. Azure Policy can tell you whether a VM has a public IP or encryption at host, but these settings live inside the operating system, where ordinary policy can't see. **Azure Machine Configuration**, formerly called Azure Policy guest configuration, reaches inside.

## What it does

Machine Configuration audits or configures settings inside the guest operating system, as code, for Azure VMs and Azure Arc-enabled servers. Examples:

- Operating system settings: password policy, TLS protocol settings, audit policy, services.
- Application presence or configuration: is an agent installed, is a forbidden app absent.
- Environment settings: registry keys, files, users and groups.

It works through Azure Policy, which assigns configurations to machines at scale, or you can assign a configuration to one machine directly. Each assignment is a **guest assignment**, an extension resource on the machine. A machine can have up to 50 guest assignments.

## Prerequisites

| Machine | What it needs |
|---|---|
| **Azure VM** | The **Machine Configuration extension** (Guest Configuration extension) and a **system-assigned managed identity** |
| **Arc-enabled server** | Nothing extra: the capability is built into the **Azure Connected Machine agent** |

The identity lets the machine authenticate to the Machine Configuration service to read assignments and report results. To deploy both at scale, assign the built-in initiative **Deploy prerequisites to enable Guest Configuration policies on virtual machines** to a management group, subscription or resource group. The `Microsoft.GuestConfiguration` resource provider must be registered; that happens automatically when you assign through the portal or when the subscription is in Defender for Cloud.

Inside the machine, the agent checks for new assignments every 5 minutes and re-evaluates each assigned configuration every 15 minutes. It's capped at 5% CPU so it doesn't disturb workloads.

## Built-in content and baselines

The built-in definitions and initiatives sit in the **Guest Configuration** category of Azure Policy. The most important for security are the Azure compute security baselines from the **Microsoft cloud security benchmark**:

- **Windows machines should meet requirements of the Azure compute security baseline**
- **Linux machines should meet requirements for the Azure compute security baseline**

Defender for Cloud uses the same baselines: with Defender for Servers Plan 2 it assesses OS configuration against them, using the Machine Configuration extension, and shows the failed rules as recommendations.

## Three modes

| Mode | What happens |
|---|---|
| **Audit** | Reports the state only; nothing changes on the machine |
| **Apply and monitor** | Applies the configuration once, then reports drift without fixing it |
| **Apply and autocorrect** | Applies the configuration and brings the machine back whenever it drifts |

Audit configurations use the **AuditIfNotExists** policy effect. Configurations that apply settings use **DeployIfNotExists**, so the assignment needs a managed identity with the **Guest Configuration Resource Contributor** role, and existing machines need a remediation task.

## Custom configurations

When no built-in covers your setting, write your own:

1. Write a **PowerShell Desired State Configuration (DSC)** configuration and compile it to a MOF file.
2. Package it with the **GuestConfiguration** PowerShell module: `New-GuestConfigurationPackage` creates a zip with the configuration and its modules. Type `Audit` only reports; `AuditAndSet` can apply.
3. Upload the zip to a **storage account** (blob storage), reachable through a SAS URL or a managed identity.
4. Create a policy definition from it with `New-GuestConfigurationPolicy`, choosing the mode, then publish with `New-AzPolicyDefinition` and assign it.

## Compliance results

In **Azure Policy > Compliance**, the machine shows as compliant or non-compliant. Select it and open **Guest Assignments** for the result **per setting**: which rule failed and why, for example "MinimumPasswordLength is 8, expected 14". For audit policies, fix the setting yourself or switch to an apply mode. For apply modes, create a **remediation task** so existing machines get the configuration.

## Related services

- **Azure Automanage machine best practices** used Machine Configuration to apply baselines. It retires on 30 September 2027; Microsoft recommends moving to Azure Policy.
- **Azure Update Manager** handles patching. Machine Configuration handles settings. You usually need both.

## Worked example

Contoso wants three settings on all Windows servers in a subscription: TLS 1.0 disabled, minimum password length 14, Guest account disabled.

1. Assign **Deploy prerequisites to enable Guest Configuration policies on virtual machines** to the subscription and run a remediation task.
2. Assign the Windows Azure compute security baseline in audit mode. Two days later, one server fails the password rule.
3. For TLS, the team writes a DSC configuration, packages it with type `AuditAndSet`, uploads it, and creates a policy in **Apply and autocorrect** mode.

```powershell
New-GuestConfigurationPackage -Name 'DisableTls10' `
  -Configuration './DisableTls10/localhost.mof' -Type AuditAndSet -Force

New-GuestConfigurationPolicy -PolicyId (New-Guid) `
  -ContentUri $contentUri -DisplayName 'Disable TLS 1.0' `
  -Description 'Disables TLS 1.0 on Windows servers' `
  -Path './policies' -Platform 'Windows' -PolicyVersion 1.0.0 `
  -Mode 'ApplyAndAutoCorrect'
```

When an administrator turns TLS 1.0 back on, the next evaluation turns it off again.

## Try it

1. In a test resource group, create a small Windows VM.
2. Assign the prerequisites initiative to the resource group, with a remediation task.
3. Assign **Windows machines should meet requirements of the Azure compute security baseline** to the resource group.
4. After evaluation, open the VM in **Compliance** and review **Guest Assignments**.
5. Clean up: delete both policy assignments and the resource group.

## Exam tips

- Settings **inside** the OS: **Machine Configuration**, not a standard policy effect.
- Azure VMs need the **extension and a system-assigned managed identity**; Arc servers have it built in.
- **Apply and autocorrect** fixes drift; **apply and monitor** only reports it.
- Custom content: **PowerShell DSC**, packaged and stored in a **storage account**.

## Key terms

- **Guest assignment**: a configuration assigned to one machine, with per-setting results.
- **DSC**: PowerShell Desired State Configuration, the language for configurations.
- **Drift**: a setting that changed away from the required value.
