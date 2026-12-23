# Integrating third-party vaults with GitHub Actions

Your company already keeps every database password in one vault, with rotation, an audit trail and an owner for each secret. Now the CI pipelines need some of those passwords. You could copy them into GitHub secrets in thirty repositories, but then they exist in two places, rotation breaks, and the vault's audit trail no longer shows who used them. The better pattern is to leave secrets in the vault and let each workflow fetch what it needs at run time, proving who it is with OpenID Connect (OIDC) instead of a stored credential.

## Why use a vault

- **One source of truth**: a secret is changed once, in one place.
- **Rotation**: the vault can change passwords on a schedule, and workflows always fetch the current value.
- **Audit**: the vault logs every read, with the identity that asked.
- **Dynamic, short-lived credentials**: some vaults create a database user or cloud credential on demand that expires minutes later.
- **Sharing across organizations**: GitHub Actions secrets have no enterprise level, but every organization's workflows can read the same vault path.

## The pattern

1. The job asks GitHub for an OIDC token. It needs `permissions: id-token: write`.
2. GitHub issues a signed token. Its claims describe the run: `repository`, `ref` (the branch or tag), `environment`, `workflow`, `actor` and a `sub` (subject) claim that combines several of them.
3. The job sends the token to the vault.
4. The vault trusts GitHub's issuer, `https://token.actions.githubusercontent.com`, checks the claims against a role you defined, for example "repository is `my-org/payments-api` and ref is `refs/heads/main`".
5. If they match, the vault returns the secrets that role may read, or a short-lived token. Nothing long-lived was stored in GitHub.

## HashiCorp Vault

Enable the JWT auth method in Vault, point it at GitHub's OIDC discovery URL, and create a role whose bound claims name the repository and branch, with a policy that can read only the paths the pipeline needs. In the workflow, `hashicorp/vault-action` does the exchange:

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  migrate:
    runs-on: ubuntu-latest
    steps:
      - uses: hashicorp/vault-action@v3
        with:
          url: https://vault.example.com
          method: jwt
          role: payments-ci
          secrets: |
            secret/data/payments/db password | DB_PASSWORD
      - run: ./migrate.sh
```

The action exports `DB_PASSWORD` as an environment variable for later steps and masks it in the log.

## Microsoft Azure Key Vault and AWS Secrets Manager

The cloud vaults use the same idea through the cloud's own OIDC trust:

- **Azure Key Vault**: `azure/login` signs in with a federated credential (client, tenant and subscription IDs, no client secret). The identity has read access to the key vault, and a step reads the value with the Azure CLI, for example `az keyvault secret show --vault-name my-kv --name db-password --query value -o tsv`.
- **AWS Secrets Manager**: `aws-actions/configure-aws-credentials` assumes an IAM role whose trust policy checks the `sub` claim. The `aws-actions/aws-secretsmanager-get-secrets` action, or the AWS CLI, then reads the secret.

## Masking and handling fetched values

GitHub masks values it knows are secrets. A value you fetch yourself, for example with a CLI command, is not known, so mask it before anything can print it:

```bash
value=$(az keyvault secret show --vault-name my-kv --name db-password --query value -o tsv)
echo "::add-mask::$value"
echo "DB_PASSWORD=$value" >> "$GITHUB_ENV"
```

Also keep fetched values out of artifacts, caches and files you upload, and fetch them in the job that uses them, as late as possible.

## The administrator's part

- **Standard trust settings.** Agree on one pattern for vault roles: bind them to the repository and to a branch or environment, never to "any repository in the organization".
- **Subject claim customization.** An organization or repository can change which claims make up the `sub` claim, for example to add `job_workflow_ref` (the reusable workflow) or `repository_visibility`, through the REST API. Every vault and cloud trust policy must then match the new format. Separately, organization and enterprise admins can add chosen repository custom properties to the token as extra `repo_property_*` claims.
- **Environments.** Bind production roles to an environment with required reviewers, so the token for production is only issued after approval.
- **Allowed actions.** Add the approved vault actions (for example `hashicorp/vault-action`) to the Actions allow list, pin them to a full commit SHA where your policy requires it, and document them.

## Worked example

The `payments` team runs database migrations from `main` only:

1. Vault role `payments-ci` is bound to `repository = my-org/payments-api` and `ref = refs/heads/main`, with read access to `secret/data/payments/db`.
2. The workflow above requests `id-token: write` and runs the vault action.
3. A pull request branch tries the same workflow; its token's `ref` does not match, and Vault refuses.
4. The vault's audit log shows each read with the repository and run that made it.

## Try it

If you have a test HashiCorp Vault or a cloud account you can use safely:

1. Add a workflow with `permissions: id-token: write` and a step that runs `echo "requested a token"`, to confirm OIDC is allowed in your repository.
2. Create a vault or cloud role bound to that repository and the `main` branch only, with read access to one dummy secret.
3. Fetch the dummy secret in the workflow and check that the log shows `***`.
4. Run the workflow from another branch and confirm the vault refuses it.
5. Clean up: delete the role, the dummy secret and the test workflow.

## Exam tips

- The job needs `permissions: id-token: write` to get an OIDC token; that alone grants no access.
- The vault trusts GitHub's issuer and checks claims such as `repository`, `ref` and `environment`.
- Mask values you fetch yourself with `::add-mask::`.
- Vaults are the usual answer for sharing secrets across organizations, since Actions secrets have no enterprise level.
- Changing the organization's OIDC subject claim format means updating every trust policy.

## Key terms

- **OIDC token**: a short-lived, signed token GitHub issues to a job, describing the run.
- **Claim**: one field in the token, such as `repository` or `ref`.
- **Subject (`sub`) claim**: the claim that combines several fields and is often matched by trust policies.
- **Bound claims**: the claim values a vault role requires before it releases secrets.
- **Dynamic secret**: a credential a vault creates on demand that expires soon after.
