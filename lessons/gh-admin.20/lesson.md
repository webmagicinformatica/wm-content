# Approving or denying apps by policy

A developer finds a code review tool that looks useful. They click "Sign in with GitHub", and a moment later the tool asks for access to your organization. Another developer wants a deployment app installed on all repositories. Somebody has to decide what gets in, on what terms, and check later that it is still needed. This page covers the controls GitHub gives organization owners for that, and the written policy that makes the decisions consistent.

## OAuth app access restrictions

**OAuth app access restrictions** stop OAuth apps from reaching an organization's private resources until an owner approves them. They are **on by default** for new organizations.

With restrictions on:

- An app that has not been approved cannot use the API for private organization resources, and cannot create, change or delete anything in the organization's public resources.
- When a member authorizes an app, they can **request** access for the organization. Owners are notified.
- An owner opens **Settings > Third-party Access > OAuth app policy**, selects **Review** next to the app, and chooses **Grant access** or denies it.
- Turning restrictions on for the first time cuts off every OAuth app that was not approved, straight away. Plan it with the teams who use them.

Apps owned by the organization itself keep their access.

## GitHub App installations

A GitHub App reaches an organization only through an **installation**, which lists its permissions and the repositories it can use.

| Who | What they can do |
|---|---|
| Organization owners | Install, change and uninstall GitHub Apps on the organization |
| Repository admins | Install an app on repositories they administer, if the app asks for no organization permissions and not the Administration permission, and owners have not turned this off |
| Other members and outside collaborators | **Request** an installation; owners are notified and decide |
| GitHub App managers | Change the settings of the organization's own app registrations, but **not** install or uninstall apps |

Two switches in **Settings > Member privileges** shape this:

- **Allow repository admins to install GitHub Apps for their repositories**: clear it so every installation goes through an owner.
- **App access requests**: choose who may send requests for OAuth apps and GitHub Apps.

## Enterprise policies

On **GitHub Enterprise Cloud**, enterprise owners can also set policies for apps across all organizations in the enterprise, such as who may install them or request them. The options in this area change, so check the current documentation for your enterprise before relying on a specific setting.

## Reviewing what is already there

Approval is not a one-time event. Review regularly:

- **Settings > Third-party Access > GitHub Apps** lists installed apps. **Configure** shows each app's permissions and repository access. From there you can narrow the repositories, **Suspend** the installation (it stops working but keeps its configuration), or **Uninstall** it.
- **Settings > Third-party Access > OAuth app policy** lists approved and denied OAuth apps. You can deny an app that was approved before, which removes its access to the organization.
- The audit log records installation changes (`integration_installation` events) and OAuth app approvals, so you can show who allowed what and when.

## The IP allow list and GitHub Apps

On **GitHub Enterprise Cloud**, an organization can use an **IP allow list** so that its resources are reachable only from listed addresses. An installed app calling from its vendor's servers would be blocked. In **Authentication security**, under the IP allow list, the option **Enable IP allow list configuration for installed GitHub Apps** adds the addresses each installed GitHub App declares. Those entries are labelled as managed by the app, update when the app's creator changes them, and cannot be edited, deleted or disabled by hand. They are added even while the allow list itself is not yet enabled.

## A written app approval policy

Settings decide **how** approval happens. A short written policy decides **what** gets approved, so two owners give the same answer. For each request, record:

1. **Data**: which permissions and repositories the app needs, and whether it can read code, secrets or personal data.
2. **Vendor review**: who makes the app, where it stores data, and any security or compliance review your company requires.
3. **Kind of app**: prefer a GitHub App with narrow permissions over an OAuth app with broad scopes.
4. **Owner**: a named team responsible for the app inside your company.
5. **Review date**: when you will check again that it is still used and still needs the same access.

## Worked example

`my-org` has OAuth app restrictions on and repository admins not allowed to install apps.

1. `mona` authorizes a review tool (an OAuth app) and requests organization access.
2. An owner opens the pending request in **OAuth app policy**, sees it wants the `repo` scope, checks the vendor against the policy and asks whether a GitHub App version exists.
3. The vendor offers a GitHub App with Pull requests: read and write and Contents: read. The owner denies the OAuth app, installs the GitHub App on the three repositories the team uses, and records the owner team and a review date in six months.
4. At the review, **Configure** shows the app on those three repositories only; the team still uses it, so it stays.

## Try it

1. In your organization, open **Settings > Third-party Access > OAuth app policy** and check whether restrictions are on.
2. Open **Settings > Third-party Access > GitHub Apps** and select **Configure** on any installed app to read its permissions and repositories.
3. Open **Settings > Member privileges** and find the **App access requests** and **GitHub Apps** settings. Read them without changing them.
4. Search the audit log for `action:integration_installation`.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- OAuth app access restrictions are on by default for new organizations; members request access and owners approve or deny.
- Organization owners install GitHub Apps. The **app manager** role cannot install them.
- Repository admins can install apps on their own repositories only within limits, and owners can turn that off.
- IP allow lists are a GitHub Enterprise Cloud feature; installed GitHub Apps can bring their own addresses.
- Suspending an installation stops it without losing its configuration; uninstalling removes it.

## Key terms

- **OAuth app access restrictions**: an organization setting that blocks unapproved OAuth apps from private resources.
- **Installation**: a GitHub App's presence on an account or organization, with its permissions and repositories.
- **App access request**: a member's request for an owner to approve or install an app.
- **Suspend**: temporarily stop an installed GitHub App without uninstalling it.
- **App approval policy**: a written set of rules for deciding which apps to allow.
