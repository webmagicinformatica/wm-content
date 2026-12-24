# Lab: Deploy database changes from Azure Pipelines with versioned migrations and expand-and-contract

## Goal

Run database migrations against an Azure SQL Database (free offer) from Azure Pipelines, signing in with the pipeline's workload identity federation service connection, so no database password is stored anywhere. Then rename a column safely with expand-and-contract.

## Where and cost

- Azure Cloud Shell and the Azure portal, your Azure DevOps project `az401-lab` and your `az401-app` repository.
- About 45 minutes.
- Free: the Azure SQL Database free offer gives each database 100,000 vCore-seconds, 32 GB of data and 32 GB of backup storage a month (up to 10 such databases per subscription). With **auto-pause at the free limit**, it never bills. The logical server itself costs nothing.

## Before you start

- Lab 09-1 is done: `az401-lab` has an Azure Resource Manager service connection with workload identity federation. Note its name under **Project settings > Service connections**.
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lesson on database deployment approaches and expand-and-contract in this section.

## Step 1: Create the server and a free database

In Cloud Shell. The server uses Microsoft Entra authentication only, with you as its administrator:

```bash
RG=rg-az401-labs
LOC=centralindia            # your resource group's region
SQL=az401-sql-<your initials>
ME_NAME=$(az ad signed-in-user show --query userPrincipalName -o tsv)
ME_ID=$(az ad signed-in-user show --query id -o tsv)

az sql server create --name $SQL --resource-group $RG --location $LOC \
  --enable-ad-only-auth --external-admin-principal-type User \
  --external-admin-name "$ME_NAME" --external-admin-sid "$ME_ID"

az sql db create --name az401db --server $SQL --resource-group $RG \
  --edition GeneralPurpose --family Gen5 --capacity 2 --compute-model Serverless \
  --use-free-limit true --free-limit-exhaustion-behavior AutoPause
```

Let Azure-hosted agents reach the server (the rule `0.0.0.0` means "Azure services", not the internet):

```bash
az sql server firewall-rule create --name AllowAzureServices --server $SQL --resource-group $RG \
  --start-ip-address 0.0.0.0 --end-ip-address 0.0.0.0
```

Check that the database is on the free offer:

```bash
az sql db show --name az401db --server $SQL --resource-group $RG --query "{free:useFreeLimit, behavior:freeLimitExhaustionBehavior}"
```

Expected: `"free": true` and `"behavior": "AutoPause"`.

## Step 2: Give the pipeline's identity a database user

1. In Azure DevOps, open your service connection and select **Manage App registration** (or **Manage service connection roles**). Note the app registration's **Display name**, for example `myorg-az401-lab-<guid>`.
2. In the Azure portal, open the database `az401db` > **Query editor (preview)** and sign in with **Microsoft Entra authentication**. If it asks to allow your IP address, select **Allowlist IP** and sign in again.
3. Run (replace the name):

   ```sql
   CREATE USER [myorg-az401-lab-<guid>] FROM EXTERNAL PROVIDER;
   ALTER ROLE db_ddladmin ADD MEMBER [myorg-az401-lab-<guid>];
   ALTER ROLE db_datareader ADD MEMBER [myorg-az401-lab-<guid>];
   ALTER ROLE db_datawriter ADD MEMBER [myorg-az401-lab-<guid>];
   ```

   The messages pane shows `Query succeeded`.

## Step 3: Add migrations and a runner

In `az401-app`, on a branch, create these files.

`db/package.json`:

```json
{
  "name": "az401-db",
  "private": true,
  "dependencies": { "mssql": "^12.0.0" }
}
```

`db/migrate.js` applies every `.sql` file in `db/migrations` once, in name order, and records it in `dbo.schema_version`:

```javascript
const fs = require('fs');
const path = require('path');
const sql = require('mssql');

async function main() {
  const pool = await sql.connect({
    server: process.env.SQL_SERVER,
    database: process.env.SQL_DB,
    options: { encrypt: true },
    authentication: {
      type: 'azure-active-directory-access-token',
      options: { token: process.env.SQL_TOKEN },
    },
  });
  await pool.request().batch(
    "IF OBJECT_ID('dbo.schema_version') IS NULL " +
      'CREATE TABLE dbo.schema_version (id nvarchar(200) PRIMARY KEY, applied_at datetime2 DEFAULT SYSUTCDATETIME())'
  );
  const applied = new Set((await pool.request().query('SELECT id FROM dbo.schema_version')).recordset.map((r) => r.id));
  const dir = path.join(__dirname, 'migrations');
  for (const file of fs.readdirSync(dir).filter((f) => f.endsWith('.sql')).sort()) {
    if (applied.has(file)) {
      console.log(`skip    ${file}`);
      continue;
    }
    const tx = new sql.Transaction(pool);
    await tx.begin();
    try {
      await new sql.Request(tx).batch(fs.readFileSync(path.join(dir, file), 'utf8'));
      await new sql.Request(tx).input('id', sql.NVarChar, file).query('INSERT INTO dbo.schema_version (id) VALUES (@id)');
      await tx.commit();
      console.log(`applied ${file}`);
    } catch (err) {
      await tx.rollback();
      throw err;
    }
  }
  await pool.close();
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
```

