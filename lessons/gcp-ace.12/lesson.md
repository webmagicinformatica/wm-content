# Notebooks on Google Cloud: Agent Platform Workbench, Colab Enterprise and BigQuery

A data team asks you for "Jupyter in the cloud". A week later, three notebook VMs with GPUs are running all weekend with nobody using them, one has a public IP address, and another reads customer data with a personal account's broad permissions. Notebooks are easy to start and easy to forget. As the cloud engineer, your job is to pick the right home for them and set them up so they are secure and switch themselves off.

## Three places to run notebooks

| | Agent Platform Workbench instances | Colab Enterprise | BigQuery Studio notebooks |
|---|---|---|---|
| What it is | A JupyterLab environment on a Compute Engine VM you configure (formerly Vertex AI Workbench) | Managed Colab notebooks with runtimes that Google runs for you | Colab Enterprise notebooks inside BigQuery |
| You manage | The instance: machine type, GPUs, disks, network | Runtime templates; no VMs to look after | Almost nothing; data stays in BigQuery |
| Good for | Long-running ML work, custom environments, GPUs | Quick shared notebooks for teams | Analysing BigQuery data with Python and SQL |

All three are part of the Gemini Enterprise Agent Platform and BigQuery tools, and all keep notebooks in your project.

## Agent Platform Workbench instances

When you create an instance (console: **Agent Platform > Workbench**, or `gcloud workbench instances create`), you choose:

- **Machine type, GPUs and disks**: a boot disk and a separate **data disk** for your home directory, which survives upgrades.
- **Network**: a VPC and subnet, and **no public IP** (use Private Google Access or Cloud NAT for outbound access).
- **Access**: either a **service account** (everyone with access to the instance acts as it) or **single-user** access, where only one named user can open JupyterLab.
- **Idle shutdown**: stop the instance after a period without activity, so it stops costing compute.

```bash
gcloud workbench instances create ml-dev \
  --location=us-central1-a --machine-type=e2-standard-4 \
  --disable-public-ip --metadata=idle-timeout-seconds=3600
gcloud workbench instances list --location=us-central1-a
gcloud workbench instances stop ml-dev --location=us-central1-a
```

You can upgrade an instance to a newer environment version, and back up the data disk with snapshots like any other disk.

## Colab Enterprise

Colab Enterprise gives each user a **runtime** created from a **runtime template**. Administrators create templates that fix the machine type, network, subnet and idle shutdown, so users can't start a large public machine by accident. Notebooks are stored in the project and shared with IAM; users need a role such as **Colab Enterprise User** (`roles/aiplatform.colabEnterpriseUser`). For Workbench, the roles are **Notebooks Admin** (`roles/notebooks.admin`) and **Notebooks Runner** (`roles/notebooks.runner`). You can also **schedule** a notebook to run, for example every morning.

## BigQuery notebooks

In **BigQuery Studio**, notebooks are Colab Enterprise notebooks next to your tables. **BigQuery DataFrames** let you work in pandas-like Python while the work runs inside BigQuery, so large data isn't copied to the notebook. Notebooks are saved as code assets in the project, alongside saved queries.

## Security and cost checklist

- No public IPs; use a private subnet.
- Run as a dedicated service account with only the data roles needed, or as the single user.
- Turn on idle shutdown everywhere, and stop or delete instances when work ends.
- Give users Workbench or Colab Enterprise roles, and data roles on only the datasets they need.
- Remember that a stopped Workbench instance still pays for its disks; deleting it removes them.

## Worked example: a safe setup for the data team

1. Create a Colab Enterprise runtime template with `e2-standard-4`, the team's private subnet and 60 minutes of idle shutdown.
2. Grant the team Colab Enterprise User and BigQuery Data Viewer on their dataset.
3. For the one engineer who needs GPUs for days, create a Workbench instance with single-user access, a GPU, no public IP and idle shutdown.

## Try it

1. Open **BigQuery Studio**, create a notebook, and run a query on a public dataset into a DataFrame.
2. In **Colab Enterprise**, look at the runtime templates page and the idle shutdown setting.
3. If you create a Workbench instance, set idle shutdown and no public IP.
4. Clean up: delete the notebook runtime and any Workbench instance (`gcloud workbench instances delete`), and delete test notebooks you no longer need.

## Exam tips

- Long-running custom ML environment with GPUs: a Workbench instance. Managed, shared notebooks without VMs: Colab Enterprise. Python on BigQuery data: BigQuery notebooks.
- Idle shutdown is the main cost control for notebooks.
- Runtime templates let admins control machine types and networks for Colab Enterprise users.
- Use no public IP and least-privilege service accounts for notebook access to data.

## Key terms

- **Workbench instance**: a JupyterLab VM in Agent Platform Workbench (formerly Vertex AI Workbench).
- **Colab Enterprise**: managed Colab notebooks and runtimes in your project.
- **Runtime template**: admin-defined settings for Colab Enterprise runtimes.
- **BigQuery DataFrames**: a pandas-like Python API that runs work in BigQuery.
- **Idle shutdown**: automatic stopping of an unused notebook runtime or instance.
