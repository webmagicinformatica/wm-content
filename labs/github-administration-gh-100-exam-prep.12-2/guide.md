# Lab: Read a workflow's OIDC token claims and customise the subject for your organization

**Goal:** see what a cloud provider would check before trusting a workflow, without storing any cloud secret: request a GitHub Actions OIDC token in a workflow, print its claims (never the token), compare a branch job with an environment job, then customise the organization's subject-claim template with the REST API and see the `sub` claim change.

**Where and cost:** your free organization `<org>` on github.com, its public repository `payments-api` with the `production` environment, and the admin Codespace from the first lab. No cloud account is needed. Free; the workflow uses a minute of GitHub-hosted runner time. About 25 minutes.

## Before you start

- You did "Scope an organization secret and protect an environment secret". Its clean-up deleted the `production` environment, so recreate it with you as a required reviewer, in **Settings > Environments > New environment** of `payments-api` (add yourself under **Required reviewers**), or from the admin Codespace:

  ```bash
  gh api -X PUT repos/<org>/payments-api/environments/production -F "reviewers[][type]=User" -F "reviewers[][id]=$(gh api user --jq .id)"
  ```
- Your admin Codespace's `gh` login has the `admin:org` scope (from the first lab). Every new Codespace terminal sets `GITHUB_TOKEN`, which takes priority over that login, so in each new terminal run `unset GITHUB_TOKEN`; then `gh auth status` shows your own login with `admin:org`. Replace `<org>` everywhere with your organization's name.
- Watch the lessons "Designing secret scope and access for an organization" and "OIDC to Azure and AWS in practice" first.

## 1. Why OIDC

A long-lived cloud key stored as a secret works anywhere, for anyone who steals it. With OIDC, a job asks GitHub for a short-lived signed token that says *which* repository, branch, environment and workflow it is. The cloud provider checks those claims against a trust policy and returns short-lived cloud credentials. Nothing long-lived is stored in GitHub. This lab stops at the GitHub side: the claims a trust policy would match.

## 2. A workflow that prints its claims

1. Open `https://github.com/<org>/payments-api` and select **Add file > Create new file**. Name: `.github/workflows/oidc-claims.yml`. Paste:

```yaml
name: OIDC claims
on: push

permissions:
  contents: read
  id-token: write

jobs:
  branch-job:
    runs-on: ubuntu-latest
    steps:
      - name: Print the token's claims (not the token)
        run: |
          RESP=$(curl -sS -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=lab-demo")
          echo "$RESP" | jq -r .value | cut -d. -f2 | python3 -c 'import sys,base64,json; p=sys.stdin.read().strip(); p+="="*(-len(p)%4); print(json.dumps(json.loads(base64.urlsafe_b64decode(p))))' \
            | jq '{sub, aud, iss, repository, ref, environment, job_workflow_ref, runner_environment, repository_owner_id}'

  environment-job:
    needs: branch-job
    runs-on: ubuntu-latest
    environment: production
    steps:
      - name: Print the token's claims (not the token)
        run: |
          RESP=$(curl -sS -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=lab-demo")
          echo "$RESP" | jq -r .value | cut -d. -f2 | python3 -c 'import sys,base64,json; p=sys.stdin.read().strip(); p+="="*(-len(p)%4); print(json.dumps(json.loads(base64.urlsafe_b64decode(p))))' \
            | jq '{sub, aud, environment, job_workflow_ref}'
```

`id-token: write` lets a job request a token; without it the two variables aren't set. A JWT has three dot-separated parts: header, claims and signature. The `cut -d. -f2` keeps only the claims part and decodes it, so the token itself never reaches the log. Treat a real token like a password: it's valid for a few minutes, for anyone who has it.

2. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `oidc-test`, and select **Propose changes**. You don't need to create the pull request.

## 3. Read the claims

3. Open the **Actions** tab and the **OIDC claims** run. Open **branch-job** and its step. You see JSON like:

