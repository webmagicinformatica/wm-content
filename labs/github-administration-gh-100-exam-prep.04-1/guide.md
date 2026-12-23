# Lab: Build teams and least-privilege repository access

**Goal:** turn your practice organization into a least-privilege design: members get no repository access by default, teams carry the access, and each team gets only the role it needs. You will also read the organization roles GitHub offers and see which ones need GitHub Enterprise Cloud.

**Where and cost:** your free practice organization (`<your-handle>-admin-lab`, written `<org>` below) in the browser. About 15 minutes. Free: nothing here uses paid features. An optional command-line fallback uses the Codespace from the first lab, which counts against your personal free Codespaces quota; stop it if you open it.

**Before you start**

- You are an owner of `<org>`, and the public repositories `org-handbook` and `payments-api` exist from the first lab.
- You are probably the only member, so each team will contain just you. That is enough: the point is how access is granted, not how many people get it.
- Menu names move from time to time. If a label differs, look for the same idea nearby and check the current GitHub documentation.

## 1. Set the base permission to No permission

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, in the **Access** section, select **Member privileges**.
3. Under **Base permissions**, open the dropdown and choose **No permission**.
4. Confirm the change in the dialog (it explains that members will only see public repositories and repositories they are given).

Members now get nothing by default on private repositories. Your two repositories are public, so anyone can still read them; what changes is that write and higher access must come from a team or a direct grant. Organization owners, like you, keep admin access to every repository.

## 2. Create the teams

1. Go back to `https://github.com/<org>` and select the **Teams** tab, then **New team**.
2. Fill in:
   - **Team name:** `platform`
   - **Description:** `Runs shared tooling and the handbook`
   - **Parent team:** leave empty
   - **Team visibility:** **Visible**
3. Select **Create team**. GitHub adds you as the team's maintainer.
4. Repeat with **Team name:** `payments`, **Description:** `Owns the payments service`, **Visible**.
5. Create a third team:
   - **Team name:** `payments-oncall`
   - **Description:** `On-call engineers for payments`
   - **Parent team:** `payments`
   - **Team visibility:** **Visible** (child teams cannot be secret)
6. Open the **Teams** tab again. `payments-oncall` now appears nested under `payments`.

## 3. Give each team one role on one repository

1. Open `https://github.com/<org>/payments-api` and select **Settings**.
2. In the sidebar, in the **Access** section, select **Collaborators and teams**.
3. Select **Add teams**, search for `payments` and select it.
4. Choose the role **Write** and confirm.
5. Open `https://github.com/<org>/org-handbook` > **Settings** > **Collaborators and teams** > **Add teams**.
6. Select `platform`, choose the role **Maintain** and confirm.
7. Open the `payments-oncall` team page (**Teams** > `payments` > `payments-oncall`) and select its **Repositories** tab. `payments-api` is listed with access inherited from the parent team: you did not grant it directly.

Why these roles: `payments` pushes code, so Write is enough. `platform` runs the handbook's settings, such as labels and branches, without needing destructive actions like deleting the repository, so Maintain fits better than Admin.

## 4. Read the organization roles

1. Open **Settings** for `<org>`. In the **Access** section, select **Organization roles**, then **Role management**.
2. Expand two or three roles (the fold icon on the right) and read their permissions. Depending on your plan you will see roles such as Security manager, CI/CD admin, App manager and the all-repository roles.
3. Look for a **Create a role** option.
   - If your plan offers it (GitHub Enterprise Cloud, for example in a trial), open the builder and read its sections: organization permissions, then an optional base repository role. Do not save a role.
   - On a free organization it is missing or asks you to upgrade. Write down: custom organization roles need GitHub Enterprise Cloud.

### Command-line fallback (optional)

If you prefer the API, open your Codespace from the first lab. As in that lab, make sure the CLI uses your own login, not the Codespace token (`unset GITHUB_TOKEN`, then `gh auth status`). Then run:

```bash
gh api -X PATCH orgs/<org> -f default_repository_permission=none
gh api -X POST orgs/<org>/teams -f name=platform -f privacy=closed
gh api -X POST orgs/<org>/teams -f name=payments -f privacy=closed
gh api -X POST orgs/<org>/teams -f name=payments-oncall -f privacy=closed \
  -F parent_team_id="$(gh api orgs/<org>/teams/payments --jq '.id')"
gh api -X PUT orgs/<org>/teams/payments/repos/<org>/payments-api -f permission=push
gh api -X PUT orgs/<org>/teams/platform/repos/<org>/org-handbook -f permission=maintain
gh api orgs/<org>/organization-roles --jq '.roles[].name'
```

`privacy=closed` is the API name for a visible team, and `push` is the API name for Write. The `POST` calls print each new team as JSON, the `PUT` calls print nothing on success, and the last command prints the organization role names your plan offers. Skip any team the UI steps already created: creating it again fails with a "Name must be unique" error.

## Check your work

- **Settings > Member privileges** shows the base permission **No permission**.
- The **Teams** tab lists `platform`, `payments` and `payments-oncall`, with `payments-oncall` nested under `payments`.
- `payments-api` > **Settings > Collaborators and teams** lists `payments` with **Write**.
- `org-handbook` > **Settings > Collaborators and teams** lists `platform` with **Maintain**.
- You can name two pre-defined organization roles and say whether your plan lets you create custom ones.

## Clean up

- Keep the base permission, the three teams and their access: the next lab audits them.
- If you opened the Codespace for the fallback, stop it (Codespaces menu at the bottom left > **Stop Current Codespace**).
