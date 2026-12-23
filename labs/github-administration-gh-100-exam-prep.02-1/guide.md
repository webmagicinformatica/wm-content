# Lab: Map your plan, roles and billing pages

**Goal:** find where your organization shows its plan, its seats and its metered usage, see where the billing manager role is granted, and check that the REST API reports the same numbers as the pages.

**Where and cost:** your free organization `<your-handle>-admin-lab` in the browser, plus the Codespace from the first lab. About 12 minutes. Nothing here costs money; the Codespace uses your personal free quota, so stop it at the end.

## Before you start

- Continue with the organization and the stopped Codespace on `org-handbook` from the previous lab. In commands, replace `<org>` with your organization name.
- You must be an owner of the organization (you are, if you created it).
- Menu labels on billing pages change as GitHub updates its billing platform. If a name differs, look for the closest match in the settings sidebar and check the current documentation.

## Find your plan and seats

1. Go to your organization's main page and select **Settings** (if you do not see it, open the **...** menu and select **Settings**).
2. In the sidebar, under **Access**, select **Billing and licensing**. On some accounts this is still called **Billing and plans**.
3. On the overview page, note:
   - **Current plan:** it should say GitHub Free.
   - Where the page shows **seats** or **licenses** in use.
4. In a second tab, open your organization's **People** tab and note the number of **Members**. You are probably the only one.

Write down the plan name, the seats figure and the member count. You compare them with the API later.

## Find metered usage

5. Back in **Billing and licensing**, select **Usage** (it may be labelled **Metered usage**).
6. Open the filter box and look at the product filters: find **Actions**, **Packages** (storage) and **Codespaces**.
7. Use the **Time frame** option to show the current period, and note its start and end dates.
8. Select **Codespaces** and look for usage from the Codespace you opened in the first lab. In a free organization it is usually billed to your personal account rather than to the organization, so the organization may show nothing; your own usage is under your personal **Settings > Billing and licensing**.

Note which page shows Actions minutes and storage, and which shows Codespaces.

## See where billing managers are added

A billing manager can manage billing settings but has no access to repositories, and does not use a license.

9. In **Billing and licensing**, select **Additional billing details** (or look for a **Billing management** section).
10. Find **Billing managers** and the **Invite** button next to it.
11. Choose one path:
    - **If you have a second email address** you control with a separate GitHub account, select **Invite**, enter that account's username or email, and send the invitation.
    - **If you do not**, select **Invite**, look at the form, then close it without sending. That is enough for this lab.
12. If you sent an invitation, look for it as pending in the same **Billing managers** section (pending invitations may also appear under **People > Invitations**). Leave it for now; you cancel it in the clean-up.

If your organization were owned by an enterprise account, this option would not appear: billing managers are then managed at enterprise level.

## Compare the pages with the API

13. Open github.com/codespaces and start the Codespace on `org-handbook` from the previous lab (select it and wait for the editor).
14. In the terminal, make sure the CLI uses your own login rather than the Codespace token:

    ```bash
    unset GITHUB_TOKEN
    gh auth status
    ```

    Expect "Logged in to github.com" as your handle, without `GITHUB_TOKEN` as the source. If you are not logged in, repeat the `gh auth login ... --scopes admin:org` step from the first lab.

15. Read the plan:

    ```bash
    gh api orgs/<org> --jq '.plan'
    ```

    Expect a small JSON object with `name` set to `free` and fields such as `seats` and `filled_seats`.

16. Count the members:

    ```bash
    gh api orgs/<org>/members --jq 'length'
    ```

    Expect a number such as `1`.

17. Compare: `name` should match the plan on the billing page, and `filled_seats` and the member count should match the seats and **People** figures you wrote down. If you sent a billing manager invitation, it does not change either number.

## Check your work

You can answer these without looking:

- Your organization's plan, and the page that shows it (**Settings > Billing and licensing**).
- Where license or seat numbers live, and where Actions, storage and Codespaces usage is reported (**Usage**).
- Who can be made a billing manager (anyone with a GitHub account, invited from **Additional billing details**), and that a billing manager cannot see code.
- The API values from steps 15 and 16 match the pages.

## Clean up

- If you sent a billing manager invitation you do not need, cancel it: in **Billing and licensing > Additional billing details**, find the pending invitation under **Billing managers** and cancel it (or cancel it from **People > Invitations**).
- Stop the Codespace: open the **Codespaces** menu at the bottom left of the editor and select **Stop Current Codespace**.
- Keep the organization, its repositories and the stopped Codespace for the next labs.
