# Azure Cloud Shell, Azure CLI and Azure PowerShell

Creating one resource group in the portal takes a few clicks. Creating the same five resource groups, with the same tags, in three subscriptions, every Monday, is a job for commands. Azure gives you two command-line tools, the **Azure CLI** and **Azure PowerShell**, and a place to run them with nothing to install: **Azure Cloud Shell**.

## Azure Cloud Shell

**Azure Cloud Shell** is a **browser-based shell** that you open from the **Azure portal** (the terminal icon at the top) or directly in a browser.

- You're **already signed in** with your Azure account.
- You choose **Bash** or **PowerShell**.
- Common tools are **already installed**: the Azure CLI, Azure PowerShell, git, text editors, AzCopy, Terraform and more.
- You can attach an **Azure file share** to keep your files between sessions, or use an **ephemeral session** that keeps nothing.
- It runs on a temporary machine that Microsoft manages, so there's **nothing to install or update**.

## Azure CLI

The **Azure CLI** is a **cross-platform command-line tool**. Its commands start with **az**, followed by a group and an action:

```bash
az group create --name rg-demo --location westeurope
az vm list --output table
```

- Runs on **Windows, macOS and Linux**, in **Bash**, **PowerShell** or the **Windows Command Prompt**.
- Feels natural to people who already use **Bash** and Linux scripting.

## Azure PowerShell

**Azure PowerShell** is a set of **PowerShell cmdlets** (the **Az module**) for managing Azure. Cmdlets follow PowerShell's **Verb-Noun** pattern:

```powershell
New-AzResourceGroup -Name rg-demo -Location westeurope
Get-AzVM
```

- Runs on **Windows, macOS and Linux** with PowerShell 7.
- Feels natural to people who already use **PowerShell** and Windows administration.

## Which one should you choose?

Both tools call the **same Azure Resource Manager APIs**, so they can do the same things. Choose the one that fits **your team's skills** and existing scripts. Both can be **scripted** to repeat tasks the same way every time.

| | Azure CLI | Azure PowerShell |
|---|---|---|
| Commands | **az** group create | **New-AzResourceGroup** |
| Style | Bash-friendly | PowerShell Verb-Noun cmdlets |
| Platforms | Windows, macOS, Linux | Windows, macOS, Linux |
| In Cloud Shell | Yes | Yes |

## Getting help

Both tools explain themselves, so you don't have to memorise commands:

- In the Azure CLI, add **--help** to any command, for example **az vm create --help**, or run **az find "create a storage account"** for examples.
- In Azure PowerShell, run **Get-Help New-AzVM -Examples**, or **Get-Command -Module Az.Compute** to list the cmdlets for virtual machines.
- The CLI can print results as JSON, a **table**, TSV or YAML with **--output**; PowerShell returns objects you can pipe into other cmdlets, such as **Where-Object** and **Select-Object**.

## Scripting tips

- Keep scripts in **source control** so changes are reviewed.
- Use **variables** for names and regions, so the same script works in each subscription.
- Run a script in a **test** subscription first.

## Install locally or use Cloud Shell

You can **install** either tool on your own computer, and sign in with **az login** or **Connect-AzAccount**. Or skip the installation and use **Cloud Shell**, where both are ready to go.

## A worked example

1. An administrator opens **Cloud Shell** from the portal and chooses **Bash**.
2. They write a short script with **az group create** and **az tag create**, then run it for three subscriptions.
3. A colleague who prefers PowerShell writes the same script with **New-AzResourceGroup**.
4. Both scripts are saved to the Cloud Shell file share, ready for next Monday.

## Try it

1. Open **Cloud Shell** from the portal's top bar and choose **Bash**.
2. Run **az account show** to see your subscription.
3. Switch to **PowerShell** and run **Get-AzSubscription**. Nothing was created.

## Exam tips

- **"From a browser, with nothing to install"** = **Azure Cloud Shell**.
- **az** commands = **Azure CLI**; **Verb-Noun cmdlets** such as New-AzVM = **Azure PowerShell**.
- Both tools are **cross-platform** and do the **same jobs**.

## Key terms

- **Cmdlet**: a PowerShell command.
- **Ephemeral session**: a Cloud Shell session that doesn't keep files.
