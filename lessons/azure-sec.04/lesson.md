# App registrations, service principals and enterprise applications: credentials, owners and user assignment

A developer registered an app two years ago, added a client secret that never expires, and pasted it into a pipeline variable. The developer has left, but they are still an owner of the app, and the secret still works. Application identities are some of the most overlooked credentials in a tenant. Securing them starts with knowing which object is which.

## Two objects, one app

| Object | Where | What it is |
|---|---|---|
| **App registration** (application object) | Only in the app's **home tenant** | The global definition: name, redirect URIs, permissions it asks for, credentials |
| **Service principal** (shown as an **enterprise application**) | In **every tenant** that uses the app | The local instance: who can sign in, consents granted, role assignments |

Think of the app registration as the blueprint of a house. Each enterprise application is a house built from it in a different neighbourhood. Change the blueprint and new houses change; each neighbourhood still decides who gets a key.

When you register an app, the home tenant gets both objects. When another tenant consents to a **multitenant** app, only a service principal is created there.

## Registration settings

- **Supported account types**: accounts in this directory only (**single tenant**), any Microsoft Entra directory (**multitenant**), or multitenant plus personal Microsoft accounts. Choose single tenant unless you really publish the app to other organisations.
- **Redirect URIs**: where tokens are sent after sign-in. List only exact HTTPS addresses you own, never wildcards, and remove old ones. A forgotten redirect URI on an expired domain can be taken over.

## Credentials: from worst to best

An application proves who it is with a credential.

1. **Client secret**: a password for the app. Easy to leak in code or logs. If you must use one, give it a short expiry and store it in Azure Key Vault.
2. **Certificate**: the app proves it holds a private key. Preferred over secrets, especially with the key kept in Key Vault and rotated.
3. **Federated identity credential**: no secret at all. The app trusts tokens from an external identity provider, such as **GitHub Actions**, **Kubernetes** or another OpenID Connect issuer, for one exact issuer and subject. Nothing can leak because nothing is stored.

For Azure resources talking to other Azure services, a managed identity is better still, because Azure handles the credential for you.

### Policies that enforce good credentials

- **App management policies** (set with Microsoft Graph) can block new client secrets, or cap certificate lifetime, for the whole tenant or for specific apps. They can apply only to apps created after a date you choose, so existing apps keep working while you migrate. Check the current documentation for licensing.
- **App instance property lock** stops anyone adding or changing sensitive credentials on the app's service principals, in any tenant. Since June 2026 it is enabled by default for new apps; review it on older ones.

## Enterprise application properties

On each enterprise application, under **Properties**:

| Setting | Effect |
|---|---|
| **Enabled for users to sign in?** | No blocks all sign-ins, a quick way to contain a suspicious app |
| **Assignment required?** | Yes means only assigned users and groups can sign in or get tokens |
| **Visible to users?** | Whether the app appears in My Apps |

With **Assignment required** set, use **Users and groups** to assign people, optionally to an **app role** the app defines, such as Reader or Approver. This is how you limit an internal app to the finance team.

**Single sign-on** options include SAML (for apps that speak SAML) and OpenID Connect (for modern apps). **Provisioning** creates and removes user accounts in the app automatically, often with SCIM.

## Owners: small list, big power

App owners can change the app's settings and **add credentials**. If an app holds powerful permissions, every owner can effectively act as that app. Keep owners few, prefer admins with roles assigned through Privileged Identity Management over named developers, and review owners when people change jobs.

## Monitoring and Conditional Access

- **Sign-in logs** have separate tabs for **service principal sign-ins** and **managed identity sign-ins**. Check them for apps signing in from unexpected places.
- **Conditional Access for workload identities** can block single-tenant service principals by location or risk. It needs **Workload Identities Premium** licences.

## Worked example

Contoso's CI pipeline signs in as app `cicd-web` with a two-year client secret. The engineer:

1. Adds a federated identity credential that trusts only the `main` branch of `contoso/web-app` on GitHub.
2. Updates the workflow to sign in with OpenID Connect and removes the secret from the app.
3. Removes two former developers as owners.
4. Applies an app management policy that blocks new client secrets on apps created from today.

```bash
az ad app federated-credential create --id <app-id> --parameters '{
  "name": "github-main",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:contoso/web-app:ref:refs/heads/main",
  "audiences": ["api://AzureADTokenExchange"]
}'

# after the workflow works with OIDC, remove the old secret
az ad app credential list --id <app-id>
az ad app credential delete --id <app-id> --key-id <secret-key-id>
```

## Try it

Use a test tenant where you can register apps.

1. In Azure Cloud Shell, create an app: `az ad app create --display-name demo-sec-app --sign-in-audience AzureADMyOrg`. Note its `appId`.
2. Create its service principal: `az ad sp create --id <appId>`.
3. Require assignment: `az ad sp update --id <appId> --set appRoleAssignmentRequired=true`.
4. Add the federated credential above, with your own repository in `subject`, then list it: `az ad app federated-credential list --id <appId>`.
5. In the Microsoft Entra admin center, open **Enterprise apps**, find `demo-sec-app` and review **Properties** and **Owners**.
6. Clean up: `az ad app delete --id <appId>`.

## Exam tips

- One **application object** in the home tenant; one **service principal** in each tenant that uses the app.
- Prefer **federated identity credentials**, then certificates; client secrets last, with short expiry.
- "Only some users may use the app" points to **Assignment required** plus user and group assignment.
- Owners can add credentials, so treat owners of privileged apps as privileged.

## Key terms

- **App registration**: the global application object in the home tenant.
- **Service principal**: the app's local identity in one tenant, managed as an enterprise application.
- **Federated identity credential**: trust in an external issuer's token instead of a stored secret.
- **App management policy**: a tenant rule restricting credential types and lifetimes.
