# Database changes in a pipeline: DACPAC, migrations and safe rollouts

The application deploys in two minutes and rolls back in one. The database is different: a dropped column can't be undeployed, and a schema change that the old code can't handle breaks production the moment it lands. Database changes need their own place in the pipeline, their own review, and a pattern that keeps every step reversible.

## Two ways to describe a schema change

| | State-based | Migration-based |
|---|---|---|
| What you keep in Git | The desired schema, as a SQL project | An ordered list of change scripts |
| How a change is made | A tool compares the model with the target database and generates the script | Each new script runs once, in order, and is recorded in a history table |
| Tools | SQL Server Data Tools SQL projects, built into a **DACPAC** and published with **SqlPackage** | Entity Framework Core migrations, Flyway, Liquibase |
| Pipeline steps | `SqlAzureDacpacDeployment@1` in Azure Pipelines, `azure/sql-action` in GitHub Actions | Run the tool's migrate command, or an idempotent script |

**State-based** suits SQL Server and Azure SQL teams who want the schema readable in one place. The generated script can surprise you, so review it: SqlPackage can produce the script without applying it, and the `BlockOnPossibleDataLoss` property stops a publish that would lose data.

**Migration-based** suits teams who want exact control of every step, and works across many database engines. With Entity Framework Core, `dotnet ef migrations script --idempotent` produces a script that is safe to run against a database at any earlier migration.

## Where database steps go in the pipeline

- Put database changes in their **own stage, before the application stage**, so new code never runs against an old schema.
- Protect production with an **environment** that has an **approval** check, so a person signs off on the schema change.
- Build the DACPAC or migration bundle **once**, publish it as a pipeline artifact, and deploy the same artifact to each environment.
- Sign in with a **managed identity** or a service connection that uses workload identity federation, with a Microsoft Entra user for it in the database. Don't store a SQL password in the pipeline.

## Worked example: an Azure Pipelines database stage

```yaml
stages:
- stage: Database
  jobs:
  - deployment: DeploySchema
    environment: production-db
    pool:
      vmImage: windows-latest
    strategy:
      runOnce:
        deploy:
          steps:
          - task: SqlAzureDacpacDeployment@1
            inputs:
              azureSubscription: sc-octo-app
              AuthenticationType: servicePrincipal
              ServerName: octo-sql.database.windows.net
              DatabaseName: octo-db
              deployType: DacpacTask
              DeploymentAction: Publish
              DacpacFile: $(Pipeline.Workspace)/db/octo-db.dacpac
              AdditionalArguments: /p:BlockOnPossibleDataLoss=true

- stage: App
  dependsOn: Database
  jobs:
  - deployment: DeployApp
    environment: production
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          - script: echo "Deploy the application here"
```

The `Database` stage deploys the DACPAC from the build artifact (an artifact named `db`, published by an earlier build stage that isn't shown; a deployment job downloads it to `$(Pipeline.Workspace)/db`) to Azure SQL, using the identity of the `sc-octo-app` service connection. The `production-db` environment carries the approval check. The `App` stage runs only after the database stage succeeds. The `SqlAzureDacpacDeployment@1` task runs on Windows agents. In GitHub Actions, the same step is `azure/sql-action` after `azure/login`, inside a job that uses a protected environment.

## Expand and contract

Most outages from schema changes come from a mismatch between the schema and the code that is running during the rollout. The **expand-and-contract** pattern (also called parallel change) avoids it. Say a `Customers` table has a `Phone` column that must become `MobilePhone`:

1. **Expand**: add `MobilePhone` as a new nullable column and copy the data across. The old code still works, because `Phone` is still there.
2. **Migrate**: deploy code that writes both columns and reads `MobilePhone`. If you roll this code back, the previous version still finds `Phone`.
3. **Contract**: in a later release, when no running code uses `Phone`, remove it.

Every step is backward compatible, so each release can be rolled back on its own. A direct rename would break any instance still running the old code.

## Safety habits

- **Back up first.** Before a risky change, take a copy of the database or note the time for **point-in-time restore**, which Azure SQL supports through its automatic backups.
- **Review the generated script** in the pull request, not just the model or migration code.
- **Test migrations against production-shaped data**: a copy with realistic volume and awkward values, with personal data masked. A change that is instant on an empty table can lock a large one for minutes.
- **Keep changes small**, so each one is easy to review and to reverse.

## Try it

1. Create an Azure SQL Database on a free or low-cost tier in a test resource group, and a SQL project in Visual Studio Code or Visual Studio with one table.
2. Build it to a DACPAC, then run `SqlPackage /Action:Script` against your database to see the script it would apply, without applying it.
3. Add a nullable column, rebuild, and run `SqlPackage /Action:Publish`.
4. Clean up: delete the resource group.

## Exam tips

- State-based means a DACPAC compared with the target; migration-based means ordered scripts with a history table.
- Run database changes in a stage before the app, with an environment approval for production.
- Use expand and contract for breaking changes, so each release stays backward compatible.
- Authenticate with a managed identity or service connection, not a stored SQL password.
- Plan recovery with backups or point-in-time restore before risky changes.

## Key terms

- **DACPAC**: a package that describes a database schema, built from a SQL project.
- **SqlPackage**: the command-line tool that publishes a DACPAC or generates its script.
- **Migration**: one ordered change script, applied once and recorded.
- **Expand and contract**: adding the new structure, moving code to it, then removing the old structure in a later release.
