# Lab: Require 2FA for your organization and review your own credentials

**Goal:** make two-factor authentication (2FA) a rule for everyone in your practice organization, prove that every member complies, and clean up your own account so that only sessions, keys, tokens and apps you recognise remain.

**Where and cost:** your free practice organization (`<your-handle>-admin-lab`, written `<org>` below) in the browser. About 12 minutes. Free: requiring 2FA is available on every plan. An optional command-line check uses the Codespace and CLI sign-in from the first lab; if you open it, stop it at the end.

## Before you start

- You are an owner of `<org>`, and your own account already has 2FA turned on (you checked it in the first lab).
- If other people are in `<org>` without 2FA, the requirement affects them: **outside collaborators** without 2FA are **removed** from the organization, and **members and billing managers** keep their membership but cannot reach the organization's resources until they turn 2FA on. In a practice organization that is usually only you, but check the **People** tab first.
- Menu names change from time to time. If a label below differs, look for the same idea and check the current GitHub documentation.

## 1. Require two-factor authentication

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, in the **Security** section, select **Authentication security**.
3. Read the **Two-factor authentication** section. You will see:
   - **Require two-factor authentication for everyone in the `<org>` organization**: members, outside collaborators and billing managers must have 2FA on their accounts.
   - On recent layouts, an option to allow only **secure two-factor methods** (passkeys, security keys, authenticator apps and GitHub Mobile, but not SMS). Read it; you do not need to turn it on for this lab.
4. Tick **Require two-factor authentication for everyone in the `<org>` organization**.
5. Select **Save**. If GitHub lists people who will be affected because they do not use 2FA, read the list. In a practice organization with only you as a member, the list is empty. Confirm.

The checkbox now stays ticked when you reload the page.

## 2. Confirm every member complies

1. Select the organization's **People** tab.
2. Open the **2FA** filter above the member list and choose the option for members **without** 2FA (it may be labelled **Disabled** or **Insecure**, depending on the layout).
3. Expect an empty list: everyone who remains has 2FA. Clear the filter and you see your own account, with your role **Owner**.

**CLI fallback.** In your `org-handbook` Codespace from the first lab (signed in with the `admin:org` scope), run:

```bash
unset GITHUB_TOKEN
gh api orgs/<org> --jq '.two_factor_requirement_enabled'
gh api "orgs/<org>/members?filter=2fa_disabled" --jq '.[].login'
```

The first command prints `true`. The second prints nothing, because no member is without 2FA.

## 3. Review your own credentials

Open your profile picture > **Settings** and work through these pages in the sidebar. Revoke only what you do not recognise or no longer use.

1. **Sessions** (under **Access**). You see each browser and device signed in to your account, with its location and last activity. Select a session you do not recognise and choose **Revoke session**.
2. **SSH and GPG keys**. For each key, check its title and **Last used** date. Delete any key you cannot place with **Delete**.
3. **Developer settings** (at the bottom of the sidebar) > **Personal access tokens**:
   - **Fine-grained tokens**: note each token's expiry and resource owner.
   - **Tokens (classic)**: these have broad scopes. Delete any you do not use, and any with **no expiration date** that you cannot explain.
4. **Applications**:
   - **Authorized OAuth Apps**: you will probably see **GitHub CLI** from the first lab. That one is yours; keep it. Revoke any app you do not use.
   - **Authorized GitHub Apps** and **Installed GitHub Apps**: review the permissions and repository access of each, and revoke or uninstall anything unknown.

Afterwards, every item left on these pages should be something you can name and explain.

## 4. Read the SAML single sign-on section

1. Go back to the organization's **Settings > Authentication security**.
2. Find **SAML single sign-on**. On a free organization, this section explains that SAML SSO needs **GitHub Enterprise Cloud** and offers an upgrade or trial. Do not upgrade.
3. Note what the section would ask for on Enterprise Cloud: a sign on URL, an issuer and a public certificate from your identity provider, a **Test SAML configuration** step, and recovery codes.
4. Optional, only if you already have a GitHub Enterprise Cloud trial: open your trial organization's or enterprise's **Authentication security** page and read the same fields. Do not save or enforce anything without a working identity provider, or you can lock yourself out.

## Check your work

- **Settings > Authentication security** shows **Require two-factor authentication for everyone in the `<org>` organization** ticked.
- The **People** list filtered for members without 2FA is empty (or `gh api orgs/<org> --jq '.two_factor_requirement_enabled'` prints `true`).
- Your **Sessions**, **SSH and GPG keys**, **Personal access tokens** and **Applications** pages list only items you recognise.
- You can say which plan SAML single sign-on needs: GitHub Enterprise Cloud.

## Clean up

- Keep the 2FA requirement on for the rest of the course.
- Keep the **GitHub CLI** authorization: later labs use the CLI in the Codespace.
- If you opened the Codespace, stop it: **Codespaces** menu (bottom left of the editor) > **Stop Current Codespace**, or github.com/codespaces > **...** > **Stop codespace**.
