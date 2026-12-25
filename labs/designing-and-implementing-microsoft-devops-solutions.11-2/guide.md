# Lab: Set up teams, security groups, access levels and least-privilege tokens in Azure DevOps and GitHub

## Goal

Organise people and permissions the way the exam expects: a second team with its own area path, a security group with specific repository permissions, Stakeholder access for a reviewer, and personal access tokens that can do only one thing, in both Azure DevOps and GitHub.

## Where and cost

- Your Azure DevOps organization and project `az401-lab`, and your GitHub account, in the browser, plus a terminal with `curl` (Cloud Shell works).
- About 35 minutes. Nothing here costs money: Stakeholder access is free, and the first five Basic users are free.

## Before you start

- Labs 01-1, 02-1 and 04-1 are done (the Azure Repos copy of `az401-app` exists).
- A second email address you control (or a friend's) helps for the Stakeholder step but isn't required.
- Watch the lessons on access levels, permissions and authentication in this section.

## Step 1: Create a team with its own area path

1. In `az401-lab`, open **Project settings > Teams > New team**.
2. **Team name:** `az401-ops`. Tick **Create an area path with the name of the team**. Select **Create**.
3. Open **Boards > Boards**, switch the team picker to `az401-ops`: its board is empty, because it only shows work items under the `az401-lab\az401-ops` area path.
4. Create a User Story on the `az401-ops` board titled `Rotate test certificates`. Its **Area** is `az401-lab\az401-ops`. Whether the default team also sees it depends on that team's areas: open **Project settings > Team configuration > Areas** for the `az401-lab Team` and look at **Include sub areas**. Clear it, and the item disappears from the default team's board.

Teams share one project but each has its own backlog, board, sprints and dashboards.

## Step 2: Create a security group and set repository permissions

1. Open **Project settings > Permissions > New Group**. **Group name:** `az401-release-managers`. Add yourself as a member and select **Create**.
2. Open **Project settings > Repositories > az401-app > Security**.
3. Search for `az401-release-managers`, select it and set:
   - **Contribute:** **Allow**
   - **Create tag:** **Allow**
   - **Force push (rewrite history, delete branches and tags):** **Deny**
   - **Bypass policies when completing pull requests:** **Not set**
4. Select `Contributors` (the project's default group) and look at **Force push**: it's **Not set**, which means deny unless another group allows it. An explicit **Deny** wins over an **Allow** from another group.
5. Open **Project settings > Repositories > az401-app > Security** again, select your own user and choose the **Permissions** view: it shows the effective result and which group each permission comes from.

## Step 3: Give a reviewer Stakeholder access

1. Open **Organization settings > Users > Add users**.
2. Enter your second email address. **Access level:** **Stakeholder**. **Add to projects:** `az401-lab`. **Azure DevOps Groups:** **Project Contributors**. Select **Add**.
3. Sign in with that account (a private browser window helps). It can view and add work items on the boards, but **Repos** shows that its access level doesn't include code.

Stakeholder is free and right for product owners and reviewers who don't read code. Use **Basic** (first five users free) for people who need repositories, and an outside collaborator in GitHub for a partner who needs one repository.

## Step 4: Use a least-privilege Azure DevOps PAT

1. Open **User settings > Personal access tokens > New Token**:
   - **Name:** `az401-workitems-read`
   - **Organization:** your organization
   - **Expiration:** 7 days
   - **Scopes:** **Custom defined** > **Work Items: Read**
2. Select **Create** and copy the token.
3. In a terminal, store it without echoing it and call the REST API (replace `<org>` and the work item ID from step 1):

   ```bash
   read -s ADO_PAT
   curl -s -u :$ADO_PAT "https://dev.azure.com/<org>/az401-lab/_apis/wit/workitems/<id>?api-version=7.1" | head -c 300; echo
   curl -s -o /dev/null -w "%{http_code}\n" -u :$ADO_PAT "https://dev.azure.com/<org>/az401-lab/_apis/git/repositories?api-version=7.1"
   ```

   The first call returns the work item's JSON. The second (repositories) returns `401` or `403`, because the token has no **Code** scope.
4. Revoke the token now: **User settings > Personal access tokens**, select it, **Revoke**. Then `unset ADO_PAT`.

For automation, prefer a service connection with workload identity federation (lab 11-1) or a managed identity over any PAT.

## Step 5: Use a fine-grained GitHub token and set GITHUB_TOKEN defaults

1. In GitHub, open **Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**:
   - **Token name:** `az401-issues-read`
   - **Expiration:** 7 days
   - **Repository access:** **Only select repositories** > `az401-app`
   - **Permissions > Repository permissions > Issues:** **Read-only**
2. Select **Generate token** and copy it.
3. Test it:

   ```bash
   read -s GH_PAT
   curl -s -H "Authorization: Bearer $GH_PAT" https://api.github.com/repos/<your-account>/az401-app/issues | head -c 300; echo
   curl -s -o /dev/null -w "%{http_code}\n" -X POST -H "Authorization: Bearer $GH_PAT" \
     https://api.github.com/repos/<your-account>/az401-app/issues -d '{"title":"should fail"}'
   ```

   The first call lists issues. The second returns `403`: the token can't write.
4. Delete the token (**Fine-grained tokens > az401-issues-read > Delete**) and `unset GH_PAT`.
5. In `az401-app`, open **Settings > Actions > General > Workflow permissions** and choose **Read repository contents and packages permissions**. Leave **Allow GitHub Actions to create and approve pull requests** cleared. Workflows that need more, such as the package publishing in lab 08-2, ask for it in their own `permissions:` block.
6. Optional: open **Settings > Collaborators > Add people** to see how you'd give one outside person access to this repository only.

## Check your work

- The `az401-ops` team's board shows only its own work item.
- `az401-release-managers` has **Force push: Deny** on the Azure Repos `az401-app`.
- The Azure DevOps PAT could read a work item but not list repositories; the GitHub token could read issues but not create one.
- Both tokens are revoked or deleted, and the repository's default workflow permissions are read-only.

## Clean up

Remove the second account from the organization if you added one (**Organization settings > Users**, select it, **Remove from organization**). Keep the team and group, or delete them. Nothing here costs money.

## Troubleshooting

- **The PAT call returns a sign-in page (HTML) instead of JSON:** the token is wrong or expired, or the organization name in the URL is wrong. `curl -u :TOKEN` needs the colon: the user name is empty.
- **The fine-grained token gets `404` instead of `403`:** the repository isn't in its list, so GitHub hides it. Check **Repository access**.
- **A workflow fails after you made permissions read-only:** add only the permission that job needs, for example `packages: write` or `issues: write`, to the workflow's `permissions:` block.
- **You can't add Stakeholder users:** you need to be a Project Collection Administrator; the organization owner is one.
