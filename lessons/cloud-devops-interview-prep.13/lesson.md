# Releases, badges and a demo: make the project easy to review

A hiring manager opens your repository between two meetings. They have perhaps two minutes. Can they tell, without reading any code, that the project works, that it is finished and what it does? A release, a status badge and a screenshot answer those questions at a glance. Then, in the interview, a two-minute pitch does the same job out loud.

## Version tags and release notes

A **version tag** is a Git tag that names a point in your history, such as `v1.0.0`. Most projects follow **semantic versioning**: `MAJOR.MINOR.PATCH`.

| Part | Increase it when | Example |
|---|---|---|
| MAJOR | you make a change that breaks how people use it | `v1.0.0` to `v2.0.0` |
| MINOR | you add a feature that doesn't break anything | `v1.0.0` to `v1.1.0` |
| PATCH | you fix a bug | `v1.0.0` to `v1.0.1` |

`v1.0.0` says "the first version I consider complete". Push the tag from your Codespace:

```bash
git tag -a v1.0.0 -m "First release"
git push origin v1.0.0
```

Your pipeline runs on tags that start with `v`, so it publishes `ghcr.io/<your-username>/devops-portfolio-app:v1.0.0` (all lowercase) alongside the image tagged with the commit SHA.

A **GitHub release** wraps the tag with a title and notes. Go to the repository's **Releases** page, choose **Draft a new release**, pick the tag `v1.0.0`, and write a short note. A good release note says:

- **What it is** in one sentence.
- **What's included:** the app, the Dockerfile, the pipeline.
- **How to run it:** the exact `docker run` command with the image tag.
- **Known limits:** what it doesn't do yet.

GitHub can also draft notes from merged pull requests with **Generate release notes**; edit them so they read well.

## A status badge at the top of the README

A **status badge** is a small image that shows whether the latest workflow run on a branch passed or failed. Put it on the first lines of the README, under the title:

```markdown
[![ci](https://github.com/<your-username>/devops-portfolio-app/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/<your-username>/devops-portfolio-app/actions/workflows/ci.yml)
```

You can also copy it from the **Actions** tab: open the **ci** workflow, open the **...** menu and choose **Create status badge**. A green badge tells a reviewer the pipeline works today, not just once. A red badge left for weeks tells them the opposite, so fix failures quickly.

Next to the badge, add a line such as "Latest release: [v1.0.0](link to the release)".

## A screenshot or short GIF

Reviewers trust what they can see. Add one or two images to a `docs/` folder and show them in the README:

- the app answering in a browser or `curl` showing `/healthz`
- the Actions run graph with both jobs green
- later, the monitoring dashboard

A short GIF of a pull request turning green works well too. Keep images small, and never capture tokens, email addresses or other personal data.

## Update the README and link the project everywhere

Before you call it finished:

- Replace every "Coming soon" with what is now built, for example in "How to run it" and "How the pipeline works".
- Update **What I'd improve**: for example, a deployment stage, image scanning, or signed images. This section shows judgement and gives the interviewer good questions to ask.
- Link the repository from your portfolio site, your GitHub profile README and the projects section of your resume, with a one-line description and the tools used.

## The two-minute project pitch

"Tell me about a project" is a standard interview question. Answer in four parts and keep to about two minutes:

1. **Problem (about 20 seconds):** what you wanted to show or solve. "I wanted to show I can take a small app from code to a published, tested container."
2. **Design (about 40 seconds):** the main parts and why. "Flask app, slim Docker image as a non-root user, GitHub Actions that tests on pull requests and publishes to GitHub Container Registry with the built-in token."
3. **One challenge (about 40 seconds):** a real problem and how you solved it. Use a challenge you really hit; for example: "The first push failed with permission denied; I learned the job needs `packages: write`."
4. **Result (about 20 seconds):** what exists now and what you'd do next. "Version 1.0.0 is published and anyone can run it with one command. Next I'd add a deployment stage."

Practise it out loud with a timer. Then stop and let the interviewer choose what to dig into.

## Try it

1. Push the `v1.0.0` tag and watch the pipeline publish the versioned image.
2. Create the release with a four-part note.
3. Add the badge and a release link to the top of the README, and one screenshot in `docs/`.
4. Say your two-minute pitch out loud and time it.
5. Clean up: stop the codespace. Keep the tag, the release and the image.

## Common mistakes

- **A release with an empty note**, so a reviewer can't tell what it contains or how to run it.
- **Leaving a red badge** on the README for weeks.
- **Screenshots that show secrets** or personal details.
- **A pitch that lists tools** without the problem, a challenge or a result.
- **Talking for ten minutes** instead of two and leaving no room for questions.

## Key terms

- **Semantic versioning:** a `MAJOR.MINOR.PATCH` numbering scheme for releases.
- **Version tag:** a Git tag such as `v1.0.0` that names a release point.
- **GitHub release:** a page that wraps a tag with notes and files.
- **Status badge:** an image showing whether the latest workflow run passed.
- **Project pitch:** a short spoken summary of a project: problem, design, challenge and result.
