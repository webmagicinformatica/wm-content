# Lab: Build your answer bank for 15 common questions

**Goal:** Write a personal answer bank of 15 common technical interview questions, three on each fundamentals topic: answering technique, Linux and networking, cloud, containers and Kubernetes, and CI/CD, Git and infrastructure as code. Each answer uses the four-part shape and an example from your own projects. Then you test three answers against a timer and add the weak ones to your plan.

**Where and cost:** Your private `career-kit` repository on github.com, in the browser. Allow about 20 minutes for the file and the timed practice; you can finish the remaining answers over the next few days. It costs nothing.

## Before you start

- You need the private `career-kit` repository with the README and its **My plan** section, created when you built your skills map.
- Have your `devops-portfolio-app` repository open in another tab. Its `app.py`, `Dockerfile`, `.github/workflows/ci.yml`, `docker-compose.yml`, runbook and postmortem are the examples you will point to.
- Keep a phone or computer timer ready.

## Step 1: Create `answer-bank.md` with the 15 questions

1. Go to github.com and open your `career-kit` repository.
2. Click **Add file > Create new file**.
3. In **Name your file...**, type `answer-bank.md`.
4. Paste the template below into the editor.

```markdown
# Answer bank

Shape for every answer: **Define** (one sentence), **How it works** (two or three steps),
**Example** (from my projects), **Trade-off** (a cost, limit or alternative).
Status: ok / weak

## Answering technique
### 1. What is a load balancer?
### 2. What is a health check, and why does my app have a `/healthz` endpoint?
### 3. What is a service mesh? (practise the honest "I haven't used it" answer)

## Linux and networking
### 4. What happens when you type a web address into a browser and press Enter?
### 5. What is the difference between HTTP 502 and 503?
### 6. How do you find which process listens on a port, and read its logs?

## Cloud
### 7. A private app server must download updates and be reached only through a load balancer. How do you build it?
### 8. What is the difference between a security group and a network ACL (or an Azure NSG or Google Cloud firewall rule)?
### 9. What is least privilege, and how does an app get cloud credentials without stored keys?

## Containers and Kubernetes
### 10. What is the difference between a pod and a Deployment, and why not create pods directly?
### 11. What is the difference between a readiness probe and a liveness probe?
### 12. How do you roll out a new image version, and roll it back?

## CI/CD, Git and infrastructure as code
### 13. What is the difference between continuous delivery and continuous deployment?
### 14. What is the difference between merge and rebase, and when do you use each?
### 15. How do you keep long-lived cloud keys out of a pipeline?
```

5. Click **Commit changes...**. In the dialog, keep **Commit directly to the `main` branch** selected, set **Commit message** to `Add answer bank questions`, and click **Commit changes**.
6. The file opens in preview. You should see five `##` topic headings with three numbered questions under each.

If you prefer the terminal, open the repository in a Codespace (**Code > Codespaces > Create codespace on main**), create the file there, then run `git add answer-bank.md`, `git commit -m "Add answer bank questions"` and `git push`.

## Step 2: Write each answer in the four-part shape

1. In `answer-bank.md`, click the pencil icon (**Edit this file**).
2. Under each question, add four short lines and a status line:

```markdown
- **Define:**
- **How it works:**
- **Example:**
- **Trade-off:**
- Status: weak
```

3. Fill them in. Here is a finished answer to copy the style from:

```markdown
### 5. What is the difference between HTTP 502 and 503?
- **Define:** Both are server-side errors. 502 Bad Gateway means a proxy or load balancer
  got a bad answer, or none, from the server behind it. 503 Service Unavailable means the
  service can't take requests right now.
- **How it works:** For a 502 I check the backend first: is the app process running, is it
  listening on the right port, what do its logs say. For a 503 I check whether the service
  is overloaded, in maintenance, or has no healthy targets.
- **Example:** In devops-portfolio-app, gunicorn listens on port 8000 in the container. If I
  stopped the app container behind a proxy, the proxy would have nothing to connect to.
  `docker compose ps` and `docker compose logs` are my first checks.
- **Trade-off:** A health check on `/healthz` takes a broken backend out of rotation faster,
  but a check that is too strict can remove healthy servers and cause an outage.
- Status: ok
```

4. Rules for every answer:
   - The example must be something you really built or did. Point to a file in `devops-portfolio-app` (for example `ci.yml` for questions 13 and 15, the Dockerfile or `/healthz` for 2 and 11). If a topic isn't in your project yet, say so and describe how you would add it, as in question 3.
   - No invented numbers or experience you can't explain in a follow-up.
   - Keep each answer to what you can say in about one to two minutes.
5. Under each answer, add one line: `Follow-up:` and the next "why" question you expect, with a one-line answer.
6. Commit with the message `Write answer bank`. You can commit after each topic rather than all at once.

## Step 3: Say three answers out loud with a timer

1. Pick three answers from different topics, for example 4, 7 and 11.
2. Set a two-minute timer. Read the question aloud, then answer without looking at the file.
3. When the timer ends, stop. Note whether you finished, and which part you skipped or rambled on.
4. Edit the answer: cut words until it fits in two minutes, and move the most important sentence first.
5. Optionally, practise the same questions with a friend, or with the site's AI mock interviews if you have Premium Career. Check any AI feedback against the lessons before you change an answer.

## Step 4: Add the weak answers to your plan

1. In `answer-bank.md`, set `Status: weak` on every answer you couldn't finish in time, had to guess, or have no real example for. Set `Status: ok` on the rest. Commit the change.
2. Open `README.md` in `career-kit` and click the pencil icon.
3. Under **My plan**, add a line for each weak question, with one action and a date, for example:

```markdown
- Answer bank Q12 (rollouts): try `kubectl rollout undo` on a local cluster, then rewrite the answer - by Saturday
```

4. Commit with the message `Add weak answers to plan`.

## Check your work

- `answer-bank.md` holds all 15 questions under five topic headings.
- Every answer has the four parts (Define, How it works, Example, Trade-off), and every Example names something from your own projects.
- Each answer has a status, and every `weak` one appears as an action under **My plan** in the README.
- Three answers were timed out loud and trimmed to two minutes.

## Clean up

Nothing to clean up. Keep `answer-bank.md` in `career-kit`; you will add troubleshooting and design answers to your preparation as you go, and revisit the weak ones a week from now. If you opened a Codespace, stop it from **Code > Codespaces**.
