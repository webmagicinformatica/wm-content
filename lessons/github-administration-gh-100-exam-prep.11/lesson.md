# Designing secret scope and access for an organization

A payments deploy key is stored as an organization secret with access for "All repositories". Months later, a test workflow in an unrelated repository prints its environment variables while debugging. The key is masked in the log, but the workflow could read it, and so could every other repository in the organization. Nothing was hacked; the secret was simply scoped too widely. Designing where each secret lives, and who and what can read it, prevents this.

## The three levels for GitHub Actions secrets

| Level | Who manages it | Who can read it |
|---|---|---|
| Organization | Organization owners, or people with a custom role that grants secret management | Repositories chosen by the access policy |
| Repository | Repository admins | Every workflow in that repository |
| Environment | Repository admins | Only jobs that use that environment, after its protection rules pass |

**Organization secrets** have an access policy with three choices:

- **All repositories**
- **Private repositories** (private and internal)
- **Selected repositories**, a list you maintain

"Selected repositories" is the least-privilege choice for anything sensitive. On GitHub Free, organization secrets cannot be used by private repositories; check the current documentation for your plan.

**Environment secrets** are the strongest scope. A job reads them only if it declares `environment: production`, and only after the environment's protection rules pass: required reviewers, a wait timer, or deployment branch and tag rules that allow only `main`, for example.

## No enterprise-level Actions secrets

You cannot create a GitHub Actions secret at the enterprise level and share it with every organization. To share a value across organizations, either keep it in an external vault and fetch it at run time (the vault pattern, covered with third-party vaults), or use automation that writes the same organization secret into each organization through the REST API. Check the current documentation, because this area changes.

## When names clash

If the same name exists at several levels, the lowest level wins:

**environment > repository > organization**

A repository secret named `API_TOKEN` hides an organization secret with the same name. That is useful for overrides, and confusing when it happens by accident, so agree on naming rules such as a prefix per system (`PAYMENTS_`, `DOCS_`).

## Separate stores: Dependabot and Codespaces

GitHub has more than one kind of secret, and they do not mix:

- **Actions secrets**: read by workflows.
- **Dependabot secrets**: read by Dependabot when it reaches private registries, and by workflow runs that Dependabot triggers. Those runs do not receive Actions secrets.
- **Codespaces secrets**: set at user, repository or organization level and loaded into codespaces as environment variables.

A value that Dependabot or a codespace needs must be stored in that store too.

## Who can manage secrets

- **Organization owners** manage organization secrets and their access policies.
- **Custom organization roles** (GitHub Enterprise Cloud) can include permissions to manage Actions secrets, so a platform team can manage them without being owners.
- **Repository admins** manage repository and environment secrets.
- Nobody can read a secret's value back, in the UI or the API. You can only replace or delete it.

## Limits and what does not belong in secrets

GitHub limits how many secrets you can store at each level and the size of each secret (check the current documentation for the numbers). If a repository has access to more organization secrets than the per-workflow limit, only some are usable. Keep secrets small and sensitive:

- passwords, API keys, signing keys, tokens
- not large configuration files, certificate bundles or non-sensitive settings, which belong in **variables** or in the repository
- if a large file must stay secret, encrypt it in the repository and store only the decryption key as a secret

## Worked example

An organization `my-org` sets out a design:

| Secret | Level | Access |
|---|---|---|
| `SONAR_TOKEN` | Organization | Selected repositories: the six services that run scans |
| `NPM_READ_TOKEN` | Organization and Dependabot | Private repositories |
| `STAGING_DB_PASSWORD` | Environment `staging` in `payments-api` | Branch rule: `main` and `release/*` |
| `PROD_DEPLOY_KEY` | Environment `production` in `payments-api` | Required reviewers: `payments-oncall` |

The organization secret is created with selected access from the command line:

```bash
gh secret set SONAR_TOKEN --org my-org --visibility selected --repos payments-api,orders-api
```

And a deploy job reads the production secret only after approval:

```yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - run: ./deploy.sh
        env:
          DEPLOY_KEY: ${{ secrets.PROD_DEPLOY_KEY }}
```

## Try it

1. In an organization you own, open **Settings > Secrets and variables > Actions** and select **New organization secret**.
2. Name it `TRY_SECRET`, give it a dummy value and set **Repository access** to **Selected repositories** with one public repository.
3. Note the separate **Dependabot** and **Codespaces** entries under **Secrets and variables**.
4. In one repository, open **Settings > Environments** and look at the protection rules an environment offers.
5. Clean up: delete `TRY_SECRET`.

## Exam tips

- Organization secrets: All, Private or **Selected** repositories; choose Selected for sensitive values.
- There are no enterprise-level Actions secrets; share across organizations with a vault or automation.
- Name clashes: environment beats repository, repository beats organization.
- Dependabot and Codespaces secrets are separate stores; Dependabot-triggered runs do not get Actions secrets.
- Environment secrets wait for required reviewers and branch rules.

## Key terms

- **Access policy**: the list of repositories that can read an organization secret.
- **Environment secret**: a secret released only to jobs that use a protected environment.
- **Dependabot secret**: a secret available to Dependabot and the runs it triggers.
- **Codespaces secret**: a secret loaded into codespaces as an environment variable.
- **Variable**: a non-sensitive value stored next to secrets and readable in logs.
