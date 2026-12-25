# Lab: Analyse BigQuery data in a Colab Enterprise notebook and shut the runtime down

**Goal:** set up a managed notebook environment for a data team. You create a Colab Enterprise notebook, connect it to a runtime, query a public BigQuery dataset into a DataFrame, chart it, and then manage the runtime's cost: idle shutdown and deleting it when you're done.

**Where and cost:** your `ace-lab` project, in the console. About 25 minutes. The default runtime is an `e2-standard-4` VM with a disk, billed while it exists: under an hour costs well under a dollar. The query reads under 200 MB, within BigQuery's free tier. Delete the runtime at the end.

**Before you start:** watch the lesson "Notebooks on Google Cloud: Agent Platform Workbench, Colab Enterprise and BigQuery". Continue in the project from the first lab. Your user account is an Owner of the project. Menu names can differ slightly; if a label doesn't match, search the console for **Colab Enterprise**.

## Step 1: Enable the APIs

In Cloud Shell:

```bash
gcloud services enable aiplatform.googleapis.com dataform.googleapis.com compute.googleapis.com bigquery.googleapis.com
```

Colab Enterprise stores notebooks with Dataform and runs them on Compute Engine VMs that Agent Platform manages.

## Step 2: Create a notebook

1. In the console, search for **Colab Enterprise** and open it (it sits under **Agent Platform**).
2. Choose region `us-central1` if asked.
3. Select **Create notebook** (or **+ New notebook**). A new notebook opens with an empty code cell.
4. Rename it: select the title at the top and type `top-names`.

## Step 3: Connect to a runtime

1. Select **Connect** at the top right. Colab Enterprise creates a runtime from the default runtime template and connects to it. This takes a minute or two.
2. When it is connected, the button shows the runtime's RAM and disk use.

The runtime is a VM. You pay for it while it exists, whether a cell is running or not.

## Step 4: Query BigQuery into a DataFrame

1. In the first cell, paste and run (Shift+Enter):

   ```python
   from google.cloud import bigquery
   import google.auth

   _, project_id = google.auth.default()
   client = bigquery.Client(project=project_id)

   sql = """
   SELECT name, SUM(number) AS total
   FROM `bigquery-public-data.usa_names.usa_1910_current`
   WHERE year >= 2000
   GROUP BY name
   ORDER BY total DESC
   LIMIT 10
   """
   job = client.query(sql)
   df = job.to_dataframe()
   print(f"{job.total_bytes_processed / 1e6:.0f} MB processed")
   df
   ```

   The cell prints how many megabytes the query read, then a table of 10 names with totals. The notebook used your identity through Application Default Credentials: no key, no login code.

   If `project_id` comes back empty, replace it with your project id as a string, for example `"ace-lab-123456"`.

2. In a new cell, chart it:

   ```python
   df.plot.barh(x="name", y="total", figsize=(8, 4), title="Most common names since 2000")
   ```

   A horizontal bar chart appears below the cell.

3. BigQuery bills on-demand queries by bytes read. Run the same query again and compare:

   ```python
   job = client.query(sql)
   job.result()
   print(f"{job.total_bytes_processed / 1e6:.0f} MB processed, cache hit: {job.cache_hit}")
   ```

   Compare the figure with the first cell. The second run is usually a cache hit with 0 bytes processed: BigQuery returns cached results for an identical query at no charge.

## Step 5: Manage the runtime's cost

1. In Colab Enterprise, open **Runtime templates**. Open the default template, or select **New template** to see the settings: machine type, disk, network, and **Idle shutdown**, which stops a runtime after a period with no activity. Note the default idle time.
2. Open **Runtimes**. Your runtime is listed with its state, machine type and owner.

Write down for your notes when you would pick each tool: Colab Enterprise for quick, shared analysis with little set-up; Agent Platform Workbench for long-lived, customised environments; BigQuery Studio notebooks when the work is mostly SQL on BigQuery.

## Check your work

- The notebook `top-names` shows the 10-row table and the bar chart.
- You know how many bytes the query processed and saw a cache hit on the second run.
- You found the runtime's idle shutdown setting.

## Clean up

1. In **Colab Enterprise > Runtimes**, select your runtime and **Delete**. Deleting it stops all charges for the VM and its disk.
2. Optionally delete the notebook from **My notebooks**; a stored notebook costs nothing noticeable.

Check that **Runtimes** shows no runtime.

## Troubleshooting

- **Connect fails with a quota or resource error.** The region may be short of the default machine type. Create a runtime template with `e2-standard-2` in **Runtime templates**, then **Connect to a runtime** using it.
- **`403 Access Denied` on the query.** The notebook's identity needs **BigQuery Job User** in the project to run queries. As an Owner you have it; in a team, grant it to the users.
- **The notebook can't be created and mentions Dataform.** Enable `dataform.googleapis.com` and reload the page.
