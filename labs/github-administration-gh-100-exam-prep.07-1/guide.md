# Lab: Apply a security configuration to your organization

**Goal:** build one security baseline, `lab-baseline`, attach it to both practice repositories, make it the default for new public repositories and enforce it, so no repository admin can quietly switch a feature off.

**Where and cost:** your free practice organization (`<your-handle>-admin-lab`, written `<org>` below) in the browser. About 15 minutes. Free: `payments-api` and `org-handbook` are public, so secret scanning, push protection, code scanning and Dependabot use no licence. Code scanning default setup runs on GitHub-hosted runners; on public repositories those minutes are free.

**Before you start**

- You are an owner of `<org>`, and the public repositories `org-handbook` and `payments-api` exist from the first lab.
- GitHub Actions is allowed in the organization (code scanning default setup runs as an Actions workflow).
- Menu names in this area change from time to time. If a label below differs, look for the same idea under **Settings > Security** and check the current documentation.

## 1. Read the GitHub-recommended configuration

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, in the **Security** section, expand **Advanced Security** (older layouts: **Code security**) and select **Configurations**.
3. Under **Security configurations**, find **GitHub recommended** and open it.
4. Read the list of features it turns on. Note that you can apply this configuration but you cannot edit it. That is why you build a custom one next.

## 2. Create the custom configuration `lab-baseline`

1. Back on the **Configurations** page, select **New configuration**, then **Custom configuration** if you are asked to choose.
2. Fill in:
   - Name: `lab-baseline`
   - Description: `Practice organization baseline for public repositories`
3. If the form shows **Secret Protection** and **Code Security** as two switches, turn both on. On public repositories they cost nothing. If it shows one **GitHub Advanced Security** section instead, include its features.
4. Set each of these to **Enabled**:
   - **Push protection** (secret scanning alerts are part of Secret Protection and are always on for public repositories)
   - **Default setup** under code scanning
   - **Dependency graph**
   - **Dependabot alerts**
   - **Security updates** (Dependabot security updates)
   - **Private vulnerability reporting**
5. Leave the other options, such as validity checks and bypass privileges, as they are. You will look at the bypass settings in the next lab.
6. In the **Policy** section:
   - **Use as default for newly created repositories**: open the **None** dropdown and select **Public**.
   - **Enforce configuration**: select **Enforce**.
7. Select **Save configuration**.

Expected result: `lab-baseline` appears in the list of security configurations, marked as the default for new public repositories.

## 3. Apply it to both repositories

1. On the **Configurations** page, open the **Repositories** tab (on some layouts the repository list is lower on the same page, under **Apply configurations**).
2. Tick `org-handbook` and `payments-api`.
3. Open the **Apply configuration** dropdown and select `lab-baseline`.
4. Read the confirmation dialog. It estimates licence use; for public repositories it should show no new licences. Select **Apply**.
5. Wait a few seconds and refresh. Each repository's status moves from attaching to attached, with `lab-baseline` shown as its configuration and a note that it is enforced.

CLI fallback in a Codespace: the Codespace's own token cannot read organization settings, so sign in as yourself first with `unset GITHUB_TOKEN` and `gh auth login --scopes admin:org` (follow the browser prompt). Then list the configurations, and the repositories attached to yours.

```bash
gh api /orgs/<org>/code-security/configurations --jq '.[] | {id, name, enforcement}'
gh api /orgs/<org>/code-security/configurations/CONFIG_ID/repositories --jq '.[] | {status, repo: .repository.name}'
```

Replace `CONFIG_ID` with the `id` of `lab-baseline` from the first command. Expect both repository names with status `attached`.

## 4. Confirm it at repository level

1. Open `https://github.com/<org>/payments-api` and select **Settings**.
2. In the sidebar, select **Advanced Security** (or **Code security**).
3. At the top, read the security configuration notice: it names `lab-baseline` and says the organization manages it.
4. Scroll through the features. Push protection, code scanning default setup, the dependency graph, Dependabot alerts, Dependabot security updates and private vulnerability reporting show as enabled.
5. Try to turn off **Push protection**. Because the configuration is enforced, the control is locked.
6. Repeat steps 1 to 4 for `org-handbook`.
7. Open the **Actions** tab of either repository. You may see a CodeQL run started by default setup. It can say there is little code to analyse; that is fine for now.

## Check your work

- Both repositories show `lab-baseline` as their configuration on the **Configurations** page.
- In each repository's **Settings > Advanced Security**, the six features are enabled and cannot be changed, because you enforced the configuration.
- `lab-baseline` is the default for new public repositories.

## Clean up

Keep the configuration and its settings: the next lab triggers Dependabot, CodeQL and secret scanning results against it. Nothing else was created. If you used the CLI fallback, stop the Codespace (**Code > Codespaces > ... > Stop codespace**).
