# Secrets in Azure Pipelines: secret variables, Azure Key Vault and secure files

A deployment script needs a database password and a code-signing certificate. The quick fix is to paste the password into the YAML and commit the certificate to the repository. Both are now readable by anyone who can read the code, forever, in Git history. Azure Pipelines gives you three better places: secret variables, Azure Key Vault and secure files.

## Secret variables

A **secret variable** is a pipeline variable whose value Azure Pipelines encrypts and hides.

- Set it in the pipeline editor under **Variables** with **Keep this value secret**, or in a **variable group** under **Pipelines > Library** with the lock icon.
- Its value is **masked** as `***` in logs.
- It is **not given to builds of fork pull requests** by default, so a stranger's pull request can't read it.
- It is **not passed to scripts automatically**. You map it into the step's environment with `env:`.
- Never write the value in the YAML file itself: the file is in Git, and anyone who can read the repository can read it.

## Azure Key Vault in a pipeline

**Azure Key Vault** keeps secrets, keys and certificates in one place, with access control and audit logs. A pipeline reads from it through an **Azure Resource Manager service connection**. The connection's identity needs permission to get and list secrets: the **Key Vault Secrets User** role when the vault uses Azure RBAC, or Get and List in an access policy.

There are two ways to use it:

| | **Linked variable group** | **AzureKeyVault@2 task** |
|---|---|---|
| Set up in | Pipelines > Library | A step in the YAML |
| When values are read | When the run starts | When the step runs |
| Which secrets | The ones you add to the group | A filter: names or `*` |
| Good for | Sharing the same secrets across pipelines | One pipeline, or a vault chosen at runtime |

For a linked group, turn on **Link secrets from an Azure key vault as variables**, choose the service connection and the vault, and add the secrets you need. Either way, each secret becomes a secret variable with the same name, masked in logs.

## Secure files

Some secrets are files: signing certificates, Apple provisioning profiles, Android keystores. Upload them to **Pipelines > Library > Secure files**. The **DownloadSecureFile@1** task downloads one to the agent's temporary folder and gives you its path in an output variable. The file is deleted when the job ends.

## Permissions and checks

Variable groups and secure files are protected resources, like service connections.

- **Pipeline permissions**: authorise only the pipelines that need each item, instead of opening it to all pipelines.
- **Security** roles on the Library item control who can view, use or change it.
- **Approvals and checks** on a variable group or secure file run before any job that uses it, for example an approval before production secrets are read.

## Worked example

A pipeline deploys with a shared variable group, one secret from Key Vault and a signing certificate:

```yaml
variables:
- group: octo-app-settings

steps:
- task: AzureKeyVault@2
  inputs:
    azureSubscription: octo-app-prod
    KeyVaultName: kv-octo-app
    SecretsFilter: 'db-password'
    RunAsPreJob: false

- task: DownloadSecureFile@1
  name: signingCert
  inputs:
    secureFile: signing.pfx

- script: ./deploy.sh --cert "$(signingCert.secureFilePath)"
  env:
    DB_PASSWORD: $(db-password)
```

The Key Vault task turns the secret `db-password` into a secret variable. The script gets it only because `env:` maps it to `DB_PASSWORD`. The certificate's path comes from the task's output variable, and the file is gone after the job. In the log, the password shows as `***`. The YAML holds only names: a group, a vault, a secret and a file, never a value.

## GitHub Actions equivalents

- **Repository secrets** and **organization secrets** (shared with chosen repositories) are read as `${{ secrets.NAME }}`.
- **Environment secrets** are given only to jobs that use that environment, after its protection rules, such as required reviewers, pass.
- Secrets are masked as `***` in logs and are not passed to workflows triggered from forks, apart from a read-only `GITHUB_TOKEN`.
- To read Key Vault directly, sign in with `azure/login` and run `az keyvault secret show`:

```yaml
- uses: azure/login@v2
  with:
    client-id: ${{ vars.AZURE_CLIENT_ID }}
    tenant-id: ${{ vars.AZURE_TENANT_ID }}
    subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
- run: |
    value=$(az keyvault secret show --vault-name kv-octo-app --name db-password --query value -o tsv)
    echo "::add-mask::$value"
```

The `add-mask` command hides the value in later log lines.

## Habits that keep secrets safe

- **Never print** a secret, even masked; a transformed value, such as one encoded in Base64, is not masked.
- **Rotate** secrets on a schedule, and right away after any leak.
- **Prefer federation** over stored credentials: a service connection with workload identity federation means the secret that unlocks your vault is not stored anywhere.

## Try it

1. Create a test key vault and add a secret `demo-secret`. Give your pipeline's service connection identity the Key Vault Secrets User role on it.
2. Add an `AzureKeyVault@2` step with `SecretsFilter: 'demo-secret'`, then a script step that maps it with `env:` and prints only its length, for example `echo ${#DEMO}`.
3. Upload any small test file to **Library > Secure files** and download it with `DownloadSecureFile@1`. Print its path.
4. Clean up: delete the secure file, remove the role assignment, and delete the test key vault.

## Exam tips

- Secret variables are masked, not given to fork builds by default, and must be mapped into scripts with `env:`.
- A variable group can link to Azure Key Vault; the `AzureKeyVault@2` task reads secrets at runtime. Both go through a service connection that can get and list secrets.
- Secure files are downloaded with `DownloadSecureFile@1` to a temporary path and deleted after the job.
- Variable groups and secure files support pipeline permissions and approvals and checks.
- In GitHub Actions, environment secrets plus required reviewers protect production secrets.

## Key terms

- **Secret variable**: an encrypted, masked pipeline variable.
- **Variable group**: a Library item that shares variables across pipelines; it can link to Key Vault.
- **Secure file**: a file stored encrypted in the Library and downloaded only while a job runs.
- **Masking**: replacing a secret's value with `***` in logs.
