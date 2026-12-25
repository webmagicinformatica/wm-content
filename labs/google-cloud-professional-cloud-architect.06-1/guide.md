# Lab: Assess a server estate in Migration Center and compare TCO with two sets of preferences

**Goal:** practise the first phase of a migration: discover, assess, plan. You import a small server inventory into Migration Center from its CSV templates, group the servers into a first migration wave, and generate a TCO and pricing report that compares two sets of migration preferences: on-demand pricing and a committed use discount.

**Where and cost:** your `pca-lab` project, in the console, with Cloud Shell to download the templates. About 30 minutes. Migration Center has no charge, and this lab creates no billable resources.

**Before you start:** watch the lessons "Migration Center: discovery, assessment, TCO and planning migration waves" and "Licensing and the financial impact of a migration: BYOL, licence-included images and TCO". Continue in the project from the first lab. Your user account is an Owner of the project. Menu names in Migration Center change from time to time: if a label differs, look for the closest match.

## Step 1: Turn on Migration Center

1. In the console, search for **Migration Center** and open it.
2. If you see a **Get started** page, select it, then:
   - Choose a **Region** to store your migration data, for example `us-central1`.
   - Leave the default for discovery client and collection settings, and finish the set-up. This enables the Migration Center API.

   **CLI alternative for the API:** `gcloud services enable migrationcenter.googleapis.com`.

## Step 2: Download the inventory templates

In a real assessment, you collect data with the discovery client or import from tools such as RVTools. Here you use Google's CSV templates, which already contain five sample servers.

In Cloud Shell, download the machine and disk templates, then download them to your computer:

```bash
mkdir -p ~/mc-lab && cd ~/mc-lab
curl -sSO https://storage.googleapis.com/mc-release/mc-templates/vmInfo.csv
curl -sSO https://storage.googleapis.com/mc-release/mc-templates/diskInfo.csv
cut -d, -f1,2,10,11 vmInfo.csv
cloudshell download vmInfo.csv
cloudshell download diskInfo.csv
```

The `cut` command shows each server's id, name, core count and memory, for example `vmname-1` with 4 cores and 8 GiB. The last two commands open download prompts in your browser; save both files.

`vmInfo.csv` is the one table every import needs. `diskInfo.csv` adds disk sizes, so the report can price storage too.

## Step 3: Import the files

1. In **Migration Center**, open **Data import**.
2. Select **Add data > Upload files**.
3. Enter a name, for example `lab-inventory`.
4. For **File format**, select **Manually populated CSV templates**.
5. Select **Select files to upload** and choose both files. Select **Upload files**.
6. When validation succeeds, select **Import data**, then **Confirm**.

The **File uploads** tab shows the import as completed after a minute or two. Open **Assets** (in some consoles, **Discovery > Assets**): the five servers `vmname-1` to `vmname-5` are listed with their cores, memory and operating system.

If validation fails, the page lists the row and column at fault. The unmodified templates validate as they are.

## Step 4: Group the servers into a wave

A group is the unit you assess and price, for example one application or one migration wave.

1. Open **Groups** and select **Create group**.
2. Name: `wave-1`. Add the four Linux servers (`vmname-1`, `vmname-3`, `vmname-4`, `vmname-5`) and select **Create**.

   Leave the Windows server `vmname-2` out: it is a candidate for a later wave once licensing is decided, which is a common reason to split waves.

## Step 5: Create two sets of migration preferences

Migration preferences tell the report what target you assume: region, pricing model, machine series and sizing.

1. Open **Migration preferences** (it may be under **Settings** or **Reports**). A default set already exists.
2. Create a set named `on-demand`:
   - **Region:** `us-central1`.
   - **Commitment plan** or pricing: on-demand (no commitment).
   - **Sizing:** based on the source specification, or the default.
3. Create a second set named `cud-3y`, identical except for a **3-year commitment**.

## Step 6: Generate and read the report

1. Open **Reports** and select **Create report** (the report type is **TCO and detailed pricing**).
2. Name: `wave-1-tco`. Select the group `wave-1`.
3. On the page that assigns preferences, expand `wave-1` and assign both `on-demand` and `cud-3y`. Select **Generate report**.
4. When the report is ready, open it and look at:
   - The estimated monthly cost of `wave-1` on Compute Engine with each preference set.
   - The recommended machine type for each server.
   - The difference between the two sets: what the commitment saves, and what it commits you to.

5. Write three lines for your notes: the cheaper option and by how much, the risk of a 3-year commitment for servers you may later move to containers, and what extra data (performance data in `perfInfo.csv`) would let the report right-size instead of copying the source sizes.

Optionally, select **Export** to download the report as a spreadsheet or slides for a stakeholder review.

## Check your work

- **Assets** lists the five servers from the templates.
- The group `wave-1` holds the four Linux servers.
- The report `wave-1-tco` shows costs for both preference sets, and you can name the cheaper one.

## Clean up

Nothing here costs money. To tidy up, delete the report, the group and the two preference sets, and in **Assets** select the five servers and delete them. In Cloud Shell:

```bash
rm -rf ~/mc-lab
```

## Troubleshooting

- **There is no Upload files option.** Finish the Migration Center set-up in step 1 first, and check that your account has the **Migration Center Admin** role or is an Owner.
- **The report shows no cost for a server.** That server is missing a required value, such as cores or memory. The unmodified templates include them; if you edited the file, compare it with the original.
- **The menus don't match these steps.** Migration Center moves pages between releases. Search the console for "Migration Center reports" and follow the current "Generate TCO reports" documentation.
