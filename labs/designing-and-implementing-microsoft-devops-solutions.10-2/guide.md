# Lab: Keep a pipeline healthy: cache dependencies, batch CI runs, find flaky tests and set retention

## Goal

Make the `az401-app` pipeline faster and cheaper with a dependency cache and batched CI runs, use pipeline analytics and flaky-test detection to spot unreliable tests, and set retention so old runs and artifacts don't pile up, while keeping the runs you need.

## Where and cost

- Your Azure DevOps project `az401-lab`, the `az401-app` repository and a local clone with Node.js.
- About 35 minutes. Nothing here costs money.

## Before you start

- Labs 06-1 and 08-1 are done: the `az401-app` pipeline runs Jest tests and publishes test results.
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- You're a Project Administrator in `az401-lab` (for the retention and test settings).
- Watch the lessons on pipeline analytics, retention, caching and flaky tests in this section.

## Step 1: Record a baseline

1. Open **Pipelines > az401-app > Runs** and note how long the last successful run took.
2. Open a run, then the **Test** stage job, and note how long the `npm install` step took.

## Step 2: Commit a lockfile and cache npm

A cache needs a key that changes only when your dependencies change, which is what `package-lock.json` gives you.

1. In your clone, on a branch:

   ```bash
   git switch main && git pull
   git switch -c perf/npm-cache
   npm install
   git add package-lock.json
   ```

2. In `azure-pipelines.yml`, add a variable and replace the `npm install && npm test` step in the **Test** stage with a cache step and `npm ci`:

   ```yaml
   variables:
     npm_config_cache: $(Pipeline.Workspace)/.npm
   ```

   ```yaml
           steps:
             - task: NodeTool@0
               inputs:
                 versionSpec: $(nodeVersion)
             - task: Cache@2
               displayName: Cache npm
               inputs:
                 key: 'npm | "$(Agent.OS)" | "$(nodeVersion)" | package-lock.json'
                 restoreKeys: |
                   npm | "$(Agent.OS)" | "$(nodeVersion)"
                 path: $(npm_config_cache)
             - script: npm ci && npm test
               displayName: 'npm test on Node.js $(nodeVersion)'
   ```

   Keep any test-result and coverage publishing steps from lab 08-1 after it.
3. Batch CI runs, so that several pushes in a row while a run is in progress make one new run instead of many. Change the trigger at the top of the file:

   ```yaml
   trigger:
     batch: true
     branches:
       include:
         - main
   ```

4. Commit, push and merge through a pull request.

## Step 3: See the cache work

1. The first run after the merge shows **Cache npm** with `Cache miss`, and a **Post-job: Cache npm** step that uploads the cache.
2. Run the pipeline again. **Cache npm** now says `Cache hit` and restores the files, and `npm ci` takes less time because packages come from the local cache.
3. Compare with your baseline. On a tiny app the saving is seconds; on real projects with hundreds of packages it's often minutes per job.

## Step 4: Add a flaky test and find it

1. On a branch, add `flaky.test.js`:

   ```javascript
   // Fails about one run in three, on purpose, to practise finding flaky tests.
   test('flaky: depends on timing', () => {
     expect(Math.random()).toBeGreaterThan(0.33);
   });
   ```

2. Merge it and run the pipeline five or six times (**Run pipeline** each time; you don't need to wait).
3. In **Project settings > Test management > Flaky test detection**, check that it's **On** with **System detection**. The system marks a test as flaky when it fails and then passes on a re-run of the same code.
4. Open a failed run and select **Rerun failed jobs** on the failed **Test** stage. When the rerun passes on the same commit, the run's **Tests** tab shows `flaky: depends on timing` with a flaky marker.
5. Open **Pipelines > az401-app > Analytics**:
   - **Pipeline pass rate** shows the failures and the failing task.
   - **Test failures** lists `flaky: depends on timing` as the top failing test.
   - **Pipeline duration** shows the trend, including the cache's effect.

Fix the problem at its source: a flaky test hides real failures. Delete `flaky.test.js` through a pull request. (Quarantining a test, by excluding flaky tests from the pass percentage under **Flaky test detection**, is a short-term measure while you fix it.)

## Step 5: Set retention and keep one run

1. Open **Project settings > Pipelines > Settings**. Under **Retention policy**, set:
   - **Days to keep artifacts, symbols and attachments:** `14`
   - **Days to keep runs:** `30`
   - **Number of recent runs to retain per pipeline:** `3`
2. Open the run you'd want to keep (for example, one that deployed to staging), select **More actions (...) > Retain**. The run now has a lease and is kept regardless of the policy. **More actions > View retention leases** lists it.
3. Package retention is separate: in **Artifacts > az401-feed > Feed settings > Retention policies**, you can limit the number of versions kept per package. Note that packages promoted to a view, or downloaded recently, are kept.

## Check your work

- The second run after the merge shows `Cache hit` on **Cache npm**.
- The pipeline's **Analytics > Test failures** lists the flaky test, and it's gone after you deleted it.
- **Project settings > Pipelines > Settings** shows your retention values, and one run has a retention lease.

## Clean up

Keep the cache and retention settings. Remove the retention lease if you don't need the run (**More actions > View retention leases > Remove**). Nothing here costs money.

## Troubleshooting

- **Always `Cache miss`:** the key includes the lockfile, so check `package-lock.json` is committed. The cache is saved only by a successful job on the same branch or its target, and the first run on a pull request branch can't read caches from other pull requests.
- **`npm ci` fails with `can only install with an existing package-lock.json`:** commit the lockfile from step 2.
- **The test isn't marked flaky:** the re-run must be of the same commit, and system detection needs the test to fail and then pass in that pipeline.
- **No Retention policy settings:** they're under **Project settings > Pipelines > Settings** and need Project Administrator rights. Organization settings may set the maximums.
