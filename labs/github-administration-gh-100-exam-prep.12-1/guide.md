# Lab: Scope an organization secret and protect an environment secret

**Goal:** give one organization secret to one repository only, put a deployment secret behind an environment that needs your approval, and prove from the logs who could read what.

**Where and cost:** your free practice organization (`<org>` below) in the browser, with an optional Codespace for the command-line fallback. About 15 minutes. Free: both repositories are public, so organization secrets, environments with required reviewers and GitHub-hosted runner minutes cost nothing. Stop the Codespace if you open one.

**Before you start**

- Continue in `<org>` with `payments-api` and `org-handbook`. `payments-api` has the ruleset that blocks direct pushes to `main`, so you will add the workflow on a branch.
- Use dummy values only, such as `dummy-value-123`. Never put a real key in a practice organization.
- On GitHub Free, organization secrets reach public repositories only. That is fine here.

## 1. Create the organization secret with selected access

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, select **Secrets and variables > Actions**.
3. On the **Secrets** tab, select **New organization secret**.
4. Fill in:
   - Name: `LAB_API_TOKEN`
   - Secret: `dummy-value-123`
   - Repository access: **Selected repositories**
5. Select the gear icon next to the repository list, tick `payments-api` only, and select **Update selection**.
6. Select **Add secret**.

Expected result: `LAB_API_TOKEN` is listed with "1 repository" (or similar) under its access.

## 2. Create the protected environment and its secret

1. Open `https://github.com/<org>/payments-api` and select **Settings > Environments > New environment**.
2. Name: `production`. Select **Configure environment**.
3. Under **Deployment protection rules**, tick **Required reviewers**, search for your own username and add it. Leave **Prevent self-review** unticked, so you can approve your own run in this lab. Select **Save protection rules**.
4. Scroll to **Environment secrets** and select **Add environment secret**.
   - Name: `DEPLOY_KEY`
   - Value: `dummy-deploy-456`
5. Select **Add secret**.

### CLI fallback for steps 1 and 2

In a Codespace, sign in with your own account (the Codespace's token cannot manage organization secrets):

```bash
unset GITHUB_TOKEN
gh auth login -h github.com -s admin:org
gh secret set LAB_API_TOKEN --org <org> --visibility selected --repos payments-api --body dummy-value-123
gh api -X PUT repos/<org>/payments-api/environments/production -F "reviewers[][type]=User" -F "reviewers[][id]=$(gh api user --jq .id)"
gh secret set DEPLOY_KEY --env production -R <org>/payments-api --body dummy-deploy-456
gh secret list --org <org>
```

The last command lists `LAB_API_TOKEN` as visible to selected repositories (in a terminal it reads `Visible to 1 selected repository`; piped output shows `SELECTED`).

## 3. Add the two-job workflow

1. In `payments-api`, select **Add file > Create new file**.
2. Name: `.github/workflows/secrets-check.yml`
3. Paste:

```yaml
name: Secrets check

on:
  push:
    branches: [secrets-check]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  org-secret:
    runs-on: ubuntu-latest
    steps:
      - name: Is LAB_API_TOKEN set?
        env:
          TOKEN: ${{ secrets.LAB_API_TOKEN }}
        run: |
          if [ -n "$TOKEN" ]; then echo "LAB_API_TOKEN is set: $TOKEN"; else echo "LAB_API_TOKEN is empty"; fi

  deploy:
    needs: org-secret
    runs-on: ubuntu-latest
    environment: production
    steps:
      - name: Is DEPLOY_KEY set?
        env:
          KEY: ${{ secrets.DEPLOY_KEY }}
        run: |
          if [ -n "$KEY" ]; then echo "DEPLOY_KEY is set: $KEY"; else echo "DEPLOY_KEY is empty"; fi
```

4. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `secrets-check` and select **Propose changes**. You do not need to open the pull request.

The push to `secrets-check` starts the workflow. The script prints the value on purpose, so you can see masking work.

## 4. Approve the deployment and read the logs

1. Open the **Actions** tab and select the **Secrets check** run.
2. The `org-secret` job finishes first. The `deploy` job then shows **Waiting** with the message that it needs review to deploy to `production`.
3. Select **Review deployments**, tick `production`, optionally add a comment, and select **Approve and deploy**.
4. When both jobs finish, open each one:
   - `org-secret` > **Is LAB_API_TOKEN set?** prints `LAB_API_TOKEN is set: ***`.
   - `deploy` > **Is DEPLOY_KEY set?** prints `DEPLOY_KEY is set: ***`.

The values were read, but GitHub replaced them with `***` in the log.

## 5. Run the same check from `org-handbook`

`org-handbook` is not on the secret's access list. Use a one-job copy here, because naming `environment: production` would create a new, unprotected environment in this repository.

1. Open `https://github.com/<org>/org-handbook` and select **Add file > Create new file**.
2. Name: `.github/workflows/secrets-check.yml`
3. Paste:

```yaml
name: Secrets check

on:
  push:
    paths: [".github/workflows/secrets-check.yml"]

permissions:
  contents: read

jobs:
  org-secret:
    runs-on: ubuntu-latest
    steps:
      - name: Is LAB_API_TOKEN set?
        env:
          TOKEN: ${{ secrets.LAB_API_TOKEN }}
        run: |
          if [ -n "$TOKEN" ]; then echo "LAB_API_TOKEN is set: $TOKEN"; else echo "LAB_API_TOKEN is empty"; fi
```

4. Commit directly to `main`.
5. Open the **Actions** tab, open the **Secrets check** run, then the step **Is LAB_API_TOKEN set?**

Expected result: `LAB_API_TOKEN is empty`. A missing secret is an empty string, not an error, so the job still succeeds.

## Check your work

- `LAB_API_TOKEN` shows access for `payments-api` only.
- In `payments-api`, the `deploy` job waited until you approved it, then printed `DEPLOY_KEY is set: ***`; the first job printed `LAB_API_TOKEN is set: ***`.
- In `org-handbook`, the same step printed `LAB_API_TOKEN is empty`.

## Clean up

1. Organization **Settings > Secrets and variables > Actions**: delete `LAB_API_TOKEN` with the bin icon.
2. `payments-api` **Settings > Environments**: delete `production` (this also deletes `DEPLOY_KEY`).
3. `payments-api`: delete the `secrets-check` branch (**Code > Branches**, bin icon). That removes its workflow file. Close the pull request first if you opened one.
4. `org-handbook`: open `.github/workflows/secrets-check.yml`, select **...** then **Delete file**, and commit to `main`.
5. If you used a Codespace, stop it: **Code > Codespaces**, **...** next to it, **Stop codespace**.
