# Optimising pipelines: flaky tests, cost, time, concurrency and reliability

A pull request pipeline that took eight minutes last year now takes twenty-five. Developers push three commits in a row and three full runs queue up. One test fails about one run in ten, so people press "re-run" without reading the log. Each problem costs time, money and trust. You fix them the same way: measure, change one thing, and measure again.

## Find the slow parts first

Don't guess. Look at the data you already have:

- **Stage and job durations**: Azure DevOps pipeline analytics shows pass rate and duration trends; in GitHub, the Actions **performance metrics** show job run times and queue times.
- **The run timeline**: open a slow run and see which step takes the time. Often it's restoring packages, a full Git clone or one long test job.
- **Cache hit rates**: the cache step logs say whether the cache was restored. A key that never matches gives you the cost of saving a cache with none of the benefit.
- **Queue time**: if runs wait for an agent before they start, you need more parallel capacity or fewer wasted runs, not faster steps.

## Make it faster

- **Cache dependencies**: `Cache@2` in Azure Pipelines and `actions/cache@v4` (or the `cache` input of `actions/setup-node@v4`) in GitHub Actions. Key the cache on the lock file, so it changes only when dependencies change.
- **Shallow fetch**: fetch only the latest commit. `actions/checkout` does this by default; in Azure Pipelines set `fetchDepth: 1` on the checkout step (check your pipeline's setting, since older pipelines may still fetch full history).
- **Parallel jobs and test slicing**: split a long test suite across several jobs. In GitHub Actions use a matrix; in Azure Pipelines use `strategy: parallel`, and test tools such as `VSTest@3` can distribute tests across the jobs.
- **Path filters**: skip work a change can't affect. A documentation change doesn't need the integration tests. Use `paths` under `trigger` in Azure Pipelines and under `on.push` or `on.pull_request` in GitHub Actions.

```yaml
variables:
  npm_config_cache: $(Pipeline.Workspace)/.npm
steps:
- checkout: self
  fetchDepth: 1
- task: Cache@2
  inputs:
    key: 'npm | "$(Agent.OS)" | package-lock.json'
    restoreKeys: |
      npm | "$(Agent.OS)"
    path: $(npm_config_cache)
- script: npm ci
  retryCountOnTaskFailure: 2
  timeoutInMinutes: 10
```

## Spend less

- **Right-size agents**: use a larger agent only for jobs that need it, such as big builds, and a standard one for linting.
- **Cancel superseded runs**: in GitHub Actions, a `concurrency` group with `cancel-in-progress: true` stops the old run when a new commit arrives on the same branch. In Azure Pipelines, `batch: true` on a CI trigger waits for the running build to finish and then builds the new changes together, instead of one run per push.
- **Schedule heavy work off-peak**: run long end-to-end or load suites on a nightly `schedules` trigger, not on every pull request.
- **Retention limits**: keep artifacts, caches and run logs only as long as you need them; storage costs money too.

## Make it reliable

- **Timeouts**: `timeoutInMinutes` in Azure Pipelines and `timeout-minutes` in GitHub Actions stop a hung job before it burns an hour.
- **Retries for transient steps**: `retryCountOnTaskFailure` retries a step that failed because of a network blip, such as a package download. Don't retry tests: a retried test hides flakiness.
- **Pinned tool versions**: pin the Node.js, .NET or Python version and the action versions, so a new release can't break a build overnight.
- **Idempotent deployments**: a deployment that can run twice safely makes retries and reruns harmless.

## Flaky tests

A flaky test passes and fails on the same code. It teaches people to ignore red builds.

1. **Detect**: Azure DevOps test analytics can mark tests as flaky, and its test reports show pass rates per test. In GitHub, publish test results and look for tests that fail and then pass on a re-run.
2. **Quarantine**: move the test into a separate, non-blocking group, with an **owner** and a **deadline**. Keep running it so you can see when it's fixed.
3. **Fix the cause**: timing assumptions, shared test data, test order, real network calls.

Never let a flaky test silently pass or silently vanish. Quarantine is visible and temporary.

## Worked example: a faster GitHub Actions workflow

```yaml
on:
  pull_request:
    paths: ['src/**', 'package*.json']
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    strategy:
      matrix:
        shard: [1, 2, 3]
    steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-node@v4
      with:
        node-version: 22
        cache: npm
    - run: npm ci
    - run: npx jest --shard=${{ matrix.shard }}/3
```

The path filter skips runs for changes outside the code. The concurrency group cancels the older run on the same branch. The npm cache saves the download, and three shards run the tests in parallel. The timeout caps a hung job.

## Measure before and after

Record the median duration, the queue time and the cost for a week before a change. Make one change, then compare the next week. If a change doesn't move the numbers, undo it: every cache and shard is something to maintain.

## Try it

1. In your practice repository, note the duration of your last five workflow runs.
2. Add the `cache: npm` input, a `concurrency` group and `timeout-minutes` to the workflow.
3. Push two commits quickly and check that the first run is cancelled; compare the new durations.
4. Clean up: keep the changes if they helped, or revert the commit.

## Exam tips

- Caching (`Cache@2`, `actions/cache`), shallow fetch, parallel jobs and path filters reduce time.
- Concurrency groups with `cancel-in-progress` and batched CI triggers reduce wasted runs.
- `timeoutInMinutes`, `timeout-minutes` and `retryCountOnTaskFailure` improve reliability.
- Flaky tests: detect with test analytics, quarantine with an owner and deadline, fix the cause.

## Key terms

- **Cache key**: the value that decides whether a saved cache matches, usually a lock file hash.
- **Shallow fetch**: cloning only recent commits.
- **Test slicing**: splitting tests across parallel jobs.
- **Flaky test**: a test that passes and fails on the same code.
- **Quarantine**: running a flaky test outside the blocking result until it's fixed.
