# Lab: Create, install and review a GitHub App

**Goal:** register a small GitHub App, `lab-audit-bot`, owned by your organization, install it on one repository with read-only permissions, review it as an owner, confirm OAuth app restrictions are on, and find the installation changes in the audit log.

**Where and cost:** your free practice organization `<org>` in the browser. About 15 minutes. Free: registering and installing a GitHub App costs nothing, and the app has no server, so nothing runs.

**Before you start**

- You are an owner of `<org>`, and `org-handbook` exists.
- GitHub App names are unique across all of GitHub. If `lab-audit-bot` is taken, use `<your-handle>-lab-audit-bot` and read that name wherever this lab says `lab-audit-bot`.

## 1. Register the app

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, scroll to **Developer settings** and select **GitHub Apps**, then **New GitHub App**.
3. Fill in:
   - GitHub App name: `lab-audit-bot`
   - Description: `Practice app that reads issues`
   - Homepage URL: `https://github.com/<org>`
4. Leave **Callback URL** empty and leave **Request user authorization (OAuth) during installation** unticked.
5. Under **Webhook**, clear **Active**. The app has no server to receive events.
6. Under **Permissions > Repository permissions**:
   - **Issues**: Read-only
   - **Metadata**: Read-only (it is set for you and cannot be removed)
   Leave every organization and account permission at **No access**.
7. Under **Where can this GitHub App be installed?**, select **Only on this account**.
8. Select **Create GitHub App**.

Expected result: the app's settings page opens with an App ID. You do not need a private key; this app never calls the API.

## 2. Install it on one repository

1. On the app's settings page, select **Install App** in the sidebar.
2. Next to `<org>`, select **Install**.
3. Choose **Only select repositories** and pick `org-handbook`.
4. Read the permission summary (read access to issues and metadata), then select **Install**.

## 3. Review it as an owner, and check OAuth app restrictions

1. Open `<org>` **Settings > Third-party Access > GitHub Apps** (on some layouts **Settings > GitHub Apps**).
2. Next to `lab-audit-bot`, select **Configure**.
3. Read the page: the permissions it was granted, **Repository access** showing `org-handbook` only, and the **Danger zone** with **Suspend** and **Uninstall**. Note the difference: suspending stops the app but keeps its configuration.
4. Open **Settings > Third-party Access > OAuth app policy**.
5. Confirm the page says access is restricted (OAuth app access restrictions are on by default for new organizations). If it shows no restrictions, select **Setup application access restrictions** and confirm with **Restrict third-party application access**.
6. Open **Settings > Member privileges** and read the **App access requests** and **GitHub Apps** settings (whether repository admins can install apps). Leave them as they are.

## 4. Change the installation and find it in the audit log

1. Back on the `lab-audit-bot` **Configure** page, under **Repository access**, select **All repositories**, then **Save**.
2. Change it back to **Only select repositories**, keep only `org-handbook`, and select **Save**.
3. Open `<org>` **Settings > Logs > Audit log** (on some layouts **Settings > Audit log**).
4. In the search box, enter `action:integration_installation` and press Enter.
5. Expect events for the installation you created in step 2, and for the repository changes you just made, such as repositories being added and removed. Expand one and read the actor (you), the app name and the time.

CLI fallback in a Codespace: the Codespace's own token cannot read organization settings, so sign in as yourself first with `unset GITHUB_TOKEN` and `gh auth login --scopes admin:org` (follow the browser prompt), then list the organization's installations.

```bash
gh api orgs/<org>/installations --jq '.installations[] | {app_slug, repository_selection}'
```

Expect one entry for `lab-audit-bot` with `repository_selection` set to `selected`. Stop the Codespace afterwards.

## Check your work

- `lab-audit-bot` is installed on `org-handbook` only, with Issues and Metadata read-only.
- **OAuth app policy** shows that access restrictions are on.
- The audit log search `action:integration_installation` lists the installation and the repository access changes you made (the exact event names can differ; expand the events to read them).

## Clean up

You can keep `lab-audit-bot` until the end of the course and delete it then, or remove it now:

1. In `<org>` **Settings > Third-party Access > GitHub Apps**, select **Configure** next to `lab-audit-bot`, then **Uninstall** and confirm.
2. In `<org>` **Settings > Developer settings > GitHub Apps**, select **Edit** next to `lab-audit-bot`, open **Advanced**, select **Delete GitHub App** and type the app name to confirm.
3. Keep the OAuth app restrictions and member privilege settings on.
