# Logging in: local users, SSO with Dex or OIDC, and API tokens

A new Argo CD installation has one user, `admin`, and the whole team shares its password. Nobody knows who pressed Sync on Friday evening, a contractor who left still knows the password, and the CI pipeline uses it too. Fixing that means three things: people log in with the company identity they already have, automation gets its own limited tokens, and the shared admin account is switched off.

Single sign-on is like the office badge reader: you show the company badge you already carry, and which doors open depends on your team.

## The admin account is for setting up

The `admin` user and its initial password (in the `argocd-initial-admin-secret` Secret) exist so you can configure everything else. Once single sign-on works and at least one group maps to an admin role, disable it in `argocd-cm`:

```yaml
data:
  admin.enabled: "false"
```

Delete the initial password Secret too once you've changed or stopped using it. From then on, every action in the UI or the API is tied to a named person or a named automation account, which makes the audit trail useful.

## Local users

For a small team, or for automation accounts, you can define local users in `argocd-cm`:

```yaml
data:
  accounts.alice: login          # can log in to the UI and CLI
  accounts.ci-bot: apiKey        # can only use API tokens
```

Set a password with `argocd account update-password --account alice`. Local users don't scale well: there is no group membership, and leavers must be removed by hand. Most teams use local accounts only for automation, and give each pipeline its own account so a token can be revoked without affecting the others.

## Single sign-on

Argo CD can get users and their groups from your identity provider in two ways.

**Bundled Dex.** Argo CD ships with Dex, an identity broker with connectors for GitHub, GitLab, LDAP, SAML, Microsoft Entra ID and others. You configure it under `dex.config` in `argocd-cm`:

```yaml
data:
  url: https://argocd.example.com
  dex.config: |
    connectors:
      - type: github
        id: github
        name: GitHub
        config:
          clientID: my-client-id
          clientSecret: $dex.github.clientSecret
          orgs:
            - name: my-org
```

The `$dex.github.clientSecret` value is a reference to a key in the `argocd-secret` Secret, so the real secret isn't in the ConfigMap.

**Direct OIDC.** If your provider speaks OpenID Connect (OIDC), as Microsoft Entra ID, Okta, Google and Keycloak do, you can skip Dex and use `oidc.config`:

```yaml
data:
  oidc.config: |
    name: Company SSO
    issuer: https://sso.example.com
    clientID: my-client-id
    clientSecret: $oidc.sso.clientSecret
    requestedScopes: ["openid", "profile", "email", "groups"]
```

Either way, the provider must return the user's **groups** in the token, and the redirect URL registered with the provider must match your Argo CD `url`.

## Mapping groups to roles

Roles and permissions live in `argocd-rbac-cm`. The `g` lines assign a group to a role:

```yaml
data:
  policy.default: role:readonly
  scopes: "[groups, email]"
  policy.csv: |
    p, role:shop-dev, applications, get, shop/*, allow
    p, role:shop-dev, applications, sync, shop/*, allow
    g, my-org:shop-team, role:shop-dev
    g, my-org:platform, role:admin
```

- `policy.default` is the role every logged-in user gets. `role:readonly` lets everyone look; leave it empty if people should see nothing by default.
- `scopes` lists which claims in the token count as groups or user names.
- With GitHub through Dex, a team appears as `<org>:<team>`.
- Map **groups**, not individual users. If you do name individual Dex users, note that since Argo CD 3.0 they are identified by the `federated_claims.user_id` claim, so older policies that used the old subject need updating.

## API tokens for automation

Pipelines and scripts should never use a person's login. Two kinds of token fit:

- **Project tokens** belong to a role inside one AppProject, so they can only touch that project's applications:

```bash
argocd proj role create shop ci
argocd proj role add-policy shop ci --action sync --permission allow --object '*'
argocd proj role create-token shop ci --expires-in 24h
```

- **Account tokens** belong to a local `apiKey` account such as `ci-bot`, with permissions from `argocd-rbac-cm`:

```bash
argocd account generate-token --account ci-bot --expires-in 24h
```

Always set an expiry, store the token in your CI system's secret store, and prefer project tokens because their reach is smaller.

## Logging in from the CLI

`argocd login argocd.example.com --sso` opens a browser for the SSO flow and saves the session. Argo CD 3.7, in release candidate as of December 2026, adds a device-code login in beta for terminals without a browser; check the current documentation before relying on it.

## Worked example

A company uses Microsoft Entra ID. The platform team adds `oidc.config` pointing at their tenant, with the groups claim enabled. In `argocd-rbac-cm` they set `policy.default: role:readonly`, map the `platform` group to `role:admin` and the `shop-team` group to a role that can sync `shop/*`. After testing a login from each group they set `admin.enabled: "false"`. The shop team's pipeline gets a project token for the `shop` project with a short expiry.

## Try it

1. In a test installation, add `accounts.ci-bot: apiKey` to `argocd-cm`.
2. Add `p, role:ci, applications, get, */*, allow` and `g, ci-bot, role:ci` to `policy.csv` in `argocd-rbac-cm`.
3. Run `argocd account generate-token --account ci-bot --expires-in 1h`, then `argocd app list --server <host> --auth-token <token>` to see what the account can see.
4. Try `argocd app sync <app> --server <host> --auth-token <token>` and watch it be refused, because the role only allows `get`.
5. Clean up: remove the account and the two policy lines.

## Common mistakes

- Leaving `admin` enabled and shared after SSO works.
- Forgetting the groups claim, so every SSO user falls back to `policy.default`.
- Giving CI a person's password or an account token with no expiry.
- Mapping individual users instead of groups, then forgetting leavers.

## Key terms

- **Dex:** the identity broker bundled with Argo CD.
- **OIDC:** OpenID Connect, a standard login protocol on top of OAuth 2.0.
- **policy.default:** the role every authenticated user gets.
- **Project token:** a token for a role inside one AppProject.
- **Account token:** a token for a local `apiKey` account.
