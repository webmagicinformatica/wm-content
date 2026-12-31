# Lab: Connect Azure DevOps to Defender for Cloud DevOps security, and scan a container image in GitHub Actions

## Goal

See your DevOps estate's security posture in Microsoft Defender for Cloud by connecting your Azure DevOps organization, and add container image scanning to the image you built in lab 09-2, with results in GitHub code scanning.

## Where and cost

- The Azure portal, your Azure DevOps organization and your `az401-app` repository, in the browser.
- About 30 minutes of work, plus up to 8 hours before Defender for Cloud shows the DevOps resources.
- Free: connecting Azure DevOps repositories to Defender for Cloud (foundational posture) costs nothing extra, and code scanning is free on public repositories. Don't turn on paid plans such as Defender CSPM or GitHub Advanced Security for Azure DevOps for this lab.

## Before you start

- Lab 09-2 is done: `canary/Dockerfile` and the **container** workflow exist in `az401-app`.
- Lab 13-1 is done: code scanning is on for `az401-app`.
- In Azure: **Contributor** on your subscription. In Azure DevOps: **Project Collection Administrator** and **Basic** access (the organization owner has both).
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on security scanning strategy and Defender for Cloud DevOps security in this section.

## Step 1: Allow OAuth apps in your Azure DevOps organization

1. Open **Organization settings > Policies**.
2. Under **Application connection policies**, turn **Third-party application access via OAuth** **On**. Defender for Cloud connects through OAuth.

## Step 2: Create the Azure DevOps connector

1. In the Azure portal, open **Microsoft Defender for Cloud > Environment settings > Add environment > Azure DevOps**.
2. Fill in:
   - **Connector name:** `az401-ado`
   - **Subscription:** yours; **Resource group:** `rg-az401-labs`; **Region:** one where DevOps security is available (for example East US, West Europe or East Asia; check the list in the Defender for Cloud DevOps support page)
3. Select **Next: Configure access**, then **Authorize**. Check the directory shown is the one your Azure DevOps organization uses, read the permission list and select **Accept**.
4. Under organizations, choose **all existing organizations** (or select only yours), then **Next: Review and generate** > **Create**.
5. **Environment settings** now lists `az401-ado`. Connecting also installs the **Microsoft Defender for DevOps Container Mapping** extension in your organization; you see it under **Organization settings > Extensions**.

Defender for Cloud discovers projects, repositories and pipelines in the background. It can take up to 8 hours; carry on with step 3 and come back.

## Step 3: Scan the container image in the workflow

GitHub's code scanning can take results from other tools in SARIF format. Add Trivy, an open-source scanner, to the **container** workflow.

1. Open `https://github.com/aquasecurity/trivy-action/releases`, pick the latest release and copy its **full commit SHA** (select the short hash next to the release, then copy the 40-character SHA from the URL). Pinning a third-party action to a commit SHA, not a tag, means a moved tag can't change what runs.
2. In `az401-app`, on a branch, edit `.github/workflows/container.yml`. Add `security-events: write` to `permissions` and these steps after the build step:

   ```yaml
   permissions:
     contents: read
     packages: write
     security-events: write
   ```

   ```yaml
         - name: Scan the image
           uses: aquasecurity/trivy-action@<full commit SHA>   # the release you picked
           with:
             image-ref: ghcr.io/your-account/az401-canary:${{ github.sha }}
             format: sarif
             output: trivy-results.sarif
             severity: CRITICAL,HIGH
             limit-severities-for-sarif: true
         - name: Upload scan results
           if: always()
           uses: github/codeql-action/upload-sarif@v4
           with:
             sarif_file: trivy-results.sarif
             category: container-image
   ```

3. Merge it, then run **Actions > container > Run workflow** on `main`.
4. Open **Security and quality > Code scanning**. Filter by **Tool: Trivy**. Each alert names a package in the image, its CVE and the fixed version, if there is one.

To make the scan a quality gate, add `exit-code: '1'` to the Trivy step's `with:` block: the job then fails when it finds CRITICAL or HIGH issues. Keep it off in this lab so the image still publishes.

## Step 4: Read the posture in Defender for Cloud

When discovery has finished:

1. Open **Microsoft Defender for Cloud > DevOps security**. The overview shows your Azure DevOps organization, project `az401-lab` and the Azure Repos repository `az401-app`.
2. Select the repository to see its findings and recommendations.
3. Open **Recommendations** and filter **Resource type** to Azure DevOps resources. Typical findings are about posture, for example pipelines with secrets in variables, or repositories without branch policies. Open one and read its remediation steps.

GitHub repositories can be connected the same way (**Add environment > GitHub**), but only for repositories in a GitHub organization where you're an owner; the personal-account `az401-app` can't be connected.

## Check your work

- **Environment settings** lists the `az401-ado` connector.
- The **container** workflow's run has **Scan the image** and **Upload scan results** steps, and **Security and quality > Code scanning** has Trivy alerts for `az401-canary`.
- After discovery, **DevOps security** shows your organization and repository.

## Clean up

1. Delete the connector: **Defender for Cloud > Environment settings**, select `az401-ado`, **Delete**.
2. In Azure DevOps, uninstall **Microsoft Defender for DevOps Container Mapping** (**Organization settings > Extensions**), and turn **Third-party application access via OAuth** back **Off** if you don't need it.
3. Keep the scan in the workflow. Dismiss code scanning alerts you won't fix with a reason, such as **Won't fix**.

Nothing here costs money.

## Troubleshooting

- **The Authorize window shows no organizations:** you're signed in to Azure DevOps in another directory. Open `https://aex.dev.azure.com/me`, switch the directory, then authorize again.
- **The connector shows an error about OAuth:** the policy from step 1 is off in that organization.
- **Trivy fails with `MANIFEST_UNKNOWN`:** the image tag doesn't exist yet. The scan must run after the push step, with the same tag.
- **Upload fails with `Resource not accessible by integration`:** the workflow needs `security-events: write`.
- **DevOps security is empty after 8 hours:** you need Basic access (Stakeholder isn't enough) and Project Collection Administrator in the organization.
