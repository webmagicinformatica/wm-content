# Workforce Identity Federation: sign in to Google Cloud with your own identity provider

Your company keeps every employee in Okta. Security has one rule: no second set of passwords, and no copies of user accounts in other systems. Yet engineers need the Google Cloud console and `gcloud`. **Workforce Identity Federation** lets them sign in with their existing Okta, Microsoft Entra ID or other identity provider (IdP) accounts, while IAM still decides what each person can do.

## What it solves

With Cloud Identity, each person has a Google-side account, either created by hand or synced from the directory. Workforce Identity Federation skips that copy. Google Cloud trusts tokens from your IdP directly, using **OpenID Connect (OIDC)** or **SAML 2.0**. The IdP stays the single source of truth: disable someone there and they can no longer sign in.

## The building blocks

- **Workforce identity pool**: a group of external identities, created at the **organization** level (not in a project). You can set the session length.
- **Workforce identity pool provider**: one per IdP in a pool. It holds the IdP's details: the issuer URI and client ID for OIDC, or the IdP metadata for SAML.
- **Attribute mapping**: turns claims in the IdP's token into Google attributes. `google.subject` (required) identifies the user; `google.groups` carries group membership; you can add `attribute.department` and other custom attributes.
- **Attribute condition**: an optional CEL expression that must be true for sign-in to work, for example only users in the `gcp-users` group.

You need the Workforce Identity Pool Admin role (`roles/iam.workforcePoolAdmin`) on the organization. The feature itself has no charge.

```bash
gcloud iam workforce-pools create corp-pool \
  --organization=ORGANIZATION_ID --location=global \
  --display-name="Corporate users" --session-duration=3600s

gcloud iam workforce-pools providers create-oidc okta \
  --workforce-pool=corp-pool --location=global \
  --issuer-uri="https://example.okta.com" \
  --client-id="CLIENT_ID" \
  --web-sso-response-type="id-token" \
  --web-sso-assertion-claims-behavior="only-id-token-claims" \
  --attribute-mapping="google.subject=assertion.sub,google.groups=assertion.groups" \
  --attribute-condition="'gcp-users' in assertion.groups"
```

For SAML, the command is `providers create-saml` with `--idp-metadata-path` pointing to the IdP's metadata file.

## Granting access to federated users

Federated users have no Google account, so IAM names them with principal identifiers:

| Who | Principal |
|---|---|
| One user | `principal://iam.googleapis.com/locations/global/workforcePools/corp-pool/subject/SUBJECT` |
| A group | `principalSet://iam.googleapis.com/locations/global/workforcePools/corp-pool/group/GROUP` |
| Everyone in the pool | `principalSet://iam.googleapis.com/locations/global/workforcePools/corp-pool/*` |

```bash
gcloud projects add-iam-policy-binding my-project \
  --role="roles/viewer" \
  --member="principalSet://iam.googleapis.com/locations/global/workforcePools/corp-pool/group/gcp-developers"
```

Granting to group principal sets follows the same rule as everywhere in IAM: manage membership in the IdP, grant roles once.

## How users sign in

- **Console**: federated users use the federated console at `console.cloud.google` (no `.com`), through a sign-in URL that names the pool and provider. They are sent to the IdP, sign in there, and come back.
- **gcloud**: create a login configuration once, then sign in with it.

```bash
gcloud iam workforce-pools create-login-config \
  locations/global/workforcePools/corp-pool/providers/okta \
  --output-file=login.json
gcloud auth login --login-config=login.json
```

## Workforce versus workload

| | Workforce Identity Federation | Workload Identity Federation |
|---|---|---|
| For | People | Code running outside Google Cloud (CI pipelines, other clouds) |
| Pool lives in | The organization | A project |
| Result | A federated user session | Short-lived tokens, often by impersonating a service account |

Some Google Cloud products don't support federated users yet. Check the supported products list before you plan a migration.

## Try it

1. Read the **Workforce Identity Federation** page in the IAM documentation and find the list of supported products.
2. If you have an organization and an IdP test tenant, create a pool and an OIDC provider with the commands above, using an attribute condition on a test group.
3. Grant `roles/viewer` on a test project to the test group's principal set and sign in through the federated console.
4. Clean up: remove the IAM binding, then delete the provider and pool with `gcloud iam workforce-pools providers delete` and `gcloud iam workforce-pools delete`.

## Exam tips

- "Staff sign in with their existing IdP without syncing accounts to Google" points to Workforce Identity Federation; "keep Active Directory and Google in sync" points to Google Cloud Directory Sync.
- Workforce pools are created at the organization level; workload identity pools are created in a project.
- Grant roles to `principalSet://.../group/...` for federated groups.
- Attribute conditions restrict who can use a provider at all.

## Key terms

- **Workforce identity pool**: an organization-level group of external user identities.
- **Provider**: the connection between a pool and one OIDC or SAML identity provider.
- **Attribute mapping**: rules that turn IdP claims into Google attributes such as `google.subject`.
- **Attribute condition**: an expression that must be true for a token to be accepted.
- **Principal set**: an IAM member that names a group of federated identities.
