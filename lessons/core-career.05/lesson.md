# Write a project README with an architecture diagram

A reviewer opens your repository and gives it two minutes. In that time they want to know what the project is, how it fits together, how to run it and why you built it the way you did. The README is the only page they are sure to read. A good one turns a folder of code into a project they can understand and ask you about. A missing or vague one means the code may never be looked at.

## Start with one sentence

Open with one sentence a non-specialist understands. Say what the project does and for whom, without tool names.

> A small web service that lets a clinic take appointment bookings online, with automated tests, a container image and basic monitoring.

Then add the tools and details below it. A recruiter who reads only the first line should still know what you built.

## A README structure that works

| Section | What it answers |
|---|---|
| What it is and why | The one sentence, and the problem it solves |
| Architecture | A small diagram and two or three lines explaining it |
| Tools | The main tools and why each was chosen |
| How to run it | Exact commands to run it locally or in a cloud development environment |
| How the pipeline works | What runs on a pull request, what runs on a merge, where the output goes |
| Decisions and trade-offs | What you chose, what you gave up, and why |
| Costs and clean-up | What it costs to run, and how to delete everything |
| What I'd improve | Your honest next steps |

You can rename the headings, but keep the order roughly the same: purpose first, details later.

## Draw the architecture as code with Mermaid

**Mermaid** is a text format for diagrams. GitHub renders it automatically: when a Markdown file contains a fenced code block whose language is `mermaid`, GitHub shows a diagram instead of the code. Because the diagram is text, it lives in the repository, shows up in pull request diffs and is easy to update.

A flowchart starts with `flowchart LR` (left to right) or `flowchart TD` (top down). Each line defines boxes and arrows:

~~~markdown
```mermaid
flowchart LR
    user([User]) --> app[Web app container]
    app --> db[(Database)]
    ci[CI pipeline] -->|push image| reg[(Container registry)]
    mon[Monitoring] -->|scrapes metrics| app
```
~~~

How to read it:

- `user([User])` creates a box with the id `user` and the label "User". The shape comes from the brackets: `[ ]` is a rectangle, `([ ])` a rounded pill, `[( )]` a cylinder, which people often use for storage.
- `-->` draws an arrow. `-->|push image|` adds a label to the arrow.
- Reuse an id, such as `app`, to connect more arrows to the same box.
- If a label contains brackets or other special characters, put it in double quotes, for example `app["Web app (port 8000)"]`.

## Keep the diagram small

A diagram is a map, not an inventory. Show only the parts a reviewer needs to understand the system:

- **Users**: who or what sends requests.
- **Entry point**: a load balancer, gateway or simply the app's port.
- **App**: the service you built, usually as a container.
- **Data store**: a database, cache or object storage, if you have one.
- **Pipeline**: what builds and publishes the app.
- **Monitoring**: what collects metrics or logs.

Six to eight boxes is usually enough. If the diagram needs scrolling, split it or leave detail out.

## Show it running

Add proof that the project works:

- A **screenshot** or a short **GIF** of the app running, or of a dashboard. Store images in a folder such as `docs/` and link them with a relative path.
- A **status badge** for the pipeline at the top of the README. GitHub Actions offers a badge for each workflow, and it shows whether the latest run on the default branch passed.

```markdown
![CI](https://github.com/my-org/octo-app/actions/workflows/ci.yml/badge.svg)
```

Replace `my-org/octo-app` with your own account and repository, and `ci.yml` with your workflow file name.

## The decisions section is your interview script

Interviewers often read the "Decisions and trade-offs" section first, because it shows how you think. Each entry gives them a question to ask, and gives you an answer you have already prepared.

Write each decision as: **what you chose, what you considered instead, and why**. For example:

- "I used a slim, pinned base image instead of the full image, to keep the image smaller and builds repeatable. The trade-off is that some system tools are missing, so I install the one I need."
- "I run the container on a cloud development environment instead of a cloud account, so the project costs nothing to review. A real deployment is in 'What I'd improve'."

## A worked example

Here is the outline of a README for a small bookings service:

```markdown
# clinic-bookings
A small web service that lets a clinic take bookings online.

## Architecture
(Mermaid diagram: user, app container, database, pipeline, registry, monitoring)

## Tools
Python and Flask, Docker, GitHub Actions, Prometheus

## How to run it
docker build -t clinic-bookings .
docker run -p 8000:8000 clinic-bookings

## How the pipeline works
Pull requests run the tests. Merges to main build and publish the image.

## Decisions and trade-offs
## Costs and clean-up
## What I'd improve
```

Every section is short. Together they answer the reviewer's questions in about two minutes.

## Try it

1. Pick one of your repositories and open its README.
2. Write the one-sentence purpose at the top.
3. Add the section headings from the table, writing "coming soon" where you have nothing yet.
4. Add a `mermaid` flowchart with five to seven boxes, commit it and open the README on GitHub to check it renders as a diagram.
5. Write two decisions in the "what, instead of what, why" form.
6. Nothing to clean up: keep the README and update it as the project grows.

## Common mistakes

- Starting with a list of tools instead of what the project does.
- "How to run it" steps that have never been tested from a clean start.
- A diagram with every component, so nothing stands out.
- Pasting a diagram image that goes out of date, instead of a Mermaid block you can edit.
- Leaving out decisions and trade-offs, so interviewers have nothing to ask about.

## Key terms

- **README:** the Markdown file GitHub shows on a repository's main page.
- **Mermaid:** a text syntax for diagrams that GitHub renders from a `mermaid` code block.
- **Flowchart:** a Mermaid diagram type made of boxes (nodes) and arrows (edges).
- **Status badge:** an image that shows the result of the latest workflow run.
- **Trade-off:** what you gave up to gain something else.
