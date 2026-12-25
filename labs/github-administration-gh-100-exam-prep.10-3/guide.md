# Lab: Require SHA-pinned actions and block one action by name

**Goal:** tighten your organization's Actions policy two more ways: require every action to be pinned to a full-length commit SHA, and block one specific action even though a wider pattern allows it. Then see a tag reference fail, fix it with a SHA, and see the blocked action refused.

**Where and cost:** your free organization `<org>` on github.com, its public repository `payments-api`, and the admin Codespace from the first lab. Free; the test workflows use a few minutes of GitHub-hosted runner time, which is free for public repositories. About 20 minutes.

## Before you start

- You did "Restrict actions and set safe Actions defaults": `<org>` allows actions from your organization, GitHub-created actions, verified creators and the pattern `docker/*`.
- Replace `<org>` everywhere with your organization's name, for example `octo-learner-admin-lab`.
- This lab turns on a policy that would break the later labs' `actions/checkout@v4` references, so the clean-up turns it off again. Don't skip the clean-up.

## 1. Why pin to a SHA

A tag such as `v4` can be moved by whoever controls the action's repository, so `uses: actions/checkout@v4` runs whatever code the tag points to today. A full 40-character commit SHA can't be moved. That's why supply-chain guidance recommends SHA pinning, and why GitHub added a policy to enforce it.

## 2. Find the SHAs

1. Open your admin Codespace (from the first lab) and check you're logged in with your own account:

```bash
unset GITHUB_TOKEN
gh auth status
```

2. Look up the commits that two tags point to:

```bash
gh api repos/actions/checkout/commits/v4 --jq .sha
gh api repos/docker/login-action/commits/v3 --jq .sha
```

Each prints a 40-character hex SHA. Keep both; you'll paste them below.

## 3. Turn on the policy and a block entry

3. Open `https://github.com/organizations/<org>/settings/actions` (**Settings > Actions > General**).
4. Under **Policies**, keep your current option (your organization plus selected actions) and tick **Require actions to be pinned to a full-length commit SHA**.
5. In the list of allowed actions and reusable workflows, the entry `docker/*` is already there. Add a block entry after it, so the field reads:

```text
docker/*, !docker/login-action@*
```

The `!` prefix blocks a pattern. Block entries are evaluated last and win over any entry that would allow the action: every `docker/` action is still allowed except `docker/login-action`, at any version.

6. Select **Save**.

## 4. A tag reference fails

7. Open `https://github.com/<org>/payments-api` and select **Add file > Create new file**.
8. Name: `.github/workflows/pin-test.yml`. Paste:

```yaml
name: Pin test
on: push

permissions:
  contents: read

jobs:
  checkout:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: ls
```

9. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `pin-test`, and select **Propose changes**. You don't need to create the pull request.
10. Open the **Actions** tab and the **Pin test** run. It fails at once without running a step, with an annotation saying that `actions/checkout@v4` must be pinned to a full-length commit SHA. (The wording can vary; it names the action and the pinning rule.) `actions/checkout` is allowed by your policy; the reference is what's refused.

## 5. Pin it

11. Switch to the `pin-test` branch, open `.github/workflows/pin-test.yml` and select the pencil icon. Replace the `uses` line with your SHA from step 2, keeping the tag as a comment:

```yaml
      - uses: actions/checkout@<checkout-sha> # v4
```

12. Commit to `pin-test`. The new run succeeds and lists the repository's files. The `# v4` comment is for people (and for Dependabot, which updates SHA-pinned actions and keeps the comment in step).

## 6. The blocked action

13. Edit the file again and add a step that uses the blocked action, pinned, so pinning isn't the problem:

```yaml
      - uses: docker/login-action@<login-action-sha> # v3
        with:
          username: example
          password: not-a-real-password
```

14. Commit to `pin-test`. The run fails at once again, now with an annotation that `docker/login-action` is not allowed in `<org>`. It was refused although it's pinned and matches `docker/*`: the `!` entry was evaluated last.

## Check your work

- The first **Pin test** run failed on the unpinned `actions/checkout@v4`, the second (pinned) run succeeded, and the third failed because `docker/login-action` is blocked.
- You can explain why a SHA is safer than a tag, and why `!docker/login-action@*` wins over `docker/*`.

## Clean up

1. In **Settings > Actions > General**, untick **Require actions to be pinned to a full-length commit SHA**, remove `, !docker/login-action@*` so the list is `docker/*` again, and select **Save**. Later labs use tag references such as `actions/checkout@v4`.
2. In `payments-api`, delete the `pin-test` branch (**Code > Branches**, bin icon). Close the pull request first if you opened one.
3. Stop the Codespace (**Code > Codespaces > ... > Stop codespace**).

## Troubleshooting

- **The checkbox isn't on the page.** It appears under each policy option except when Actions is disabled. Check an option other than **Disable actions** is selected. If your plan doesn't show it, read the steps and note the behaviour for the exam.
- **The pinned run still fails on pinning.** The SHA must be the full 40 characters; a short SHA doesn't count. Run step 2 again and paste the whole value.
- **`gh api` returns `Not Found` for the tag.** Check the spelling of the repository and tag, for example `repos/actions/checkout/commits/v4`.
