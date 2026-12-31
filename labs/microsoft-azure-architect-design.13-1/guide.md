# Lab: Assess servers for migration with Azure Catalyst (formerly Azure Migrate) using an imported inventory

**Goal:** run the first two phases of a migration without installing anything: create a project in Azure Catalyst (formerly Azure Migrate), import a small server inventory from a CSV file, create an Azure VM assessment, and read its readiness, recommended sizes and monthly cost estimate.

**Where and cost:** your own Azure subscription: the Azure portal and Azure Cloud Shell (Bash). About 35 minutes. Discovery and assessment are free; no servers or appliances are created.

**Before you start:** sign in as Owner of the practice subscription (creating a project needs Azure Migrate Owner or higher). Watch the lessons on migration in this section. The CSV import is the documented way to assess servers when you can't deploy the discovery appliance yet (for example, from a CMDB export or RVTools).

## 1. Create the project

1. In Cloud Shell:

   ```bash
   RG=rg-az305-migrate
   az group create -n $RG -l westeurope
   az provider register --namespace Microsoft.Migrate --wait
   az provider register --namespace Microsoft.OffAzure --wait
   ```

2. In the portal, search for **Catalyst** and open **Azure Catalyst** (formerly Azure Migrate). Select **Get started > Create project** (portal labels change: look for **Create project** nearby).
3. Choose your subscription, resource group `rg-az305-migrate`, project name `migrate-az305` and a **Geography** such as **Europe** (where the project's metadata is stored). Select **Create**.

## 2. Import an inventory

1. In the project, select **Discover > Import using CSV**.
2. Select **Download** to get the template. Open it in a spreadsheet; required columns are marked with `*`.
3. Fill in four servers (leave optional columns empty):

   | Server name | Cores | Memory (In MB) | OS name | OS version | Number of disks | Disk 1 size (In GB) | CPU utilization percentage | Memory utilization percentage |
   |---|---|---|---|---|---|---|---|---|
   | web01 | 2 | 4096 | Ubuntu Linux | 22.04 | 1 | 64 | 20 | 40 |
   | web02 | 2 | 4096 | Ubuntu Linux | 22.04 | 1 | 64 | 25 | 45 |
   | app01 | 4 | 16384 | Windows Server 2019 Datacenter | | 1 | 128 | 35 | 60 |
   | sql01 | 8 | 65536 | Windows Server 2016 Datacenter | | 1 | 512 | 50 | 80 |

   Use the template's exact column headers, save as CSV, and keep the template's header row.
4. Back in **Discover**, upload the file and select **Import**. When the status shows the import completed (a minute or two; warnings about empty optional columns are fine), close the pane.
5. Open **Explore inventory > All inventory** (the project's discovered servers). The four servers are listed with source **Import**.

## 3. Create an Azure VM assessment

1. In **All inventory** (or **Infrastructure**), select the four imported servers, then select **Create assessment**.
2. Name it `assess-az305`, check that the four servers are listed, and select **Next**. On the **General** tab, set:
   - **Target region:** West Europe.
   - **Sizing criteria:** **Performance-based** (it uses the utilisation columns you filled in), with **Comfort factor** 1.3.
   - **Pricing:** **Pay as you go**; note the **Reserved Instances** and **Azure Hybrid Benefit** options and what they'd change.
3. Select **Next**, keep the **Advanced** defaults, continue to **Review + create assessment** and select **Create assessment**. Find it under **Plan > Assessments > Workloads**.

## 4. Read the results

Open the assessment (it computes in a minute or two):

1. **Azure readiness:** each server is **Ready**, **Ready with conditions** or **Not ready**, with the reason. Windows Server 2016 and Ubuntu 22.04 are supported; check whether any server shows conditions and why.
2. **Recommended size:** the VM size for each server, picked from the cores, memory and utilisation with the comfort factor.
3. **Monthly cost estimate:** compute and storage per server, and the total.
4. Change one setting (for example, switch on Azure Hybrid Benefit, or sizing criteria **As on-premises**), recalculate, and note how the total changes.

Record your migration choice for `sql01`: an Azure SQL Managed Instance or SQL Server on an Azure VM, and why. (An Azure SQL assessment needs SQL data the import file doesn't include; in a real project the appliance collects it.)

## Check your work

- The project shows four discovered servers from the import.
- `assess-az305` lists readiness, a recommended size and a monthly cost for each server.
- You noted the effect of one assessment setting on the total cost.

## Clean up

```bash
az group delete -n rg-az305-migrate --yes
```

Deleting the resource group deletes the project and its imported data.

## Troubleshooting

- **The import fails with column errors:** you changed or removed a header. Download the template again and paste your rows under its headers.
- **The assessment says the servers lack performance data:** use **As on-premises** sizing, or fill in the utilisation columns and import again.
- **`Create project` asks for a resource provider:** run the `az provider register` commands and wait for them to finish.
