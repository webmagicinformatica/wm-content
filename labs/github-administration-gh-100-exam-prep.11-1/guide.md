# Lab: Register an organization self-hosted runner in a Codespace

**Goal:** register an ephemeral self-hosted runner at organization level, run one job on it from `platform-workflows`, and watch it remove itself when the job ends.

**Where and cost:** your free practice organization (`<org>` below) in the browser, and a Codespace on `platform-workflows` that acts as the runner machine. About 15 minutes. Free: self-hosted runners use no GitHub Actions minutes; the Codespace uses your personal free quota, so stop it at the end.

**Before you start**

- You are an owner of `<org>`, and the public repository `platform-workflows` exists from the reusable workflow lab.
- A Codespace is a short-lived Linux container, which makes it a safe place to try a runner. In real life, keep self-hosted runners away from public repositories: anyone can fork one and send code to your runner. This lab allows it briefly, with an ephemeral runner that you watch, and turns it off again in Clean up.
- Runner software versions change often. Always copy the download commands from the GitHub page, not from an old guide.

## 1. Allow the Default runner group to serve public repositories

Runner groups block public repositories by default, and `platform-workflows` is public.

1. Open `https://github.com/<org>`, select **Settings**, then in the sidebar **Actions > Runner groups**.
2. Select the **Default** group.
3. Tick **Allow public repositories** and select **Save group**. Leave repository access as **All repositories**.

## 2. Copy the registration commands

1. In the sidebar, select **Actions > Runners**.
2. Select **New runner > New self-hosted runner**.
3. Choose **Linux** and architecture **x64**.
4. Keep this page open. It shows a **Download** block (create a folder, download and extract the runner package) and a **Configure** block with `./config.sh --url https://github.com/<org> --token ...`. The token is valid for about an hour and only for registration. Do not paste it anywhere else.

## 3. Start a Codespace and register the runner

1. Open `https://github.com/<org>/platform-workflows` and select **Code > Codespaces > Create codespace on main**.
2. In the Codespace terminal, run the commands from the **Download** block one by one. They create an `actions-runner` folder and extract the runner into it. Expect the last command to finish silently.
3. Run the **Configure** command, adding four options at the end:

```bash
./config.sh --url https://github.com/<org> --token <TOKEN_FROM_THE_PAGE> \
  --name codespace-lab --labels lab --ephemeral --unattended
```

Expected output: the script connects to GitHub, says the runner was added to the **Default** group, and ends with `Settings Saved.` If it reports missing libraries, run `sudo ./bin/installdependencies.sh` and run the configure command again.

4. Start the runner and leave the terminal open:

```bash
./run.sh
```

Expected output: `Connected to GitHub` and then `Listening for Jobs`.

5. Back in the browser, refresh **Settings > Actions > Runners**. `codespace-lab` is listed with the labels `self-hosted`, `Linux`, `X64` and `lab`, status **Idle**.

## 4. Send a job to the runner

1. In a new browser tab, open `https://github.com/<org>/platform-workflows` and select **Add file > Create new file**.
2. Name: `.github/workflows/runner-test.yml`
3. Paste:

```yaml
name: Runner test

on: workflow_dispatch

permissions:
  contents: read

jobs:
  where:
    runs-on: [self-hosted, lab]
    steps:
      - name: Show the machine
        run: |
          echo "Runner name: $RUNNER_NAME"
          uname -a
```

4. Select **Commit changes** and commit directly to `main`.
5. Open the **Actions** tab, select **Runner test**, then **Run workflow > Run workflow**.

## 5. Watch the job run and the runner leave

1. In the Codespace terminal, watch `./run.sh`. It prints `Running job: where`, then `Job where completed with result: Succeeded`, and then the runner exits, because it is ephemeral.
2. In the browser, open the run and the `where` job. Expand **Set up job**: it names the runner `codespace-lab`. Expand **Show the machine**: it prints `Runner name: codespace-lab` and a Linux kernel line from `uname -a`.
3. Refresh **Settings > Actions > Runners**. `codespace-lab` is gone; GitHub removed it after its one job.

CLI check (in the Codespace terminal; the list is read with your own sign-in, because the Codespace's token cannot read organization runners):

```bash
unset GITHUB_TOKEN
gh auth login -h github.com -s admin:org
gh api orgs/<org>/actions/runners --jq '.total_count, .runners[].name'
```

Expected output: `0` and no runner names once the ephemeral runner has gone.

## Check your work

- The `where` job log names `codespace-lab` as its runner.
- `codespace-lab` is no longer listed under **Settings > Actions > Runners** after the job.
- You can explain why `runs-on: [self-hosted, lab]` matched this runner and why it then disappeared.

## Clean up

1. If `./run.sh` is still running in the terminal, press `Ctrl+C`.
2. If `codespace-lab` is still listed under **Settings > Actions > Runners**, open it and select **Remove runner**, then follow the page (or run `./config.sh remove --token <REMOVAL_TOKEN>` with the token it shows).
3. Delete the runner folder: `cd ~ && rm -rf /workspaces/platform-workflows/actions-runner` (or wherever you created `actions-runner`). Do not commit it.
4. In **Settings > Actions > Runner groups > Default**, untick **Allow public repositories** and save.
5. Keep `runner-test.yml` in `platform-workflows` if you like; with no runner online, it simply waits when run.
6. Stop the Codespace: **Code > Codespaces**, then **...** next to it and **Stop codespace**.
