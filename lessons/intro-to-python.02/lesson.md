# Wrap-up: your Python toolkit and where to go next

Open your `py-lab` Codespace and type `opsctl --help`. A few weeks ago that repository held one small package that printed a greeting. Now it holds a tested, packaged command-line tool that reads config, calls web APIs and three clouds, and asks an AI model for help, with a pipeline that checks every change. You have built a good toolbox; the next jobs decide which tools you sharpen.

## What opsctl can do now

| Command | What it does | Skills behind it |
|---|---|---|
| `opsctl inventory` | Parses the server inventory, counts by region and state, prints a table or JSON | Strings, collections, functions, modules |
| `opsctl logs` | Counts log entries by level and service from a YAML config (`python -m opsctl.logs` writes the JSON and CSV reports) | pathlib, regular expressions, JSON, YAML, CSV |
| `opsctl health` | Checks disk and required commands, logs, exits with a clear code | Exceptions, logging, environment config, subprocess |
| `opsctl repos ORG` | Lists an organisation's repositories from the GitHub API | httpx, pagination, retries, Pydantic |
| `opsctl check-urls FILE` | Checks many URLs at once | asyncio, a Semaphore |
| `opsctl upload FILE --provider aws` | Uploads to Amazon S3, Azure Blob Storage or Cloud Storage | boto3, Azure and Google Cloud SDKs, one interface |
| `opsctl triage REPORT` | Asks an AI model for a structured triage, with an offline mode | Model APIs, structured output, validation |

Around the commands: pytest tests with fixtures and fakes, Ruff and mypy in pre-commit, a wheel built with `uv build`, a container image that runs as a non-root user, and a GitHub Actions workflow that tests three Python versions.

## A checklist for any new automation script

Use this before you call a script "done", whatever it automates:

- [ ] **Config and secrets**: settings from config files and environment variables; no secrets in code or Git.
- [ ] **Logging**: levels, to standard error; nothing secret in the logs.
- [ ] **Errors and exit codes**: expected failures give one clear message and a non-zero exit code.
- [ ] **Timeouts and retries**: every network call has a timeout; only temporary failures are retried, with backoff.
- [ ] **Tests**: unit tests with fakes, no network needed; a few marked integration tests if required.
- [ ] **Lint and types**: Ruff and a type checker pass, locally and in CI.
- [ ] **Packaging**: a `pyproject.toml` with a command entry point, a lockfile, a version number.

## Turn it into a portfolio project

Your repository is evidence of real skills. To make it easy for someone else to see:

1. Write a **README**: what opsctl does, how to install it (`uv tool install git+https://github.com/<you>/py-lab`), and one example per command.
2. Add **screenshots** or short terminal recordings of `opsctl --help`, a health check failing cleanly, and a triage table.
3. Add the **CI badge** from your GitHub Actions workflow to the top of the README, so a green build is the first thing people see.
4. Make the repository public only after checking that the history contains no keys or `.env` files. GitHub secret scanning helps, but look yourself too.
5. Write a short "What I learned" section: the design choices, such as the storage interface or the AI fallback, are what interviewers ask about.

## Where to go next

Pick the path that matches your goal. Each builds directly on what you did here.

| Goal | Next steps | How Python helps there |
|---|---|---|
| **Cloud** | An associate-level course for AWS, Microsoft Azure or Google Cloud | Scripts with boto3 and the Azure and Google Cloud SDKs; keyless identities |
| **DevOps** | CI/CD (for example *CI/CD with GitHub Actions*), Docker and Kubernetes (*Kubernetes: Zero to Pro*), and infrastructure as code with Terraform | Pipelines, container images, tools that glue systems together |
| **AI** | Running AI in production (*LLMOps: Running AI in Production*), AI coding assistants, generative AI on the clouds | Model APIs, structured output, evaluation sets, cost control |

You don't have to choose only one. Many roles combine cloud, DevOps and AI work, and Python is the glue language across all three.

## Keep current

- Python releases a new version every **October**. Read the **What's New** page for each release; it lists the changes worth knowing in plain language.
- Watch the changelogs of your main tools (uv, pytest, Ruff, the cloud and AI SDKs). Dependabot or a monthly `uv lock --upgrade` in its own pull request keeps dependencies fresh, and CI tells you if anything broke.
- Retire versions that reach end of life, as 3.10 did in October 2026.

## Try it

1. Run `opsctl --help` and each subcommand once, with `--fake` for triage.
2. Copy the checklist above into your README and tick what your project already does.
3. Add the CI badge and one screenshot to your README, then commit and push.
4. Pick your next course from the table and write it in your README as "Next".
5. Clean up: stop your Codespace when you finish; your files stay in it, and everything you need is in your repository.

## Common mistakes

- Making the repository public before checking its history for secrets.
- A README that lists technologies but never shows the tool working.
- Letting the project rot: an unmaintained lockfile and a red CI badge tell a story too.
- Trying to learn every next topic at once instead of following one goal.

## Key terms

- **Portfolio project**: a public repository that shows what you can build, with a README and evidence that it works.
- **CI badge**: a small image in a README showing the latest status of a workflow.
- **What's New**: the official page describing the changes in each Python release.
- **Checklist**: a short list of qualities every automation script should have before it is called done.
