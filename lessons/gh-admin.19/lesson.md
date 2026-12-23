# GitHub Apps vs OAuth apps: how they authenticate and what they can reach

Your team wants a chat integration that posts a message when a pull request opens. The vendor offers two ways to connect: "Sign in with GitHub" or "Install the GitHub App". Both work, but the choice decides whose identity the integration uses, what it can reach, and what happens when the person who set it up leaves.

## Two kinds of app

GitHub has two kinds of integration that call the API: **OAuth apps** and **GitHub Apps**. Both are registered with a name, a callback URL and credentials. They differ in who they act as and how access is granted.

## OAuth apps: acting as the user

An **OAuth app** asks a user to authorize it. The user sees the requested **scopes** (for example `repo` or `read:org`) and clicks **Authorize**. The app receives an OAuth token and from then on acts **as that user**.

- Scopes are broad. `repo` gives access to every repository the user can reach, public and private.
- Everything the app does appears in the audit log and in the repository as the user.
- The app's access lasts until the user revokes it, an owner removes the app's access to an organization, or the token goes unused for a year and GitHub revokes it.
- Organizations can restrict OAuth apps so that each one needs owner approval before it can reach private organization resources.

## GitHub Apps: installed with their own identity

A **GitHub App** is **installed** on a personal account or an organization, on all repositories or on selected repositories. The installer approves a list of **fine-grained permissions**, for example Issues: read and write, Contents: read, Metadata: read.

A GitHub App can authenticate in two ways:

| Mode | Token | Acts as | Lifetime |
|---|---|---|---|
| As the app | **Installation access token** | The app itself (shown as `app-name[bot]`) | Expires after **one hour** |
| On behalf of a user | **User access token** | The user, limited to what both the app and the user can do | Expires after eight hours by default, renewed with a refresh token |

Other useful properties:

- **Webhooks** are built in. The app picks events such as `pull_request` and receives them for every repository it is installed on.
- **Rate limits** for installation tokens start at the same level as a user and grow with the number of repositories and users in the installation.
- A GitHub App **does not use a seat**. A shared "bot" user account does, and someone has to look after its password, 2FA and tokens.
- The app keeps working when the person who installed it leaves.

## Who can create, install and manage apps

- **Registering** an app owned by an organization is done by organization owners, or by someone who is an app manager for all of the organization's apps. Owners can give members the **GitHub App manager** role, for all apps the organization owns or for selected ones, so they can change those apps' settings.
- The app manager role does **not** let a person install or uninstall apps.
- **Installing** a GitHub App on an organization is done by organization owners. Repository admins can install it on repositories they administer when the app asks for no organization permissions and not the Repository administration permission, unless owners have turned that off. Other members can request an installation, and owners decide.
- **OAuth apps** are authorized by each user for themselves. With access restrictions on, members request organization access and owners approve or deny it.

## Why GitHub recommends GitHub Apps

For new integrations, GitHub recommends GitHub Apps over OAuth apps:

- **Least privilege**: precise permissions instead of broad scopes.
- **Narrow reach**: only the repositories it is installed on.
- **Short-lived tokens**: installation tokens expire after an hour, so a leaked token is useful only briefly.
- **Clear identity**: actions show the app's name, not a person's.
The same reasons make a GitHub App the right replacement for a shared bot account or a person's personal access token in automation.

## Worked examples

| Integration | Good choice | Why |
|---|---|---|
| A CI service that builds pull requests | GitHub App | Needs checks and contents access on chosen repositories, plus `pull_request` webhooks |
| A chat integration that posts pull request events and lets users comment from chat | GitHub App, using a user access token for the comments | Notifications act as the app; replies act as the user who wrote them |
| An internal compliance bot that reads repository settings every night | GitHub App owned by the organization | Read-only permissions, installation token, no seat, survives staff changes |

The compliance bot in practice: an owner registers `octo-compliance` with Administration: read and Metadata: read, and no webhook. They install it on all repositories in `my-org`. Each night the bot signs a short JSON Web Token with its private key, exchanges it for an installation token, reads settings for an hour at most, and the token expires.

## Try it

1. In your own account, open **Settings > Applications**. Read the **Installed GitHub Apps** and **Authorized OAuth Apps** tabs and note, for one entry in each, what it can access.
2. Open **Settings > Developer settings > GitHub Apps > New GitHub App**. Scroll through the form: permissions grouped by repository, organization and account, the webhook section and "Where can this GitHub App be installed?". Cancel without creating.
3. Open **Developer settings > OAuth Apps > New OAuth App** and compare: there are no permissions on the form, because scopes are requested when a user authorizes.
4. Nothing was created, so there is nothing to clean up. Revoke any authorized app in step 1 that you no longer use.

## Exam tips

- "Acts as the user with broad scopes" describes an **OAuth app**. "Installed with fine-grained permissions on selected repositories" describes a **GitHub App**.
- A GitHub App **installation access token expires after one hour**.
- A GitHub App does not consume a licence seat; a bot user account does.
- The **app manager** role manages app settings but cannot install apps.
- For new automation, the recommended answer is a GitHub App rather than an OAuth app, a bot account or a personal access token.

## Key terms

- **OAuth app**: an integration a user authorizes; it acts as that user with the granted scopes.
- **GitHub App**: an integration installed on an account or organization with fine-grained permissions and its own identity.
- **Installation access token**: a GitHub App token that acts as the app and expires after one hour.
- **User access token**: a GitHub App token that acts on behalf of a user.
- **GitHub App manager**: an organization role that can manage the settings of the organization's app registrations.
