# Pipeline artifacts, retention policies and pipeline health analytics

A production incident needs the exact build that went live three months ago, and it has already been deleted. In the next project, storage keeps growing because every run of every pipeline is kept forever. And the team suspects the main pipeline got slower, but nobody can say by how much. Retention policies decide what is kept, and pipeline analytics show how healthy your pipelines are.

## Pipeline health analytics

Each pipeline in Azure Pipelines has an **Analytics** tab with reports built from its runs:

- **Pipeline pass rate**: the share of runs that succeed, the failure trend over time, and the tasks that fail most often.
- **Test failures**: the tests that fail most, their pass rate over time, and which ones are flaky.
- **Pipeline duration**: how long runs take, and which steps take the longest.

Look at trends, not single runs. A pass rate that slides over weeks, or a step whose duration keeps growing, tells you where to spend effort.

Also watch **queue time**: how long jobs wait for an agent. An agent pool's **Analytics** tab shows how many jobs run at once and how many wait. If jobs often queue, you need more parallel jobs or agents; if agents sit idle, you are paying for capacity you don't use.

## Retention in Azure Pipelines

Every run keeps its logs, test results and artifacts until retention deletes it. You set retention for YAML and classic build pipelines in **Project settings > Pipelines > Settings**:

- **Days to keep artifacts, symbols and attachments**.
- **Days to keep runs**.
- **Days to keep pull request runs**, usually shorter.
- **Number of recent runs to retain per pipeline**, so a rarely used pipeline doesn't lose all its history.

Check the current values in your project before you change them; organization settings can limit how long projects keep runs.

**Retention leases** keep a run that is still in use. A run with a lease isn't deleted until the lease expires or is removed. You add one with **Retain** on a run's menu, or a pipeline step can add one through the REST API, for example after a successful production deployment. That is how you keep the exact build that is live.

Classic release pipelines have their own retention on the release pipeline's **Retention** tab: how many days and how many releases to keep. Keeping a release keeps the builds it deployed.

## Pipeline artifacts and build artifacts

| | **Pipeline artifacts** | **Build artifacts** |
|---|---|---|
| Publish with | `publish` keyword or `PublishPipelineArtifact@1` | `PublishBuildArtifacts@1` |
| Download with | `download` keyword or `DownloadPipelineArtifact@2` | `DownloadBuildArtifacts@1` |
| Speed | Faster: content is deduplicated | Slower |
| Status | Recommended | Older option |

Either way, an artifact belongs to its run, and **retention follows the run**: when the run is deleted, its artifacts go with it. A retention lease on the run keeps them too.

## Retention for packages in Azure Artifacts

Packages are not pipeline artifacts. A feed has its own policy under **Feed settings > Retention policies**: a **maximum number of versions per package**, and how many days to keep **recently downloaded** packages. When a package goes over the limit, the oldest versions are deleted automatically. Versions promoted to a view are kept. Check the current documentation for how the policy treats your package types.

## GitHub Actions retention

GitHub Actions keeps artifacts and logs for a set number of days:

- **Settings > Actions > General > Artifact and log retention** sets the default for a repository. An organization or enterprise can set the maximum for its repositories.
- A workflow can set a shorter time for one artifact with `retention-days`.

Check the current documentation for the default and the limits for your plan.

## Worked example

A team publishes its web build as a pipeline artifact:

```yaml
steps:
- script: npm ci && npm run build
- publish: dist
  artifact: web
```

Pull request runs are kept only briefly. Runs for `main` follow the project's normal retention, and after each successful production deployment, a step adds a retention lease to the run, so the live build and its artifact survive until the next release. In the team's GitHub repository, the same build uploads a short-lived preview artifact:

```yaml
- uses: actions/upload-artifact@v4
  with:
    name: web
    path: dist
    retention-days: 7
```

Each month, the team checks the pass-rate and duration reports and the agent pool's queue time.

## Try it

1. Open **Project settings > Pipelines > Settings** in a test project and note the retention values.
2. Open a pipeline's **Analytics** tab and read its pass-rate and duration reports.
3. On one run, select **Retain**, then find the lease on the run's page and remove it.
4. Clean up: nothing to clean up if you changed no settings; otherwise put them back.

## Exam tips

- Project settings control how long runs, pull request runs and artifacts are kept; a minimum number of recent runs per pipeline is always kept.
- Retention leases keep runs that are still in use, such as the build in production.
- Artifacts follow their run's retention; pipeline artifacts are recommended over build artifacts.
- Azure Artifacts feeds have their own retention: a maximum number of versions per package.
- In GitHub Actions, set artifact and log retention per repository or organization, or per artifact with `retention-days`.

## Key terms

- **Retention policy**: rules for how long runs, artifacts or packages are kept.
- **Retention lease**: a hold that stops a run from being deleted.
- **Pipeline artifact**: files published from a run, stored with deduplication.
- **Queue time**: how long a job waits for an agent.
