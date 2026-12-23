# Runbooks and blameless postmortems: show how you handle incidents

"Tell me about a time something broke." Almost every cloud, DevOps and SRE interview asks it. Weak answers describe panic and luck. Strong answers sound like a process: what the alert said, which checks came first, how service was restored, and what changed so it wouldn't happen again. Two documents give you that process, and you can keep both in a repository: a **runbook** and a **blameless postmortem**.

Think of a runbook as the fire drill card on the wall, and a postmortem as the report after the fire that says how to stop the next one.

## The runbook: steps for a known failure

A runbook tells whoever is on call what to do when a specific, known problem happens. It is written in advance, when everyone is calm, so that at 3 a.m. nobody has to invent the steps.

A good runbook has six parts:

| Part | What it says |
|---|---|
| **Symptom** | What the alert or user sees, for example "health check failing" or "HTTP 502 from the load balancer" |
| **Impact** | Who is affected and how badly |
| **Checks, in order** | The cheapest and most likely checks first, each with the exact command or dashboard |
| **Fixes** | What to do for each finding, starting with the safest way to restore service |
| **Verify** | How you know it's really fixed |
| **Escalate** | Who to contact, and when, if the steps don't work |

Here is a short example for a web app that stops answering:

```markdown
# Runbook: web app not responding

## Symptom
Alert "AppDown": the health check at /healthz has failed for 2 minutes.

## Impact
All users see errors or timeouts.

## Checks (in order)
1. Is the container running? `docker ps --filter name=web`
2. Why did it stop? `docker logs --tail 50 web`
3. Did a deployment happen in the last hour? Check the pipeline history.

## Fix
- Container stopped: start it, `docker start web`.
- Crashing after a deployment: roll back to the previous image tag.

## Verify
`curl -fsS http://localhost:8000/healthz` returns ok, and the error graph drops.

## Escalate
If not restored in 15 minutes, contact the service owner.
```

Every step names a command, so the runbook can be followed by someone who didn't write it. Over time, steps that are always the same become candidates for automation.

## The blameless postmortem: learning from an incident

A postmortem (also called a post-incident review) is written after an incident is over. Its parts:

- **Summary:** two or three sentences on what happened.
- **Impact:** who was affected, how, and for how long.
- **Timeline:** times for each event, from the first sign to "fixed and verified".
- **Root cause and contributing factors:** the main technical cause and the conditions that let it happen or made it worse.
- **What went well:** things that helped, so you keep doing them.
- **Action items:** specific changes, each with an owner and a due date.

### What blameless means

Blameless means the review looks at systems and processes, not at who to blame. "Priya ran the wrong command" stops learning. "The deploy script allowed a production change with no review, and nothing warned that the command would delete data" leads to fixes. People who fear blame hide details, and hidden details are how the same incident happens again. Blameless does not mean nobody is responsible; it means the action items fix the system so the next person can't make the same mistake as easily.

### Detection and response times

The timeline shows two gaps worth improving:

- **Time to detect:** from when the problem started to when someone knew. A long gap points to missing alerts.
- **Time to restore:** from detection to service working again. A long gap points to missing runbooks, slow rollbacks or unclear ownership.

Many action items are simply "alert sooner" and "make the fix faster".

## Turning a postmortem into an interview story

A postmortem already has the shape of a good answer. Tell it in four beats:

1. **What broke:** "After a deployment, the app started failing its health checks."
2. **How you found it:** "The alert fired after two minutes; the logs showed a missing environment variable."
3. **How you fixed it:** "I rolled back to the previous image tag, then fixed the configuration."
4. **What you changed so it can't happen again:** "I added a startup check for required settings and a runbook step."

If you haven't had an incident at work yet, break something on purpose in a practice project, write the runbook and postmortem, and tell that story honestly as a practice exercise.

## Keep them next to the code

Store both in the repository, for example `docs/runbook-<failure>.md` and `docs/postmortem-<number>.md`, and link them from the README. They are versioned with the code, reviewed in pull requests, and easy to find when something breaks. For a reviewer, they show that you think about operating software, not just building it.

## Try it

1. Pick one failure you can cause safely in a practice project, such as stopping its container.
2. Write a runbook with all six parts, with a real command in every check.
3. Cause the failure, follow your runbook, and note the time of each step.
4. Write a blameless postmortem with a timeline and two action items with owners.
5. Clean up: restart anything you stopped and confirm it is healthy.

## Common mistakes

- **Runbooks without commands**, such as "check the server", which nobody can follow under pressure.
- **Blaming a person** in the postmortem instead of the process that allowed the mistake.
- **Action items with no owner or date**, so nothing changes.
- **A timeline from memory** days later instead of from alerts, logs and notes.
- **Interview stories that stop at the fix** and never say what changed afterwards.

## Key terms

- **Runbook:** step-by-step instructions for handling a known failure.
- **Postmortem:** a written review of an incident after it is resolved.
- **Blameless:** focusing on systems and processes rather than individuals.
- **Contributing factor:** a condition that allowed an incident or made it worse.
- **Time to detect / time to restore:** how long until someone knew, and how long until service worked again.
- **Action item:** a specific improvement with an owner and a due date.
