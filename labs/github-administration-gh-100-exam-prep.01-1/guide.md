# Lab: Create your practice organization and admin toolkit

**Goal:** create the free organization you will administer in every lab, add two public practice repositories, and read the organization's settings from the command line with the GitHub CLI (`gh`) in a Codespace.

**Where and cost:** github.com in your browser, plus one Codespace. About 15 minutes. The organization and public repositories are free. The Codespace uses your personal free Codespaces quota; stop it at the end so it does not keep using it.

## Before you start

- You need a personal GitHub account you can sign in to.
- Pick your organization name now. This lab uses `<your-handle>-admin-lab` (for example `mona-admin-lab`). Organization names must be unique on GitHub, so add a suffix if yours is taken. In commands below, replace `<org>` with that name.
- Keep this organization for practice only: no real code, no real secrets, no customer data.

## Turn on two-factor authentication

1. Select your profile picture (top right) > **Settings**.
2. In the left sidebar, under **Access**, select **Password and authentication**.
3. Find the **Two-factor authentication** section.
   - If it shows **Enabled**, note which methods are listed and move on.
   - If not, select **Enable two-factor authentication** and follow the steps. An authenticator app or a passkey is a good first method.
4. When GitHub shows your **recovery codes**, download them and store them somewhere safe outside GitHub. They are the way back in if you lose your device.

## Create the free organization

5. Select your profile picture > **Your organizations**, then select **New organization**.
6. On the plan page, choose **Free** (the button reads **Create a free organization**).
7. Fill in the form:
   - **Organization name:** `<your-handle>-admin-lab`
   - **Contact email:** your own email address
   - **This organization belongs to:** **My personal account**
8. Complete the verification, accept the terms and select **Next**.
9. On the **Add organization members** page, add nobody and select **Complete setup** (or **Skip this step**, depending on the wording you see).

You now land on the organization's page, and you are its only owner.

## Create two public repositories

10. On the organization page, select **Repositories** > **New repository**.
11. Fill in:
    - **Owner:** `<org>`
    - **Repository name:** `org-handbook`
    - **Visibility:** **Public**
    - **Add a README file:** on
12. Select **Create repository**.
13. Repeat steps 10 to 12 with **Repository name:** `payments-api` (also **Public**, with a README).

Both repositories are public on purpose: most security features are free on public repositories, and later labs use them.

## Open a Codespace and read your organization from the API

14. Open `org-handbook`, select **Code** > the **Codespaces** tab > **Create codespace on main**. Wait for the editor to open in your browser.
15. In the terminal at the bottom, check who the CLI is signed in as:

    ```bash
    gh auth status
    ```

    Expect a line saying you are logged in to github.com as your handle, with `GITHUB_TOKEN` as the token source. That token is created for the Codespace and is limited to this repository's work, so it cannot read your organization's plan.

16. Sign the CLI in as yourself with the one extra scope this needs. The `admin:org` scope is required for a classic token to see an organization's full details, including its plan:

    ```bash
    unset GITHUB_TOKEN
    gh auth login --hostname github.com --git-protocol https --web --scopes admin:org
    ```

    The CLI prints a one-time code. Open the link it shows (github.com/login/device), paste the code and select **Authorize**. Back in the terminal you see "Logged in as" your handle.

17. Read the organization's settings as JSON:

    ```bash
    gh api orgs/<org>
    ```

    Expect a long JSON object with fields such as `login`, `public_repos` (it should be `2`), `two_factor_requirement_enabled` and `members_can_create_repositories`.

18. Pick out the plan:

    ```bash
    gh api orgs/<org> --jq '.plan.name'
    ```

    Expect `free`.

If step 18 prints nothing or `null`, the CLI is still using the Codespace token: run `unset GITHUB_TOKEN` again in the same terminal and repeat step 18. A new terminal sets the Codespace token again, so run `unset GITHUB_TOKEN` in every new terminal you use for these labs.

## Check your work

- Your organization `<your-handle>-admin-lab` exists and lists two **public** repositories, `org-handbook` and `payments-api`, each with a README.
- **Settings > Password and authentication** on your personal account shows two-factor authentication as enabled.
- `gh api orgs/<org>` returns the organization's JSON, and `gh api orgs/<org> --jq '.plan.name'` prints `free`.

## Clean up

- Stop the Codespace: in the browser, open the **Codespaces** menu (bottom left of the editor) and select **Stop Current Codespace**, or run `gh codespace stop` from your own machine. You can also go to github.com/codespaces, open the **...** menu next to it and select **Stop codespace**.
- Keep the organization and both repositories: every later lab uses them.
- Keep the Codespace itself for now, stopped. Delete it when you finish the course (github.com/codespaces > **...** > **Delete**). Deleting it also removes the CLI sign-in stored inside it.
