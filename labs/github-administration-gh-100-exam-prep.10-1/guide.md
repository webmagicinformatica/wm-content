# Lab: Restrict actions and set safe Actions defaults

**Goal:** give your practice organization a safe GitHub Actions baseline: only actions created by GitHub, by Marketplace verified creators or matching `docker/*` may run; the `GITHUB_TOKEN` is read-only by default; logs and artifacts are kept for 30 days; and first-time contributors need approval. Then prove the allow list works by running a workflow that breaks it.

**Where and cost:** your free practice organization (`<your-handle>-admin-lab`, written `<org>` below) in the browser. About 12 minutes. Free: the test workflow runs on a public repository, and it fails before any runner starts.

**Before you start**

- You are an owner of `<org>`, and the public repository `payments-api` exists from the first lab.
- These are organization-wide settings. They apply to every repository in `<org>`, which is what you want for the rest of the course.
- Actions owned by your own organization stay allowed under the choice you make below, so the shared workflow in the next lab still runs.
- Labels on this page change from time to time. If one differs, look for the same idea on the same page and check the current documentation.

## 1. Restrict which actions may run

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, expand **Actions** and select **General**.
3. Under **Policies**, leave **All repositories** selected for which repositories may use Actions.
4. Under the actions policy, select **Allow `<org>`, and select non-`<org>`, actions and reusable workflows**.
5. Tick **Allow actions created by GitHub**.
6. Tick **Allow actions by Marketplace verified creators**.
7. In **Allow or block specified actions and reusable workflows**, type `docker/*`.
8. Leave **Require actions to be pinned to a full-length commit SHA** unticked for now. (Turning it on would make every tag reference fail, including `actions/checkout@v4` in later labs.)
9. Select **Save** under the policy section.

Expected result: the page reloads with your choice selected and `docker/*` in the pattern box.

## 2. Make the token read-only by default

1. Scroll down the same page to **Workflow permissions**.
2. Select **Read repository contents and packages permissions**.
3. Make sure **Allow GitHub Actions to create and approve pull requests** is not ticked.
4. Select **Save** under this section.

Workflows that need more can still ask for it with a `permissions:` block in their YAML.

## 3. Set retention and fork approval

1. On the same page, find **Artifact and log retention**.
2. Type `30` in the days field and select **Save**. The page shows the allowed range; for public repositories it is 1 to 90 days.
3. Find the section for approval of fork pull request workflows from contributors (**Approval for running fork pull request workflows from contributors**).
4. Select **Require approval for first-time contributors** and select **Save**.

Expected result: each section shows a short confirmation after you save, and your choices stay selected when you reload the page.

### CLI fallback

The same settings through the REST API. A Codespace's built-in token cannot change organization settings, so sign in with your own account first:

```bash
unset GITHUB_TOKEN
gh auth login -h github.com -s admin:org
gh api -X PUT orgs/<org>/actions/permissions -f enabled_repositories=all -f allowed_actions=selected
gh api -X PUT orgs/<org>/actions/permissions/selected-actions -F github_owned_allowed=true -F verified_allowed=true -f 'patterns_allowed[]=docker/*'
gh api -X PUT orgs/<org>/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
gh api -X PUT orgs/<org>/actions/permissions/artifact-and-log-retention -F days=30
gh api -X PUT orgs/<org>/actions/permissions/fork-pr-contributor-approval -f approval_policy=first_time_contributors
```

The `PUT` calls print nothing when they succeed. Read the result back with `gh api orgs/<org>/actions/permissions/selected-actions`: expect `github_owned_allowed` and `verified_allowed` set to `true` and `docker/*` in `patterns_allowed`.

## 4. Break the allow list on purpose

You need an action that is not created by GitHub, not from a verified creator (verified creators are organizations, so an action in a personal account never qualifies) and not under `docker/`.

1. Open `https://github.com/<org>/payments-api`.
2. Select **Add file > Create new file**.
3. Name: `.github/workflows/policy-test.yml` (typing `/` in the name box creates the folders)
4. Paste:

```yaml
name: Policy test
on: push

jobs:
  blocked:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: peter-evans/create-or-update-comment@v4
        with:
          issue-number: 1
          body: This step should never run.
```

5. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `policy-test` and select **Propose changes**. (A branch avoids the ruleset that protects `main` in `payments-api`.) You do not need to create the pull request.
6. The push to `policy-test` starts the workflow. Open the **Actions** tab and select the **Policy test** run.

Expected result: the run fails at once and no step runs. The annotation says that `peter-evans/create-or-update-comment@v4` is not allowed in `<org>`, because actions must be from a repository owned by `<org>`, created by GitHub, verified in the GitHub Marketplace, or match `docker/*`. The exact wording can vary.

## Check your work

- **Settings > Actions > General** in `<org>` shows: your organization plus selected actions, with GitHub-created and verified creators ticked and `docker/*` listed; read-only workflow permissions with pull request approval off; retention of 30 days; approval required for first-time contributors.
- The **Policy test** run in `payments-api` failed with an error saying the action is not allowed.
- You can explain why `actions/checkout@v4` would have been allowed but the second action was not.

## Clean up

1. In `payments-api`, open the branch list (**Code > Branches**, or the branch count next to the branch selector) and delete the `policy-test` branch with the bin icon. That removes the blocked workflow file. If you opened a pull request for it, close it first.
2. Keep all the organization policies you set. Later labs rely on them.
3. If you used the CLI fallback, stop the Codespace (**Code > Codespaces > ... > Stop codespace**).
