# Project brief: a small web app, a container and a pipeline

An interviewer looks at your resume and asks: "Tell me about a pipeline you built." If your answer is "I followed a tutorial once", the conversation ends quickly. If you can open a repository and walk through the code, the container, the pipeline and the release, the conversation becomes a real technical discussion, and you lead it.

This project gives you that repository. It is small on purpose. Every part is something hiring managers ask about, and every part runs on GitHub's free allowances for personal accounts.

## What you will build

The project lives in your public `devops-portfolio-app` repository. It has four parts.

| Part | What it is | Files |
|---|---|---|
| The app | A tiny Python Flask web service with a home page and a health endpoint | `app.py`, `requirements.txt`, `test_app.py` |
| The container | A Dockerfile that packages the app, run in a GitHub Codespace | `Dockerfile`, `.dockerignore` |
| The pipeline | GitHub Actions that tests the code, builds the image and publishes it | `.github/workflows/ci.yml` |
| The release | A version tag, a release note and a status badge | tag `v1.0.0`, `README.md` |

### The app

Flask is a small Python web framework. The app has two routes: `/` returns a short JSON message, and `/healthz` returns `{"status": "ok"}`. A health endpoint is a URL that monitoring tools and orchestrators call to ask "are you alive?". The file `test_app.py` holds unit tests that pytest runs. A unit test checks one small piece of code in isolation.

```python
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify(message="Hello from devops-portfolio-app")


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")
```

### The container

A Dockerfile is the recipe for a container image. Yours starts from a slim Python base image, installs the dependencies, copies the code, runs as a non-root user and starts the app with gunicorn, a production web server. The container listens on port 8000. You build and run it inside a GitHub Codespace, a cloud development machine in your browser that already has Docker and Python.

### The pipeline

GitHub Actions runs a workflow file on events in your repository. On every pull request it runs the tests. On pushes to `main` and on version tags it also builds the image and pushes it to GitHub Container Registry (GHCR). The image is called `ghcr.io/<your-username>/devops-portfolio-app`, and registry names must be lowercase. The workflow logs in with the built-in `GITHUB_TOKEN`, so you never store a password.

### The release

When the project works, you push the tag `v1.0.0`. The pipeline publishes an image with that tag, you write a short release note, and you add a status badge to the top of the README that shows whether the latest run passed.

## The interview questions each part prepares you for

Every file is a set of answers you can give from experience.

- **Dockerfile choices:** why a pinned slim base image, why copy the requirements first, why a non-root user, why gunicorn and not the Flask development server.
- **Pipeline stages:** why the tests run before the build, what triggers each job, what you would add for a deployment.
- **Secrets in pipelines:** how the workflow logs in to the registry without a stored password, and how you keep secrets out of logs.
- **Tagging and rollbacks:** why each image carries the commit SHA, and how a version tag lets you roll back to a known image.

Write down each question as you build. They become your answer bank later.

## Cost and time

Everything here uses free allowances for personal accounts: public repositories, GitHub Actions on public repositories, GHCR for public packages and a monthly allowance of Codespaces hours. Allowances change, so check your Codespaces usage under **Settings > Billing and licensing** and the current GitHub documentation.

Codespaces stop after a period of inactivity, but stop yours yourself when you finish: on github.com go to **Code > Codespaces**, open the **...** menu next to your codespace and choose **Stop codespace**. Plan each part as an evening's work.

## Try it

1. Open your `devops-portfolio-app` repository on github.com and read its README and Mermaid diagram.
2. In the README, under "How it works", list the four parts from the table above with the file names you will add.
3. Add a heading "Questions this project answers" and write the four interview topics as bullets.
4. Commit the change on `main`.
5. Nothing else to clean up yet: you build the app in this repository next.

## Common mistakes

- **Making it bigger than you can finish.** A small app with a working pipeline beats a large app with a broken one.
- **Copying the files without understanding them.** Every line is a possible interview question; if you can't explain it, change it or learn it.
- **Leaving the codespace running.** It uses your free hours; stop it when you finish.
- **Using uppercase letters in the image name.** GHCR image names must be lowercase, even if your username has capitals.
- **Putting a personal access token in the workflow.** The built-in `GITHUB_TOKEN` is enough for publishing to GHCR from the same repository.

## Key terms

- **Flask:** a small Python web framework.
- **Health endpoint:** a URL such as `/healthz` that reports whether the app is alive.
- **Container image:** a packaged app with everything it needs to run.
- **GitHub Codespace:** a cloud development environment that opens in your browser.
- **GitHub Actions:** GitHub's automation service that runs workflows on repository events.
- **GHCR:** GitHub Container Registry, where your images are stored.
- **Release:** a named, tagged version of your project with notes.
