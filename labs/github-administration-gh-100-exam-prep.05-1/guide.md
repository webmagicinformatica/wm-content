# Lab: Set organization policies and see them enforced

**Goal:** set the member privileges that keep code from spreading in your practice organization (who can create, fork, delete, transfer and expose repositories), see which options need GitHub Enterprise Cloud, and find each change in the audit log.

**Where and cost:** your free practice organization (`<org>`) in the browser. About 12 minutes. Free.

**Before you start**

- You are an owner of `<org>`. Owners are never limited by these settings: you can still create, delete and transfer repositories, so later labs are not blocked.
- Note today's date in the form `YYYY-MM-DD`; you will use it in an audit log search.
- These settings are the organization's own. In an organization owned by an enterprise, an enforced enterprise policy would show the same options greyed out.

## 1. Limit repository creation and forking

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, in the **Access** section, select **Member privileges**.
3. Under **Repository creation**, read the options.
   - On GitHub Enterprise Cloud you can allow **Private** (and **Internal**) only. Choose that if you have it.
   - On a free organization the choice is public and private, public only, or nothing. Clear both **Public** and **Private** so members cannot create repositories at all.
4. Select **Save** for that section.
5. Under **Repository forking**, make sure **Allow forking of private and internal repositories** is **not** selected. New organizations start with it off; if it was already off, leave it and note that no event will be recorded for it.

## 2. Restrict deletion, transfer, visibility changes and invitations

1. On the same page, under **Repository deletion and transfer**, clear **Allow members to delete or transfer repositories for this organization**. Select **Save**.
2. Under **Repository visibility change**, clear **Allow members to change repository visibilities for this organization**. Select **Save**. This matters because limiting creation does not stop an admin from making an existing repository public.
3. Look for **Repository outside collaborators** and the option **Allow repository administrators to invite outside collaborators to repositories for this organization**.
   - On GitHub Enterprise Cloud, clear it and save, so only owners can invite outside collaborators.
   - On a free organization this option is missing or cannot be changed: restricting invitations to owners needs GitHub Enterprise Cloud. Write that down.

## 3. Read the authentication and domain options

1. In the sidebar, in the **Security** section, select **Authentication security**.
2. Read the sections and note, for each, whether your plan allows it:
   - **Two-factor authentication**: required since an earlier lab; read the option for secure methods only.
   - **SAML single sign-on**: needs GitHub Enterprise Cloud.
   - **IP allow list**: needs GitHub Enterprise Cloud (it would also stop Codespaces for your repositories).
   - **SSH certificate authorities**: needs GitHub Enterprise Cloud.
3. Open **Verified and approved domains** (in the sidebar, if it is listed). Read how a domain is verified with a DNS TXT record, and that restricting email notifications to verified domains needs GitHub Enterprise Cloud. Do not add a domain you do not own.

Do not change anything in this step.

## 4. Find your changes in the audit log

1. Open **Settings** and, in the **Archive** section of the sidebar, select **Logs** > **Audit log**.
2. Search for your own changes today, replacing the date:

   ```text
   actor:<your-handle> created:>=YYYY-MM-DD
   ```

3. Find one event for each setting you changed. Expect names like these (exact names can differ; read each event's description):
   - `org.update_member_repository_creation_permission` for repository creation
   - `members_can_delete_repos.disable` for deletion and transfer
   - `repository_visibility_change.disable` for visibility changes
   - a forking event, such as `private_repository_forking.disable`, only if you changed the forking setting
4. Expand one event and note the actor, the time and the organization.

If you prefer the command line, `gh api orgs/<org> --jq '{members_can_create_repositories, members_can_fork_private_repositories}'` shows two of these settings (sign in as in the first lab). The audit log API itself needs GitHub Enterprise Cloud.

## Check your work

- **Settings > Member privileges** shows: members cannot create repositories (or private only, on Enterprise Cloud), forking of private repositories off, deletion and transfer limited to owners, visibility changes limited to owners.
- You know which options in this lab need GitHub Enterprise Cloud: private-only creation, restricting outside collaborator invitations, SAML, IP allow lists, SSH certificate authorities and email restrictions.
- The audit log search lists one event for each policy you changed, with your account as the actor.

## Clean up

- Keep the policies: they are part of your lab organization's baseline.
- Nothing else to remove; you only read the authentication and domain pages.
