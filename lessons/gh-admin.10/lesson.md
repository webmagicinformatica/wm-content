# GitHub's authentication and authorization model: who you are and what you can do

A developer creates a personal access token, gives it every permission on the form, and runs a script that tries to delete a repository. The request fails with a 403 error. The token was valid, so why was it refused? Because GitHub asks two separate questions on every request. Authentication asks **who you are**. Authorization asks **what you are allowed to do**. A valid token answers only the first.

## Two gates

Think of an airport. **Authentication** is the passport check: it proves you are who you say. **Authorization** is your boarding pass: it lists the rooms and gates you may enter. Passing the passport check does not let you into the cockpit.

Every request to GitHub, from the browser, from Git or from the API, passes both gates.

## Gate one: authentication

### People in the browser

- **Password with two-factor authentication (2FA)**: an authenticator app, a security key, GitHub Mobile or, where available, SMS.
- **Passkeys**: phishing-resistant credentials on a device, which can replace the password and the second factor.
- **GitHub Mobile**: approve a sign-in prompt on your phone.
- **SAML or OIDC single sign-on**: in GitHub Enterprise Cloud, an identity provider confirms the person before they reach protected organizations. Managed users in an Enterprise Managed Users enterprise always sign in this way.

### Credentials for Git and the API

Scripts and tools cannot type a password and approve a phone prompt, so they use credentials:

| Credential | Acts as | Typical use |
|---|---|---|
| Personal access token, **fine-grained** | A user, limited to chosen repositories and permissions, with an expiry | Personal scripts |
| Personal access token, **classic** | A user, with broad scopes across everything the user can reach | Older tools that need it |
| **SSH key** | A user, for Git over SSH | Cloning and pushing |
| **OAuth app** token | A user who authorized the app, with the scopes they granted | Third-party tools |
| **GitHub App** token | The app itself (installation token, expires after one hour) or a user | Integrations and automation |
| `GITHUB_TOKEN` | A GitHub Actions workflow run in one repository | CI steps; expires when the job finishes |
| **Deploy key** | One repository only, read-only or read-write | A server pulling one repository |

## Gate two: authorization

Once GitHub knows who is asking, it checks what that identity may do. Access is built in layers:

1. **Enterprise role**: enterprise owner, enterprise member or billing manager. Owners set policies for every organization.
2. **Organization role**: owner, member, or a role such as security manager or billing manager.
3. **Teams and base permissions**: a base permission for all members (none, read, write or admin), plus whatever their teams are given.
4. **Repository role**: read, triage, write, maintain or admin, given to a person or a team.

Grants add up: a person's access to a repository is the highest of their base permission, team roles and direct roles. Enterprise and organization **policies** can still switch features off above all of them.

## A token can never do more than its owner

A personal access token, or an OAuth app acting for a user, carries two limits:

- the **token's own** scopes or permissions, and
- the **owner's** current access.

The **effective access is the overlap** of the two. A token with write permission, owned by a person with read access, can only read. A token with read-only permission, owned by an admin, can only read. If the owner loses access to the organization, the token loses it too.

So in the opening example, the token had every permission, but the developer was not an admin on that repository. The second gate refused the delete.

## Machine identities

Teams sometimes create a shared "bot" user account and share its password or token. That account uses a licence, its credentials are hard to rotate, and its actions are hard to trace to a person. Prefer a **GitHub App**:

- It is installed on chosen repositories with **fine-grained permissions**.
- It acts as itself, with short-lived installation tokens.
- Its actions are recorded as the app in the audit log.

Inside workflows, use `GITHUB_TOKEN` with the least `permissions:` the job needs.

## Where to review credentials

For your own account, under your profile picture > **Settings**:

- **Sessions**: browsers and devices signed in, with the option to revoke.
- **SSH and GPG keys**: every key that can push as you.
- **Applications**: authorized OAuth apps, authorized GitHub Apps and installed GitHub Apps.
- **Developer settings > Personal access tokens**: your fine-grained and classic tokens.

For an organization, owners can see fine-grained token requests and active tokens under **Settings > Personal access tokens**, installed apps under **GitHub Apps**, and OAuth app access under **Third-party access**. Each repository lists its **Deploy keys** in its settings. Menu names change, so check the current documentation if yours look different.

## Worked example

Mona's fine-grained token for `octo-app` has Contents: read and Issues: write. Mona herself has the **triage** role on `octo-app`.

- Reading files: the token allows it, and triage includes read. **Allowed.**
- Opening an issue: the token allows it, and triage can create issues. **Allowed.**
- Pushing a commit: the token has no Contents: write, so it is refused even if Mona later gets write access. **Refused.**

## Try it

1. Open **Settings > Sessions** and revoke any session you do not recognise.
2. Open **Settings > SSH and GPG keys** and check each key's last use.
3. Open **Settings > Applications** and review the authorized OAuth apps and GitHub Apps.
4. Open **Settings > Developer settings > Personal access tokens** and note which tokens are classic and which have no expiry.

Clean up: revoke anything you do not use. Nothing else was created.

## Exam tips

- Authentication is **who**; authorization is **what**. A 403 from a valid token is an authorization failure.
- A token's effective access is the **overlap** of its permissions and its owner's role.
- Prefer **GitHub Apps** over shared bot user accounts for automation.
- `GITHUB_TOKEN` is scoped to one repository and expires when the job ends; deploy keys reach one repository only.
- Repository access is the highest of base permission, team and direct grants.

## Key terms

- **Authentication**: proving identity.
- **Authorization**: deciding what an identity may do.
- **Effective access**: what a request can actually do after all limits apply.
- **Deploy key**: an SSH key attached to a single repository.
- **Installation token**: a short-lived token a GitHub App uses to act as itself.
