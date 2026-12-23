# A method for troubleshooting questions: clarify, isolate, fix, prevent

An interviewer leans back and says: "Users say the website is broken. What do you do?" You have no logs and no dashboard, only a whiteboard and a few minutes. There is no single right answer they are waiting for. They want to watch you think.

Troubleshooting questions are common in cloud, DevOps and SRE interviews because they show how you behave under pressure. A real incident is messy. The interviewer wants to see whether you stay calm, work in a sensible order and explain what you are doing. A candidate who says "I'd restart the server" in the first ten seconds sounds risky. A candidate who asks questions, checks things in order and names the tools sounds like someone they would trust on call.

A simple four-step method covers almost any scenario: **clarify, isolate, fix, prevent**. It works like a visit to a doctor. The doctor asks about your symptoms, runs the cheapest tests first, treats you, and then tells you how to stay healthy.

## Step 1: Clarify

Before you touch anything, ask questions. Each answer narrows the problem.

- **What is broken?** The whole site, one page, one feature, or is it only slow?
- **For whom?** All users, or only users in one region, on one browser, on the mobile app or behind one customer's network?
- **Since when?** "Since 2:15 this afternoon" is much easier to chase than "for a while".
- **What changed?** A deployment, a configuration change, a certificate renewal, a traffic spike or a change at a provider. Many real incidents start with a change.

In an interview, the interviewer plays the role of the team and answers these questions. Ask them out loud. If they say "you decide", state an assumption and move on: "I'll assume all users are affected and it started after this morning's release."

## Step 2: Isolate

Now follow the path a request takes, one layer at a time:

| Layer | Question to answer | Example check |
|---|---|---|
| DNS | Does the name resolve to the right address? | `dig +short www.example.com` |
| Network | Can you reach the address and port? | `curl -v https://www.example.com/` |
| Load balancer | Does it report healthy targets? | the load balancer's target health page |
| App | Is the process running, listening and logging errors? | `ss -tlnp`, the app's logs |
| Database | Are connections failing or queries slow? | database metrics, slow query log |

Two rules make this step work:

- **Cheapest checks first.** Looking at a dashboard or running `curl` takes seconds. Reading code or rebuilding a server takes much longer. Start with what is fast and tells you the most.
- **Each check clears a layer or points at it.** If DNS returns the right address, DNS is cleared and you move on. If the load balancer shows every target as unhealthy, you have found where to dig.

You can work from the user towards the database, or start in the middle when the clues point there. What matters is that you can say why you are checking each layer.

## Step 3: Fix safely

Many candidates miss this point: **mitigate first, then find the root cause.**

Mitigation means stopping the pain for users quickly, even before you fully understand the problem:

- **Roll back** the deployment or configuration change.
- **Scale out** when the system is overloaded.
- **Fail over** to a healthy zone, region or database replica.

Once users are recovered, you have time to find the **root cause** properly: read the logs, compare what changed, reproduce the bug in a test environment and fix it for good. Saying "I'd debug the new code while the site is down" tells the interviewer that users would wait while you investigate.

## Step 4: Prevent

Finish by saying how you would stop it happening again, or catch it sooner:

- **Monitoring and alerts** that would have fired earlier, ideally before users noticed.
- **Tests** in the pipeline that would have caught the bad change.
- A **runbook**, so the next person on call can fix it quickly.
- A blameless **postmortem** that records the timeline, the cause and the action items.

Ending with prevention shows ownership. You don't only put out fires; you make the system safer.

## Worked example

Question: "The checkout page returns errors for everyone. What do you do?"

A strong answer, said out loud:

1. **Clarify:** "Is it all users or some? Is it only checkout? When did it start, and did anything change?" The interviewer says: all users, only checkout, since a deployment at 2 pm.
2. **Isolate:** "The rest of the site works, so DNS and the load balancer are probably fine. I'd confirm with `curl -v` on the checkout URL to see the status code, then look at the app's error logs since 2 pm, for example with `journalctl -u shop-app --since 14:00`, and check the error-rate dashboard."
3. **Fix:** "Because it started with the deployment, I'd roll back to the previous version first and confirm the error rate drops. Then I'd compare the two versions and reproduce the error in staging."
4. **Prevent:** "I'd add a test for that checkout path, an alert on the checkout error rate, and write a short postmortem."

Notice that every step names a command or a dashboard. That shows you have done this before, not just read about it.

## Try it

1. Write this question at the top of a page: "Users say the site is slow."
2. Under **Clarify**, write four questions you would ask.
3. Under **Isolate**, list the layers from the user to the database, with one command or dashboard for each.
4. Under **Fix**, write one mitigation and one root-cause step.
5. Under **Prevent**, write two actions.
6. Set a timer for three minutes and say the whole answer out loud.

## Common mistakes

- Jumping straight to a fix ("restart it") without asking a single question.
- Checking layers at random instead of following the request path.
- Debugging the root cause while users stay down, instead of mitigating first.
- Describing checks vaguely ("I'd look at the logs") without naming which logs or which command.
- Stopping at the fix and never mentioning prevention.

## Key terms

- **Mitigation:** a quick action that restores service, such as a rollback or failover, before the cause is fully known.
- **Root cause:** the underlying reason the failure happened.
- **Request path:** the chain of systems a request passes through, from the user to the data.
- **Failover:** moving traffic to a healthy standby system.
- **Runbook:** step-by-step instructions for handling a known problem.
- **Postmortem:** a written review of an incident that focuses on causes and improvements, not blame.
