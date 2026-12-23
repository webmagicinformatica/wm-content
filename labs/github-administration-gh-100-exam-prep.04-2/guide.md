# Lab: Run an access review with the UI and the API

**Goal:** run a small access review of your practice organization: export who is in it and with which role, list which teams can reach a repository, check for outside collaborators, and use the audit log to prove who granted the access you set up in the previous lab.

**Where and cost:** your free practice organization (`<org>`) in the browser, plus the Codespace from the first lab. About 12 minutes. Free, but the Codespace uses your personal free Codespaces quota, so stop it at the end.

**Before you start**

- You finished the previous lab: the base permission is **No permission**, the teams `platform`, `payments` and `payments-oncall` exist, `payments` has **Write** on `payments-api` and `platform` has **Maintain** on `org-handbook`.
- You are an owner of `<org>`. The People export and the outside collaborators list are owner-only.

## 1. Export the member list

1. Open `https://github.com/<org>` and select the **People** tab.
2. Select **Export** and choose **CSV**. Save the file.
3. Open it in any spreadsheet or text editor. For each row, note:
   - the username,
   - the **role** (owner or member),
   - whether **two-factor authentication** is enabled.

Expect one row: you, as an owner, with 2FA enabled (you required it in an earlier lab). In a real review, every owner in this file should still need the role, and every member should have 2FA on.

## 2. List team access with the API

1. Open your Codespace from the first lab (github.com/codespaces > your Codespace > **Open in browser**).
2. In the terminal, make sure the CLI uses your own login, as in the first lab:

   ```bash
   unset GITHUB_TOKEN
   gh auth status
   ```

   Expect "Logged in to github.com account" followed by your handle. If it shows only the Codespace token, run the `gh auth login` command from the first lab again.

3. List the teams that can reach `payments-api` and their permission:

   ```bash
   gh api repos/<org>/payments-api/teams --jq '.[] | {name, permission}'
   ```

   Expect a line such as `{"name":"payments","permission":"push"}`. The API calls Write `push` and Read `pull`; `triage`, `maintain` and `admin` keep their names. The child team `payments-oncall` gets its access through `payments`, so it may not appear as a separate grant.

4. Run the same check on the handbook:

   ```bash
   gh api repos/<org>/org-handbook/teams --jq '.[] | {name, permission}'
   ```

   Expect `{"name":"platform","permission":"maintain"}`.

## 3. List outside collaborators

1. Run:

   ```bash
   gh api orgs/<org>/outside_collaborators --jq '.[].login'
   ```

   Expect no output: nobody outside the organization has access. In a real organization, each name here needs a reason and an end date. A `404` or `403` error means the CLI is not signed in as an owner; repeat step 2.2.

2. To see the same list in the browser, open **People** and select the **Outside collaborators** tab.

## 4. Find the grants in the audit log

1. Open `https://github.com/<org>/settings` and, in the **Archive** section of the sidebar, select **Logs** > **Audit log**.
2. In the search box, type and press Enter:

   ```text
   action:team.add_repository
   ```

3. Expect two events from the previous lab: `payments` added to `payments-api` and `platform` added to `org-handbook`. Each shows your account as the actor and the time. If you also used the command-line fallback, you may see more.
4. Expand one event and read its details: the team, the repository and the permission.
5. Try two more searches and note what each shows:
   - `action:org.update_default_repository_permission` (the base permission change)
   - `actor:<your-handle> action:team` (every team change you made)
6. Optionally, select **Export** to download the search as CSV or JSON as evidence.

The audit log REST API (`gh api orgs/<org>/audit-log`) is a GitHub Enterprise Cloud feature. On a free organization use the page and its export instead.

## Check your work

- You have a members CSV and can say each person's role and 2FA status.
- `gh api repos/<org>/payments-api/teams` lists `payments` with `push`, and `org-handbook` lists `platform` with `maintain`.
- The outside collaborators call returns an empty list.
- The audit log search `action:team.add_repository` shows the `team.add_repository` events with your account as the actor.

## Clean up

- Delete the exported CSV (and any audit log export) if it holds anything personal, such as your name or email address.
- Stop the Codespace: Codespaces menu at the bottom left > **Stop Current Codespace**, or github.com/codespaces > **...** > **Stop codespace**.
- Keep the teams and their repository access: later labs use them.
