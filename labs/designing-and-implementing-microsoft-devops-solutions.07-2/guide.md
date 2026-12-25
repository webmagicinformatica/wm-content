# Lab: Run jobs on your own machine: a self-hosted Azure Pipelines agent and a GitHub Actions runner, with demands and labels

## Goal

Register your computer as a self-hosted agent in a new Azure Pipelines agent pool and as a self-hosted GitHub Actions runner, route jobs to them with demands and labels, and then remove both safely.

## Where and cost

- Your own computer (Linux, macOS or Windows) with a terminal, plus Azure DevOps and GitHub in the browser. Cloud Shell isn't suitable: its sessions time out.
- About 40 minutes.
- Free: one self-hosted parallel job is free in Azure DevOps, and self-hosted runner minutes are free in GitHub. Your own machine does the work.

## Before you start

- Labs 06-1 and 07-1 are done.
- Git is installed, and about 1 GB of free disk space.
- Watch the lessons on hosted versus self-hosted agents and runners, and on agent capabilities and demands, in this section.

**Security first.** A self-hosted runner runs whatever the workflow tells it to, on your computer. GitHub advises against self-hosted runners on public repositories because a pull request from a fork could run code on your machine. In this lab the workflow only runs when you start it by hand (`workflow_dispatch`), and you remove the runner at the end.

## Step 1: Create an agent pool and a PAT for registration

1. In Azure DevOps, open **Organization settings > Agent pools > Add pool**.
2. **Pool type:** **Self-hosted**. **Name:** `az401-selfhosted`. Tick **Grant access permission to all pipelines** (fine for a lab; in production, permit pipelines one by one). Select **Create**.
3. Open **User settings > Personal access tokens > New Token**:
   - **Name:** `az401-agent-registration`
   - **Expiration:** 7 days
   - **Scopes:** **Custom defined**, then **Show all scopes** > **Agent Pools: Read & manage**
4. Select **Create** and copy the token. You paste it once, into the agent's configuration prompt.

## Step 2: Install and register the agent

1. Open the pool `az401-selfhosted` > **Agents** > **New agent**. Pick your operating system and select **Download** to get the agent package. The dialog shows the exact commands for your system.
2. In a terminal (Linux or macOS shown; on Windows use the PowerShell commands from the dialog and `.\config.cmd`):

   ```bash
   mkdir ~/az401-agent && cd ~/az401-agent
   tar zxvf ~/Downloads/vsts-agent-*.tar.gz
   ./config.sh
   ```

3. Answer the prompts:
   - **Enter server URL:** `https://dev.azure.com/<your-organization>`
   - **Enter authentication type:** press Enter for **PAT**, then paste the token
   - **Enter agent pool:** `az401-selfhosted`
   - **Enter agent name:** press Enter to use your computer's name
   - **Enter work folder:** press Enter for `_work`
4. Start the agent interactively:

   ```bash
   ./run.sh
   ```

   It prints `Listening for Jobs`. In the pool's **Agents** tab, your agent is **Online**.

## Step 3: Add a capability and demand it

1. Open your agent in the pool and select **Capabilities**. Under **User-defined capabilities**, select **+ Add a new capability**: name `az401`, value `true`. Save.
2. The **System capabilities** list shows what the agent found on your machine (for example `node`, `git`, `Agent.OS`).
3. In `az401-app` on GitHub, on a branch, create `pipelines/selfhosted.yml`:

   ```yaml
   trigger: none
   pr: none

   pool:
     name: az401-selfhosted
     demands:
       - az401 -equals true
       - Agent.OS -equals Linux   # use Darwin on macOS or Windows_NT on Windows

   steps:
     - script: |
         echo "Running on $(Agent.Name), OS $(Agent.OS)"
       displayName: Where am I
   ```
4. Merge it, then **Pipelines > New pipeline > GitHub (YAML) > az401-app > Existing Azure Pipelines YAML file** > `/pipelines/selfhosted.yml` > **Run**.
5. The job runs on your machine: your terminal shows `Running job: Job`, and the log prints your computer's name.
6. Change the demand to `az401 -equals false` on a branch and run the pipeline from that branch. The job doesn't get an agent and reports `No agent found in pool az401-selfhosted which satisfies the specified demands`. Set it back.

## Step 4: Register a GitHub Actions runner with a label

1. In GitHub, open `az401-app` > **Settings > Actions > Runners > New self-hosted runner** and pick your operating system.
2. Run the **Download** commands the page shows in a new folder, for example `~/az401-runner`.
3. Run the **Configure** command from the page, adding a label. It looks like this (the token on the page is short-lived and only for registration):

   ```bash
   ./config.sh --url https://github.com/<your-account>/az401-app --token <token from the page> --labels az401
   ./run.sh
   ```

   Press Enter to accept the default runner group and name. The runner prints `Listening for Jobs`, and **Settings > Actions > Runners** shows it **Idle** with labels `self-hosted`, your OS, `X64` or `ARM64`, and `az401`.
4. On a branch, create `.github/workflows/selfhosted.yml`:

   ```yaml
   name: self-hosted demo
   on:
     workflow_dispatch:

   permissions:
     contents: read

   jobs:
     where:
       runs-on: [self-hosted, az401]
       steps:
         - run: echo "Runner $RUNNER_NAME on $RUNNER_OS"
   ```

5. Merge it, then open **Actions > self-hosted demo > Run workflow**. The job runs on your computer and prints its name.

## Step 5: Compare the options

Write down, for your team, when you'd choose each:

| Option | Good for | Watch out for |
|---|---|---|
| Microsoft-hosted agent / GitHub-hosted runner | Clean VM every job, no upkeep | Minutes or parallel-job cost, no private network access |
| Self-hosted agent or runner (this lab) | Private network access, special tools, free minutes | You patch it; jobs share state between runs |
| Managed DevOps Pools / Azure VM scale set agents | Self-hosted at scale, in your virtual network | Azure VM costs; more setup |
| GitHub larger runners with Azure private networking | Hosted runners inside your virtual network | Paid per minute; organization plans |

## Check your work

- The Azure Pipelines run ran on your agent in `az401-selfhosted`, and a run with an unmet demand found no agent.
- The GitHub workflow ran on your runner because of the `az401` label.

## Clean up

1. Stop both `run.sh` processes with Ctrl+C.
2. Remove the Azure Pipelines agent: in `~/az401-agent`, run `./config.sh remove` and paste the PAT again. Then delete the PAT (**User settings > Personal access tokens > Revoke**).
3. Remove the GitHub runner: in **Settings > Actions > Runners**, open the runner > **Remove**. Copy the removal command it shows and run it in `~/az401-runner` (`./config.sh remove --token <token>`).
4. Delete the folders `~/az401-agent` and `~/az401-runner`. Keep the `az401-selfhosted` pool or delete it in **Organization settings > Agent pools**.

Nothing here costs money.

## Troubleshooting

- **`VS30063: You are not authorized`:** the PAT lacks **Agent Pools: Read & manage**, has expired, or was made in another organization.
- **The run stays queued:** the agent is offline (start `./run.sh`), the pipeline isn't permitted to use the pool, or a demand doesn't match. The run's log says which.
- **The GitHub job waits for a runner:** the `runs-on` labels must all be on one runner. Check the runner's labels in **Settings > Actions > Runners**.
- **macOS blocks the agent:** run `xattr -c ~/Downloads/vsts-agent-*.tar.gz` before extracting, as the agent docs suggest.