```json
{
  "sub": "repo:<org>/payments-api:ref:refs/heads/oidc-test",
  "aud": "lab-demo",
  "iss": "https://token.actions.githubusercontent.com",
  "repository": "<org>/payments-api",
  "ref": "refs/heads/oidc-test",
  "environment": null,
  "job_workflow_ref": "<org>/payments-api/.github/workflows/oidc-claims.yml@refs/heads/oidc-test",
  "runner_environment": "github-hosted",
  "repository_owner_id": "..."
}
```

Repositories created after mid-July 2026 get an immutable subject format by default, which adds the numeric owner and repository IDs: `repo:<org>@<owner-id>/payments-api@<repo-id>:ref:refs/heads/oidc-test`. The IDs stay the same when a repository is renamed, and a repository deleted and recreated under the same name gets a new ID, so a trust policy can't be fooled by someone who takes over an old name. Note which form you see.

`aud` is the audience you asked for (`lab-demo`); without `audience=` it defaults to your organization's URL. A cloud trust policy checks `iss`, `aud` and `sub`.

4. The **environment-job** is waiting for approval, because `production` has a required reviewer. Select **Review deployments**, tick `production` and **Approve and deploy**. When it finishes, open its step: `sub` now ends in `:environment:production` instead of the branch, and `environment` is `production`. A trust policy that matches the environment subject only gives cloud access to jobs that passed the environment's protection rules: your approval in this case.

## 4. Customise the subject for the organization

5. In your admin Codespace, read the organization's current template:

```bash
gh api orgs/<org>/actions/oidc/customization/sub
```

It shows `include_claim_keys` (the claims joined into `sub`), for example `["repo","context"]`, and possibly other fields such as `use_immutable_subject`.

6. Add the workflow file to the subject, so a cloud role can trust one specific workflow:

```bash
gh api -X PUT orgs/<org>/actions/oidc/customization/sub \
  -f 'include_claim_keys[]=repo' -f 'include_claim_keys[]=context' -f 'include_claim_keys[]=job_workflow_ref'
gh api orgs/<org>/actions/oidc/customization/sub
```

The `PUT` prints nothing (status 201), and the read shows the three keys.

7. An organization template applies to no repository, new or existing, until the repository opts in. Opt `payments-api` in:

```bash
gh api -X PUT repos/<org>/payments-api/actions/oidc/customization/sub -F use_default=false
gh api repos/<org>/payments-api/actions/oidc/customization/sub
```

8. On github.com, open the last **OIDC claims** run and select **Re-run all jobs** (approve `production` again when asked). In **branch-job**, `sub` now has three parts, for example `repo:<org>/payments-api:ref:refs/heads/oidc-test:job_workflow_ref:<org>/payments-api/.github/workflows/oidc-claims.yml@refs/heads/oidc-test` (with IDs if your repository uses the immutable form). Any cloud trust policy written for the old `sub` would now stop matching, which is why you change templates before writing trust policies, not after.

## Check your work

- The **branch-job** log shows claims with `aud` `lab-demo` and a `sub` for the `oidc-test` branch; no token string appears in the log.
- The **environment-job** `sub` ends in `environment:production`.
- After the customisation, `sub` includes `job_workflow_ref`.

## Clean up

1. Put the templates back:

```bash
gh api -X PUT orgs/<org>/actions/oidc/customization/sub -f 'include_claim_keys[]=repo' -f 'include_claim_keys[]=context'
gh api -X PUT repos/<org>/payments-api/actions/oidc/customization/sub -F use_default=true
```

2. In `payments-api`, delete the `oidc-test` branch (**Code > Branches**, bin icon). Close the pull request first if you opened one.
3. In `payments-api` **Settings > Environments**, delete `production`.
4. Stop the Codespace.

## Troubleshooting

- **The step prints a Python traceback, `jq: error` or `null`.** The token request failed, usually because `id-token: write` is missing from `permissions`. Check the file's `permissions` block.
- **`gh api` returns `403` or `Resource not accessible`.** Run `unset GITHUB_TOKEN` in this terminal, so `gh` uses your own login instead of the Codespace's token. If it still fails, run `gh auth login --hostname github.com --git-protocol https --web --scopes admin:org` as in the first lab.
- **The environment job doesn't wait for approval.** The `production` environment has no required reviewer. That's fine for this lab; the `sub` still shows the environment.
