# Personal access tokens: fine-grained vs classic and the policies that control them

A developer writes a script to export issues. They create a personal access token, tick the `repo` scope because it works, and paste the token into the script. That token can now read and write every repository the developer can reach, possibly with no expiry date. If the script leaks, so does all of that access. Here are the two kinds of token and the settings administrators use to control them.

## What a personal access token is

A **personal access token (PAT)** is a password-like string that lets a script or tool call the GitHub API, or use Git over HTTPS, as you. It never has more access than its owner: the effective access is the overlap of what the token allows and what your account's roles allow.

GitHub offers two kinds.

| | Personal access token (classic) | Fine-grained personal access token |
|---|---|---|
| Reach | Every repository the user can access, in every organization | One **resource owner** (your account or one organization) |
| Repositories | All of them | All, public only, or **selected repositories** |
| Permissions | Broad **scopes** such as `repo` or `admin:org` | Precise **permissions**, each read or read and write, such as Issues or Contents |
| Expiry | Optional; can be set to never expire | Can be set to never expire, but by default organizations only accept fine-grained tokens that expire within 366 days |
| Organization approval | Not subject to approval | Owners can require approval before it works |

Some tools still need classic tokens. For anything new, prefer a fine-grained token with only the repositories and permissions the job needs.

## Organization policies

Organization owners set the rules in the organization's **Settings**, in the sidebar under **Personal access tokens > Settings**. There are two tabs.

**Fine-grained tokens**
- **Allow** or **Restrict access via personal access tokens**. Restricting blocks fine-grained tokens from organization resources.
- **Require administrator approval** or **Do not require administrator approval**. With approval on, a token that targets the organization does nothing until an owner approves it. Tokens created by organization owners never need approval.
- **Set maximum lifetimes for personal access tokens**. By default, an organization's policy requires fine-grained tokens to expire within 366 days, so a non-expiring fine-grained token is blocked there unless owners change it.

**Tokens (classic)**
- **Restrict personal access tokens (classic) from accessing your organizations**, or allow them.
- A maximum lifetime can be set here too; by default classic tokens have no expiry requirement.

Two details matter. Tokens can always read **public** resources in the organization, whatever the policy. And a token that breaks a policy is **blocked, not revoked**: the owner finds out when API calls start failing.

## Enterprise policies

On **GitHub Enterprise Cloud**, enterprise owners can set the same rules for every organization under the enterprise's **Policies > Personal access tokens**. Each choice has an option that leaves the decision to organizations (for example **Allow organizations to configure access requirements**). Any other option is enforced, and organizations cannot override it. The enterprise can also require approval for fine-grained tokens everywhere, or disable approval everywhere, and set maximum lifetimes. Option names change from time to time, so check the current documentation.

## Reviewing and revoking tokens

With approval required, owners work through two pages under **Personal access tokens** in organization settings:

- **Pending requests**: open a request, read the repositories and permissions it asks for, then **Approve** or **Deny**. You can add a reason when you deny; the token's owner receives it by email.
- **Active tokens**: fine-grained tokens that currently have access. Select one and revoke its access when it is no longer needed or looks wrong.

In organizations that use **SAML single sign-on** on GitHub Enterprise Cloud, members must authorize a classic token (and SSH keys) for the organization before it works there. Owners can see and revoke those authorizations in the organization's credential management pages.

## When not to use a personal access token

A PAT belongs to a person. If that person leaves, the automation breaks, and every action looks like the person did it. Use instead:

- **`GITHUB_TOKEN`** inside GitHub Actions workflows. It is created for each job and expires when the job ends.
- **A GitHub App** for integrations and bots. It has its own identity, fine-grained permissions and short-lived tokens.

## Token hygiene

- Set the **shortest expiry** that works, and rotate before it ends.
- Choose **selected repositories** and only the permissions the task needs.
- Store tokens in a **secrets manager** or as encrypted secrets, never in code or chat.
- **Secret scanning** recognises GitHub tokens. When one is pushed to a public repository, GitHub detects it and revokes it.

## Worked example

The organization `my-org` decides:

1. Fine-grained tokens: allowed, administrator approval required, maximum lifetime 90 days.
2. Classic tokens: restricted.

A developer, `mona`, creates a fine-grained token: resource owner `my-org`, repository `docs-site` only, Issues read and write, expiry 30 days. The request appears in **Pending requests**. An owner sees one repository and one permission, and approves. `mona` can now run:

```bash
GH_TOKEN=<fine-grained-token> gh api repos/my-org/docs-site/issues --jq '.[].title'
```

Her old classic token with the `repo` scope now gets an error from `my-org`, because classic tokens are restricted.

## Try it

1. In your own account, open **Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**.
2. Set Token name `try-fine-grained`, Expiration 7 days, Resource owner your own account, Repository access **Only select repositories** with one repository, and Metadata read-only (it is added automatically).
3. Generate it, then compare the scopes list on the **Tokens (classic)** form without creating one.
4. If you own an organization, open its **Settings > Personal access tokens > Settings** and read both tabs.
5. Clean up: delete `try-fine-grained` from the fine-grained tokens list.

## Exam tips

- "Limit a token to specific repositories with exact permissions" means a **fine-grained** token. Classic tokens use broad scopes across every repository the user can reach.
- **Administrator approval** applies to fine-grained tokens only. To keep classic tokens out, **restrict** them in the organization or enterprise policy.
- An enforced enterprise policy beats the organization setting; "Allow organizations to configure" hands the decision down.
- Automation should use `GITHUB_TOKEN` or a GitHub App, not a person's token.
- Policies block non-compliant tokens; they do not revoke them, and public resources stay readable.

## Key terms

- **Personal access token (classic)**: a token with broad scopes that reaches every repository its owner can.
- **Fine-grained personal access token**: a token for one resource owner, with selected repositories and precise permissions.
- **Resource owner**: the account or organization a fine-grained token targets.
- **Pending requests / Active tokens**: the organization pages for approving and revoking fine-grained tokens.
- **Maximum lifetime**: a policy that caps how long new tokens may be valid.
