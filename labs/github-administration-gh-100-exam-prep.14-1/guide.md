# Lab: Read your usage and apply cost controls

**Goal:** find out which repository and runner type used the most GitHub Actions minutes in your practice organization, review a budget for Actions, confirm retention and GitHub Codespaces limits, and make one workflow cancel superseded runs.

**Where and cost:** your free practice organization (`<org>` below) in the browser. About 12 minutes. Free: your repositories are public, so Actions on standard GitHub-hosted runners costs nothing; the usage page still shows the minutes, with the full amount as a discount.

**Before you start**

- You are an owner of `<org>`. Earlier labs ran workflows in `org-handbook`, `payments-api` and `platform-workflows`, so there is usage to read. If the usage page is empty, open a pull request in `org-handbook` first to start a run.
- `org-handbook` has the `.github/workflows/docs-check.yml` workflow from the reusable workflow lab.
- Billing pages change from time to time. If a label differs, look for the same idea on the same page and check the current documentation.

## 1. Find the biggest Actions consumer

1. Open `https://github.com/<org>`, select **Settings**, then **Billing & Licensing** (under **Access** in the sidebar).
2. Open **Usage** (it may be called **Metered usage**).
3. In the filter box, select **Product** and choose **Actions**.
4. Set **Time frame** to the current month (or the last month with runs).
5. Set **Group by** to **Repository**. Note the repository with the most minutes.
6. Change **Group by** to **SKU**. Note which runner type and operating system the minutes came from (expect Linux, since every lab used `ubuntu-latest`).
7. Read the table under the chart: the gross amount and the discount should be equal, so the net amount is zero for public repositories.

CLI fallback in a Codespace: the Codespace's own token cannot read billing, so sign in as yourself first with `unset GITHUB_TOKEN` and `gh auth login --scopes admin:org` (follow the browser prompt), as in earlier labs:

```bash
gh api "/organizations/<org>/settings/billing/usage" \
  --jq '[.usageItems[] | select(.product | ascii_downcase == "actions")] | group_by(.repositoryName) | map({repo: .[0].repositoryName, quantity: (map(.quantity) | add)}) | sort_by(-.quantity)'
```

Expected output: a list of repositories with their total Actions quantity, largest first. If the call returns a 404 or a permissions error, your account or token cannot read billing through the API; use the page instead.

## 2. Review a budget for Actions

1. In **Billing & Licensing**, open **Budgets and alerts**.
2. If you see **New budget**, select it and fill in:
   - Budget Type: **Product-level budget**
   - Product: **Actions**
   - Budget scope: your organization
   - Budget: `1` (the smallest amount that makes alerts meaningful in a free organization)
   - Tick **Receive budget threshold alerts** and keep yourself as the recipient. Alerts fire at 75%, 90% and 100%.
   - Leave **Stop usage when budget limit is reached** unticked in this lab. In a real organization with paid usage, ticking it stops Actions spending at the limit.
3. Select **Create budget**.
4. If your page shows no **Budgets and alerts** entry, find where spending limits are set on the billing pages and note it instead.

Expected result: the budget is listed with its amount, scope and alert thresholds.

## 3. Confirm retention and Codespaces limits

1. Open **Settings > Actions > General** and scroll to **Artifact and log retention**. Confirm it shows `30` days (set in the Actions policies lab). If not, type `30` and select **Save**.
2. Open **Settings > Codespaces**. If you see **Policies**, select **Create Policy**, name it `cost-limits`, select **Add constraint > Maximum idle timeout**, set the maximum value to `30` minutes, add **Retention period** with a short maximum (for example 3 days) if offered, keep **All repositories** and select **Save**.
3. If your organization does not pay for codespaces, the Policies page may not apply. Instead, open your personal **Settings > Codespaces** and set **Default idle timeout** to `30` minutes and **Default retention period** to `3` days, since lab codespaces use your personal quota.

## 4. Cancel superseded runs in `org-handbook`

1. Open `https://github.com/<org>/org-handbook/blob/main/.github/workflows/docs-check.yml` and select the pencil icon.
2. Add a `concurrency` block between `on:` and `permissions:`, so the file reads:

```yaml
name: Docs check

on:
  pull_request:

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

permissions:
  contents: read

jobs:
  lint:
    uses: <org>/platform-workflows/.github/workflows/lint.yml@v1
    with:
      strict: false
```

3. Replace `<org>`, then select **Commit changes** and commit directly to `main`.
4. To see it work, open a pull request that edits `README.md`, then quickly push a second commit to the same branch (edit the file again on the branch). In the **Actions** tab, the first run shows as **Cancelled** with a message that a higher priority request was waiting.

## Check your work

- You can name the repository and the runner SKU that used the most Actions minutes, from the usage page.
- A budget for Actions exists (or you noted where spending limits are set), with alerts at 75%, 90% and 100%.
- Artifact and log retention is 30 days, and a Codespaces idle timeout and retention limit are set, for the organization or for your account.
- `docs-check.yml` in `org-handbook` has a `concurrency` group with `cancel-in-progress: true`.

## Clean up

Nothing to delete. Close the test pull request and delete its branch if you opened one. Keep the budget, the retention and Codespaces settings, and the `concurrency` block: they are part of your organization's cost controls.
