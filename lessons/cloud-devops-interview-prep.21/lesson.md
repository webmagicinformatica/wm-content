# CI/CD, Git and infrastructure-as-code questions

"What's the difference between continuous delivery and continuous deployment?" And before you finish: "How would you roll back?" These questions are where your own portfolio project helps most. You built a pipeline for `devops-portfolio-app` that tests, builds and publishes an image, and you can point to every answer in its `ci.yml`.

## Continuous integration, delivery and deployment

| Term | What it means |
|---|---|
| Continuous integration (CI) | Everyone merges small changes into the main branch often, and every change is built and tested automatically |
| Continuous delivery | Every change that passes the pipeline is ready to release; a person approves the deployment to production |
| Continuous deployment | Every change that passes the pipeline goes to production automatically, with no manual approval |

The difference between the last two is one thing: whether a human presses the button for production.

## Pipeline stages and quality gates

Your portfolio pipeline is a good example:

1. **On a pull request:** check out the code, set up Python, install dependencies, run `pytest`. A **required status check** (set in branch protection or a ruleset) blocks the merge if tests fail. That is a **quality gate**.
2. **On a push to `main` or a `v*` tag:** build the image and push it to `ghcr.io/<owner>/devops-portfolio-app`, tagged with the commit SHA (and the version tag for releases).
3. **A deployment stage** would come last: staging first, then production, with an approval for continuous delivery.

Where security scans fit: as early as possible ("shift left"). Secret scanning and dependency scanning on the pull request, static code analysis alongside the tests, an image scan after the build and before anything is deployed, and `terraform fmt -check` and `terraform validate` for infrastructure code.

## Deployment strategies and rollback

| Strategy | How it works | Trade-off |
|---|---|---|
| Rolling | Replace servers or pods a few at a time | Cheap, but old and new versions run side by side |
| Blue/green | Run two full environments and switch traffic from blue to green | Fast rollback by switching back; you pay for both during the change |
| Canary | Send a small share of traffic to the new version, widen it if metrics stay healthy | Limits the blast radius; needs good monitoring and traffic splitting |
| Feature flags | Ship code switched off, turn it on later for chosen users | Separates deploying from releasing; old flags must be cleaned up |

**Rollback:** redeploy the previous image. That's why the pipeline tags every image with its commit SHA: each tag points to one known build, so you can redeploy it, unlike a moving tag such as `latest`. Mention databases too: schema changes should work with both the old and new version, or a rollback can break.

## Git questions

**Merge vs rebase.** A merge joins two branches with a merge commit and keeps history exactly as it happened. A rebase replays your commits on top of the other branch: the history is a straight line, but your commits get new IDs. So never rebase commits other people have already pulled. Rebase your own local branch to tidy it; merge shared branches. If you rebase your own pushed branch, push with `--force-with-lease`.

```bash
# Merge: keeps both histories and adds a merge commit
git switch main
git merge feature/healthz

# Rebase: replays your branch's commits on top of main
git switch feature/healthz
git rebase main
```

**Resolving a conflict.** `git status` lists the conflicted files. Edit each one to keep the right lines and remove the `<<<<<<<`, `=======` and `>>>>>>>` markers. Then `git add` the files and run `git commit` for a merge, or `git rebase --continue` for a rebase. `git merge --abort` backs out.

**Reverting a bad commit.** `git revert <commit>` adds a new commit that reverses the change, so it is safe on a shared branch. `git reset` moves the branch back and rewrites history, so keep it for commits you haven't pushed.

**Branching strategies.** In **trunk-based development**, everyone merges small, short-lived branches into `main` at least daily, and feature flags hide unfinished work. **GitHub flow** is: branch from `main`, open a pull request, pass review and checks, merge, deploy. Heavier models with long-lived release branches suit teams with scheduled releases.

## Secrets in pipelines and OIDC

- Never print secrets or put them in code. Store them as encrypted repository or environment secrets; GitHub Actions masks them in logs.
- Your pipeline needs no personal token at all: it pushes to GHCR with the built-in `GITHUB_TOKEN` and `permissions: packages: write`.
- For cloud deployments, use **OIDC federation**. The workflow (with `permissions: id-token: write`) asks GitHub for a short-lived signed token. The cloud trusts GitHub as an identity provider and swaps the token for temporary credentials: an IAM role on AWS, workload identity federation on Azure (Microsoft Entra ID) and on Google Cloud. The trust rule can limit this to one repository and branch or environment, and there are no long-lived keys to leak or rotate.

## Infrastructure-as-code questions

- **Declarative vs imperative:** declarative tools (Terraform, CloudFormation, Bicep, Kubernetes manifests) describe the end state and work out the steps. Imperative scripts list the steps. Good IaC is **idempotent**: running it twice gives the same result.
- **Terraform state** maps your code to the real resources and their IDs. Teams keep it in a remote backend that supports locking, so two people can't apply at once. State can hold sensitive values, so protect it and never commit it to Git.
- **Drift** is when someone changes real infrastructure outside Terraform, such as a console click. `terraform plan` shows the difference; you then undo the change or update the code.
- **Terraform vs Ansible:** Terraform creates and changes infrastructure through provider APIs and tracks it in state. Ansible configures machines (packages, files, services), runs tasks in order over SSH without an agent, and keeps no state file. Teams often use both.

## Worked example: "How would you roll back a bad release?"

- **Define:** "Rollback means returning production to the last known-good version quickly, then investigating."
- **How:** "Every image is tagged with its commit SHA, so I redeploy the previous tag, or switch traffic back in blue/green, and watch error rates and health checks."
- **Example:** "In my portfolio project, each push to `main` publishes `ghcr.io/<owner>/devops-portfolio-app:<sha>`, so the previous build is always one tag away."
- **Trade-off:** "Rollback is easy for stateless code; database changes must stay compatible with the old version, or I need a forward fix instead."

## Try it

1. Open `.github/workflows/ci.yml` in your `devops-portfolio-app` repository.
2. Point to the trigger, the test job, the `permissions` block and the image tags, and say what each does.
3. Write a four-part answer to "continuous delivery vs continuous deployment" using your pipeline.
4. Say the merge vs rebase answer out loud in under a minute.

## Common mistakes

- Using continuous delivery and continuous deployment as if they were the same.
- Rebasing a shared branch and forcing everyone to fix their history.
- Using `git reset --hard` and a force push to undo a commit on `main` instead of `git revert`.
- Storing long-lived cloud keys as pipeline secrets when OIDC is available.
- Committing Terraform state to Git or running it locally with no locking in a team.

## Key terms

- **Quality gate:** a check that must pass before a change can move on.
- **Canary release:** a new version that gets a small share of traffic first.
- **Rebase:** replaying commits on top of another branch, which rewrites their IDs.
- **OIDC federation:** swapping a short-lived identity token for temporary cloud credentials.
- **Drift:** a difference between the code and the real infrastructure.
- **Idempotent:** giving the same result however many times it runs.
