# Start here: what Python does in cloud, DevOps and AI work

It is Monday morning and three requests arrive. Someone needs a list of every storage bucket without an owner tag. Someone else wants last night's error logs summarised before the stand-up. A third asks why the deployment pipeline failed again. Each job is too fiddly to do by hand every week and too small for a full application. This is exactly where Python earns its place.

## Where Python shows up at work

In cloud, DevOps and AI roles, Python is rarely the whole product. It is the glue between systems:

- **Automation scripts** that clean up resources, rotate files or check certificates before they expire.
- **Command-line tools** your team runs every day, with proper options, help text and exit codes.
- **Cloud SDK scripts** that talk to AWS, Microsoft Azure and Google Cloud directly from code.
- **Serverless functions** on AWS Lambda, Azure Functions and Cloud Run functions, all of which run Python.
- **CI steps** in pipelines such as GitHub Actions that check, build and report.
- **Data wrangling**: turning JSON, YAML, CSV and log files into reports.
- **Calling AI models** to summarise, classify or extract information as part of a workflow.

## Why Python for this work

- **Readable.** Python code looks close to plain English, so a script written today can still be understood by a colleague next year.
- **A large standard library.** Files, JSON, CSV, regular expressions, HTTP, logging, command-line parsing and running other programs are all built in.
- **Official cloud SDKs.** AWS (boto3), Microsoft Azure and Google Cloud all publish and maintain Python libraries.
- **First choice for AI.** AI providers ship their Python SDKs first, and most AI examples you will meet are in Python.

Shell scripts are still great for short glue. Python takes over when the logic grows, when you handle structured data, or when errors need careful handling.

## What you will build

One small toolkit, **opsctl**, grows through the labs. It starts as a first script and ends as a tested, packaged command-line tool that:

| Stage | What opsctl gains |
|---|---|
| Language core | Parses a server inventory and prints summaries |
| Files and data | Reads a YAML config and turns logs into JSON and CSV reports |
| Robust scripts | Runs health checks with logging, config and safe commands |
| Command line | Becomes a real CLI with subcommands and an installable entry point |
| Web APIs | Calls the GitHub API with pagination, retries and data models, and checks many URLs at once |
| Cloud SDKs | Uploads to Amazon S3 against a local fake AWS, and works with one interface for three clouds |
| Testing and shipping | Gets tests, linting, type checks, a wheel, a container image and a CI pipeline |
| AI | Triages a log report with an AI model and checks the structured answer |

## The path

1. Setup: Python versions, the interpreter, projects with uv.
2. The language core: values, text and control flow.
3. Collections, functions and modules.
4. Files and data formats: JSON, YAML, CSV and logs.
5. Robust scripts: errors, logging, config and commands.
6. Command-line tools.
7. Web APIs and data.
8. Cloud SDKs for AWS, Azure and Google Cloud.
9. Testing, quality and shipping.
10. Python for AI, and a wrap-up.

## How the labs work

- You work in **your own private GitHub repository**, opened in a **GitHub Codespace**: a cloud development environment in your browser with an editor and a terminal. Nothing needs installing on your laptop.
- **uv** installs Python 3.15 and manages the project.
- **No cloud account and no card** are needed. The cloud labs use a local fake AWS and test doubles for Azure and Google Cloud. The AI lab has an offline mode, and a real API key is optional. When a lab could cost money, it says so first; in these labs the only optional cost is a few cents for one real AI call.
- Personal GitHub accounts include a monthly free allowance of Codespaces usage. Stop the Codespace when you take a break, and check GitHub's current billing page for the details.

## How to study

- Watch the lesson, then read its notes: the notes carry the full detail and the code.
- Type the code yourself rather than pasting it; you will remember it far better.
- Do the lab before the quiz, and break things on purpose to see the errors.
- Each section ends with a 10-question quiz with explained answers.

## Try it

1. Sign in to GitHub (create a free account if you don't have one).
2. Open github.com/codespaces and look at the available templates; you will create your own Codespace in the first lab.
3. Write down two repetitive tasks from your own work that a script could do. Keep the list; you will be able to build both by the end.

## Common mistakes

- Trying to learn every corner of the language before automating anything. Learn the core, then learn the rest by building.
- Copying scripts from the internet without reading them. Treat any script that touches the cloud as something that can cost money or delete data.
- Skipping the labs. The ideas only stick when you type and run the code.

## Key terms

- **Automation script**: a program that does a repetitive task for you.
- **SDK**: a software development kit; here, a library that calls a cloud or AI service from code.
- **CLI**: a command-line interface, a tool you run from a terminal.
- **GitHub Codespace**: a cloud development environment attached to a GitHub repository.
- **uv**: a fast tool that installs Python versions and manages project dependencies.
