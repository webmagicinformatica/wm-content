# Lab: Publish to an Azure Artifacts feed and report tests and coverage in Azure Pipelines

## Goal

Create an Azure Artifacts feed that caches npmjs.com, publish test results and code coverage from your pipeline, and publish a package that you promote to the `@Release` view.

## Where and cost

- Your free Azure DevOps organization and GitHub account, in the browser (plus Git on your computer or the GitHub web editor).
- About 35 minutes. The first 2 GiB of Azure Artifacts storage is free.

## Before you start

Continue with the `az401-lab` pipeline from the multi-stage pipeline lab. You edit files in `az401-app` on GitHub.

## Create the feed

1. In `az401-lab`, go to **Artifacts > + Create Feed**.
2. Set:
   - **Name:** `az401-feed`
   - **Visibility:** members of your organization
   - **Upstream sources:** **Include packages from common public sources** selected
   - **Scope:** **Project: az401-lab**
3. Select **Create**.
4. Open **Feed settings** (gear icon) > **Permissions**. Make sure **az401-lab Build Service (my-org)** has the **Feed Publisher (Contributor)** role; if not, select **+ Add users/groups** and add it with that role.

## Point the app at the feed

1. In the feed, select **Connect to feed > npm** and copy the registry line.
2. In `az401-app`, create `.npmrc` with that line. It looks like this:

   ```
   registry=https://pkgs.dev.azure.com/my-org/az401-lab/_packaging/az401-feed/npm/registry/
   always-auth=true
   ```

3. Replace `package.json` with a version that has tests and a scoped name:

   ```json
   {
     "name": "@az401/app",
     "version": "0.1.0",
     "scripts": {
       "build": "echo build ok",
       "test": "jest --ci --reporters=default --reporters=jest-junit --coverage --coverageReporters=cobertura"
     },
     "devDependencies": {
       "jest": "^29.7.0",
       "jest-junit": "^16.0.0"
     },
     "jest-junit": { "outputDirectory": "test-results" }
   }
   ```

4. Add `sum.js` and `sum.test.js`:

   ```javascript
   // sum.js
   module.exports = (a, b) => a + b;
   ```

   ```javascript
   // sum.test.js
   const sum = require('./sum');
   test('adds two numbers', () => {
     expect(sum(2, 3)).toBe(5);
   });
   ```

## Report tests and coverage

Replace the **Test** stage in `azure-pipelines.yml` with this one (keep Build and Deploy):

```yaml
  - stage: Test
    dependsOn: Build
    jobs:
      - job: Test
        steps:
          - task: NodeTool@0
            inputs:
              versionSpec: '20.x'
          - task: npmAuthenticate@0
            inputs:
              workingFile: .npmrc
          - script: npm install
            displayName: 'npm install through az401-feed'
          - script: npm test
            displayName: 'npm test'
          - task: PublishTestResults@2
            condition: succeededOrFailed()
            inputs:
              testResultsFormat: JUnit
              testResultsFiles: 'test-results/junit.xml'
          - task: PublishCodeCoverageResults@2
            inputs:
              summaryFileLocation: '$(System.DefaultWorkingDirectory)/coverage/cobertura-coverage.xml'
          - script: |
              npm version 0.1.$(Build.BuildId) --no-git-tag-version
              npm publish
            displayName: 'Publish @az401/app to az401-feed'
```

The Build stage also runs `npm install`, through the step template, and now needs to sign in to the feed too. In `templates/build-steps.yml`, add this step just before the `npm install` step:

```yaml
  - task: npmAuthenticate@0
    inputs:
      workingFile: .npmrc
```

Commit the changes to `main` (by pull request if your ruleset needs it). Every run of the Test stage publishes a new `0.1.<build id>` version, which is fine for this lab.

## Run and check

1. Run the pipeline. In the **Test** stage, `npm install` downloads Jest and its dependencies through `az401-feed`.
2. Open the run's **Tests** tab: one test passed. Open **Code Coverage**: a report for `sum.js`.
3. Approve the **Deploy** stage if you want the run to finish.
4. In **Artifacts > az401-feed**, change the source filter to **npmjs.com**: the packages that were installed are now saved in the feed.
5. Find `@az401/app`, open it and select **Promote**. Choose **@Release** and select **Promote**.
6. Change the view at the top of the feed to **@Release**: only `@az401/app` is listed.

## Check your work

- The pipeline run shows test results and a coverage report.
- `@az401/app` appears in `az401-feed` in the `@Release` view.

## Clean up

Keep the feed (the first 2 GiB of storage is free). Delete test package versions you don't need from the package's **Versions** page.