`db/migrations/001_create_customers.sql`:

```sql
CREATE TABLE dbo.customers (
  id int IDENTITY(1,1) PRIMARY KEY,
  name nvarchar(100) NOT NULL
);
INSERT INTO dbo.customers (name) VALUES (N'Asha'), (N'Ben');
```

Each file runs as one batch, so don't use `GO` separators.

## Step 4: Add the database pipeline

Create `pipelines/db.yml` (replace the service connection name and server name):

```yaml
trigger:
  branches:
    include: [main]
  paths:
    include: [db/*]
pr: none

pool:
  vmImage: ubuntu-latest

stages:
  - stage: Database
    jobs:
      - job: Migrate
        steps:
          - task: AzureCLI@2
            displayName: Run migrations
            inputs:
              azureSubscription: '<your service connection name>'
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                export SQL_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)
                cd db && npm install --no-audit --no-fund && node migrate.js
            env:
              SQL_SERVER: az401-sql-<your initials>.database.windows.net
              SQL_DB: az401db

  - stage: App
    dependsOn: Database
    jobs:
      - job: Deploy
        steps:
          - script: echo "Deploy the app only after the schema it needs is in place"
```

The `App` stage depends on `Database`, so the schema change always lands before the code that uses it.

Merge everything to `main`, then create the pipeline (**Pipelines > New pipeline > GitHub (YAML) > az401-app > Existing Azure Pipelines YAML file > /pipelines/db.yml**), name it `az401-db` and run it. Permit the service connection if asked.

Expected in **Run migrations**: `applied 001_create_customers.sql`. Run it again: `skip    001_create_customers.sql`. Migrations are safe to re-run.

## Step 5: Rename a column with expand-and-contract

Renaming `name` to `full_name` in one step would break the running app the moment the migration runs. Do it in two releases.

**Expand** (release 1): add the new column, copy the data, keep the old one. Add `db/migrations/002_expand_full_name.sql`:

```sql
ALTER TABLE dbo.customers ADD full_name nvarchar(100) NULL;
EXEC('UPDATE dbo.customers SET full_name = name WHERE full_name IS NULL');
```

(`EXEC` runs the update as its own batch, after the column exists.) Merge it; the pipeline applies `002`. Both old and new app versions work now: the old one reads `name`, the new one reads `full_name`.

**Contract** (release 2, once no running code uses `name`): add `db/migrations/003_contract_drop_name.sql`:

```sql
ALTER TABLE dbo.customers ALTER COLUMN full_name nvarchar(100) NOT NULL;
ALTER TABLE dbo.customers DROP COLUMN name;
```

Merge it; the pipeline applies only `003`.

## Check your work

In the portal's Query editor:

```sql
SELECT id, applied_at FROM dbo.schema_version ORDER BY id;
SELECT * FROM dbo.customers;
```

- `schema_version` lists `001`, `002` and `003`, each applied once.
- `customers` has `id` and `full_name` (with Asha and Ben), and no `name` column.
- No password or connection string with a secret is stored in the repository, the pipeline or a variable group.

## Clean up

Delete the database and the server (the free database costs nothing while it exists, but there's no reason to keep it):

```bash
az sql db delete --name az401db --server az401-sql-<your initials> --resource-group rg-az401-labs --yes
az sql server delete --name az401-sql-<your initials> --resource-group rg-az401-labs --yes
```

Keep the pipeline file; disable the `az401-db` pipeline (**More actions > Settings > Disabled**) or delete it. Close the Query editor and any other connections first, so the database can pause.

## Troubleshooting

- **`Login failed for user '<token-identified principal>'`:** the database user's name must match the app registration's display name exactly, and it must be created in `az401db`, not `master`.
- **`Database 'az401db' on server ... is not currently available` (error 40613):** the free database was paused and is resuming. Re-run the job after a minute.
- **Connection timeout:** the `AllowAzureServices` firewall rule is missing.
- **`Invalid column name 'full_name'` in 002:** the `UPDATE` must run in its own batch; keep it inside `EXEC('...')`.
- **`az ad signed-in-user show` fails in Cloud Shell:** sign in again with `az login`, or find your user's object ID under **Microsoft Entra ID > Users**.
