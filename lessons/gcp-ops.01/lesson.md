# Cloud Build: build configs, steps, substitutions and triggers

Someone on your team builds the release image on their laptop, pushes it, and forgets to run the tests first. A week later nobody can say which commit that image came from. Cloud Build fixes this by running every build the same way, on Google's machines, from a file in your repository, with a log you can read afterwards.

## Builds, steps and builder images

**Cloud Build** is Google Cloud's managed build service. You describe a build in a **build config**, usually a file called `cloudbuild.yaml` at the root of your repository.

- A **build** is a list of **steps**.
- Each step runs inside a container. The step's `name` is the **builder image**: for example `gcr.io/cloud-builders/docker` for Docker, `gcr.io/google.com/cloudsdktool/cloud-sdk` for gcloud, or any public image such as `python:3.12-slim`.
- `args` are passed to the image's entrypoint; set `entrypoint: bash` to run a shell command instead.
- All steps share a `/workspace` folder that holds your source, so one step can use files another step created.
- Steps run in order. Give a step an `id` and use `waitFor` to run independent steps in parallel.

Inside a step's shell command, write `$$VAR` for a shell variable, because a single `$` is read as a Cloud Build substitution.

## Running a build: by hand or from a trigger

There are two ways to start a build:

- **`gcloud builds submit`** uploads your local folder (skipping files listed in `.gcloudignore`) and runs the config. It is good for trying a config out.
- A **trigger** starts a build automatically when something happens in a repository or elsewhere. This is how a real pipeline runs.

Trigger events:

| Event | Typical use |
|---|---|
| Push to a branch | Build and publish on every merge to `main` |
| Pull request | Run tests before a change can merge |
| Push of a tag | Build a release when someone tags `v1.4.0` |
| Manual | Run on demand from the console or gcloud, with chosen values |
| Pub/Sub message | Rebuild when another system publishes an event |
| Webhook | Let an external tool start a build with an HTTP call and a secret |

To use GitHub, GitLab or Bitbucket, you create a **repository connection** (Cloud Build repositories, 2nd gen): a regional **connection** to the host, then **linked repositories** under it. The connection stores its credentials in Secret Manager. Check the current documentation for which hosts and editions each region supports.

## Substitutions

**Substitutions** are variables that Cloud Build replaces in the config before the build runs.

- **Built-in** substitutions are filled in for you: `$PROJECT_ID`, `$BUILD_ID`, `$LOCATION`, and for builds started by a trigger from a repository, `$COMMIT_SHA`, `$SHORT_SHA` (its first seven characters), `$BRANCH_NAME`, `$TAG_NAME` and `$REPO_NAME`.
- **User-defined** substitutions must start with an underscore and use capital letters, digits and underscores, for example `_REGION` or `_TAG`. Set defaults in the config's `substitutions` block and override them with `--substitutions` or in the trigger.

By default, a build fails if you pass a user-defined substitution the config never uses, or use one that has no value. That catches typos early.

## Outputs, logs and options

- **`images`**: images listed here are pushed to the registry when all steps succeed, and they appear in the build's results, which is what build provenance is recorded for.
- **`artifacts`**: non-image outputs, such as files copied to a Cloud Storage bucket, or Maven, Python and npm packages uploaded to Artifact Registry.
- **Logs**: each step's output goes to Cloud Logging and, if you choose, a Cloud Storage bucket. `options.logging` selects where.
- **`timeout`**: the build's time limit. The default is 10 minutes; set it higher, for example `timeout: 1800s`, for long builds.
- **`options.machineType`**: a bigger machine, such as `E2_HIGHCPU_8`, for heavy builds. It costs more per minute, so check the current pricing page.
- **Caching**: each build starts on a clean machine. Speed up Docker builds by pulling the previous image and using `--cache-from`, or keep dependency caches in Cloud Storage.

## Running as a user-specified service account

Every build runs as a service account, and every step can do whatever that account can do. In many projects the default is the Compute Engine default service account, which often holds broad roles; check which account your project uses.

Better practice is a **dedicated service account per pipeline**, with only the roles it needs: for example Artifact Registry Writer on one repository, Logs Writer and, if it deploys, the deploy roles. Set it with the `serviceAccount` field or `--service-account`. When you do, you must also set where logs go, for example `options.logging: CLOUD_LOGGING_ONLY`. The person or trigger that starts the build needs permission to act as that account (`roles/iam.serviceAccountUser`).

## Worked example

This config tests a Python app, builds an image and pushes it to Artifact Registry, tagged with the commit:

```yaml
steps:
  - id: test
    name: python:3.12-slim
    entrypoint: bash
    args: ["-c", "pip install -r requirements.txt pytest && pytest -q"]
  - id: build
    name: gcr.io/cloud-builders/docker
    args: ["build", "-t", "${_REGION}-docker.pkg.dev/$PROJECT_ID/my-repo/my-app:$SHORT_SHA", "."]
images:
  - ${_REGION}-docker.pkg.dev/$PROJECT_ID/my-repo/my-app:$SHORT_SHA
substitutions:
  _REGION: us-central1
options:
  logging: CLOUD_LOGGING_ONLY
timeout: 1200s
```

If the tests fail, `pytest` exits with a non-zero code, the step fails and the build stops before the image is built. A push trigger on `main` fills in `$SHORT_SHA`, so each image tag points back to its commit.

A matching trigger for a repository already linked through a 2nd gen connection:

```bash
gcloud builds triggers create github \
  --name=my-app-main \
  --region=us-central1 \
  --repository=projects/my-project/locations/us-central1/connections/my-conn/repositories/my-app \
  --branch-pattern='^main$' \
  --build-config=cloudbuild.yaml \
  --service-account=projects/my-project/serviceAccounts/my-app-builder@my-project.iam.gserviceaccount.com
```

## Try it

A tiny build that needs no source and pushes nothing:

1. In Cloud Shell, create a folder and a file `cloudbuild.yaml`:

```yaml
steps:
  - name: ubuntu
    args: ["echo", "Hello ${_NAME} from build $BUILD_ID"]
substitutions:
  _NAME: world
```

2. Run `gcloud builds submit --no-source --config cloudbuild.yaml --substitutions=_NAME=Asha`.
3. Read the log in the output, then open **Cloud Build > History** in the console and open the build to see the step and its duration.
4. Run it again with a substitution the config doesn't use, such as `_COLOUR=blue`, and read the error.
5. Clean up: delete the folder. Build history costs nothing to keep.

## Exam tips

- `_ANYTHING` is user-defined; `$PROJECT_ID`, `$COMMIT_SHA` and `$SHORT_SHA` are built in, and the commit ones need a trigger.
- Tests on every pull request, publishing on merge to `main`, releases on tags: match the trigger to the event in the question.
- "Least privilege for builds" means a user-specified service account per pipeline, not more roles on the default one.
- A build that must react to another system's event points to a Pub/Sub or webhook trigger.
- Slow builds point to a larger machine type or caching, not to splitting the repository.

## Key terms

- **Build config**: the `cloudbuild.yaml` file that lists a build's steps and options.
- **Builder image**: the container image a step runs in.
- **Substitution**: a variable replaced in the config before the build runs.
- **Trigger**: a rule that starts a build on an event.
- **Repository connection (2nd gen)**: a regional link from Cloud Build to a Git host.
- **User-specified service account**: the identity you choose for a build instead of the default.
