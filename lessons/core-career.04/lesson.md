# What makes a portfolio project convincing

A hiring manager has twenty applications open and a meeting in ten minutes. One resume links to a repository called `todo-app`. They click. The README is the default one line, the code matches a well-known tutorial line for line, and the history is a single commit called "initial commit". They close the tab. Another resume links to a smaller project with a clear README, a diagram, a green pipeline badge and a short list of "what I'd improve". They keep reading, and they write down two questions for the interview.

A portfolio project is a test drive. The interviewer wants to sit in the car, not read the brochure. Your job is to make that test drive quick and convincing.

## How a reviewer looks at a repository

Most reviewers spend only a few minutes on a repository before deciding whether it is worth discussing. In that time they usually look at three things, in this order:

1. **The README.** What is it, why does it exist, how does it work, how do I run it? If the README does not answer these, many reviewers stop here.
2. **The structure.** Folders and files that make sense: application code, tests, a pipeline file, infrastructure code, documentation.
3. **The commit history.** Steady work over days or weeks, with clear messages, tells a different story from one large upload.

They are not trying to read every line. They are looking for signs that you built it, understood it, and could explain it.

## Signals that convince

| Signal | What it tells the reviewer |
|---|---|
| A real problem, stated in one sentence | You built it for a reason, not only to follow steps |
| Your own decisions, written down | You understand the trade-offs, not only the commands |
| A clear README with a diagram | You can communicate, which matters in every team |
| Automation (CI/CD) with a status badge | You know how changes are tested and shipped |
| Infrastructure as code | Your environments are repeatable and reviewable |
| Tests | You care whether it works after the next change |
| Monitoring or health checks | You think about running it, not only building it |
| Cost and clean-up notes | You know that real systems cost money and can be removed |

You do not need every signal in every project. Two or three done well are worth more than eight done badly.

## Tutorial copies are easy to spot

Reviewers have seen the popular tutorials many times. A project with the tutorial's exact app name, folder layout and sample data is recognised quickly, and it says little about you.

Following a tutorial is a fine way to learn. To turn it into evidence, make it yours:

- **Change the app.** Use a different domain, data or purpose that you care about.
- **Add a feature** the tutorial did not have, such as a health check endpoint, a test or a second environment.
- **Explain why** you chose each tool. "I used GitHub Actions because the code already lives on GitHub and public repositories get free use of GitHub-hosted runners" is a decision. "The tutorial used it" is not.

## Small and finished beats large and broken

A large, ambitious project that does not run hurts more than it helps. The reviewer tries the "how to run it" steps, they fail, and the conversation is now about what is broken.

A small project that works, with a good README, wins. Aim for something you can finish, then improve it in visible steps. Each improvement becomes a commit, a line in the README and a possible interview story.

## Commit history tells a story

Your commit history shows how you work. Compare:

```text
a1b2c3d initial commit
```

with:

```text
9f8e7d6 Add health check endpoint and test
5c4b3a2 Run tests in the pipeline on pull requests
2e1d0c9 Pin base image version in Dockerfile
7a6b5c4 Document costs and clean-up in README
```

The second history shows steady work, small changes and clear thinking. Write messages that say what changed and, when it is not obvious, why. Avoid one giant upload at the end.

## Every project should give you stories

In an interview, a project is most useful as a source of stories. Before you call a project finished, check that it gives you two or three of these:

- **A decision.** "I chose a slim base image and pinned its version because ..."
- **A problem you fixed.** "The pipeline failed because the test could not find the app module. I found it by reading the first error in the log, and fixed the import path."
- **What you would improve.** "Next I would add a staging environment and a rollback step."

Write these in the README, in a "Decisions" section and a "What I'd improve" section. Interviewers often read those sections first and ask about them.

## A worked example

Meera has two projects. The first is a copy of a popular course project with the default README. The second is a small web service she built herself: it has a README with a one-sentence purpose, a diagram, a pipeline that runs tests and builds a container image, a `docs/` folder with a short runbook, and a "What I'd improve" list. Its history has thirty small commits over three weeks.

She pins the second project on her profile, links it from her resume, and archives the first. In interviews, the second project gives her three stories: why she pinned the image version, how she fixed a failing pipeline, and how she would add a staging environment.

## Try it

1. Open one of your own repositories in a private browser window, as a stranger would see it.
2. Set a timer for three minutes and review it like a hiring manager: README, structure, commit history.
3. Score it against the signals table and mark which two or three signals are missing.
4. Write one sentence for each of: a decision you made, a problem you fixed, and what you would improve.
5. Add those sentences to the README and commit with a clear message. Nothing needs cleaning up.

## Common mistakes

- Linking a tutorial copy with no changes and no explanation of choices.
- A README that only says the project name, or no README at all.
- A large project that fails at the "how to run it" step.
- One giant commit, or messages like "update" and "fix".
- Building features you cannot explain when the interviewer asks why.

## Key terms

- **Portfolio project:** a project you show to employers as evidence of your skills.
- **README:** the file a repository shows on its main page, explaining what the project is and how to use it.
- **Commit history:** the list of saved changes in a repository, with their messages and dates.
- **Status badge:** a small image in a README that shows whether the latest pipeline run passed.
- **Trade-off:** what you gave up to get something else, such as simplicity in exchange for flexibility.
