# Investigating with Gemini Cloud Assist

An alert fires at 02:10: the error rate of an order service has jumped. You could open the Logs Explorer, Metrics Explorer, the deployment history and the service's configuration one by one. Or you can start an **investigation** with **Gemini Cloud Assist**, which gathers evidence from those places at once and suggests likely causes for you to check.

Gemini Cloud Assist is Google Cloud's AI assistant in the console. Its investigations feature is built for troubleshooting. Features, menus and supported products change quickly, so check the current documentation for exact console paths and availability in your project.

## Starting an investigation

You can start one from the place where you noticed the problem:

- From an **alerting incident** in Cloud Monitoring.
- From a **log entry** in the Logs Explorer, for example an error you want explained in context.
- From an **error** shown for a service, or from the Cloud Assist panel by describing the issue in your own words.

Give it a clear description: what is wrong, which service or resource, and since when. "Order service returns 500 errors since about 02:05 in us-central1" is far better than "site broken". The investigation is saved, so you and your team can come back to it and share it.

## What it looks at

An investigation collects signals related to the resources involved:

- **Logs**: error entries and patterns around the start time.
- **Metrics**: error rates, latency and resource usage before and after the change.
- **Recent changes**: deployments, configuration edits and IAM changes, which Cloud Audit Logs record.
- **Configuration**: the current settings of the resources, such as a Cloud Run revision's environment variables or a cluster's node pools.
- Where available, **traces** and other telemetry for the affected service.

It then writes **observations** (facts it found) and **hypotheses** (possible causes), each with links to the evidence, and often a suggested next step or fix.

## Reading the hypotheses

Treat each hypothesis as a claim to test, not as the answer:

1. **Open the evidence links.** Does the log entry or chart really show what the hypothesis says?
2. **Check the timing.** Did the suspected change happen before the problem started? A cause can't come after its effect.
3. **Look for a mechanism.** Can you explain how the change would produce this exact symptom?
4. **Test it safely.** Roll back the suspected change, or compare with a healthy region or revision, and watch whether the symptom goes away.
5. **Record what you confirmed** in the incident notes, and what you ruled out.

If no hypothesis fits, add detail to the description or widen the time range, and run it again. You still own the conclusion.

## AI interpretation and its limits

AI help is good at reading many signals quickly, spotting a deploy that lines up with a spike, explaining an unfamiliar error message and summarising a long trace. It has limits:

- It only sees the **data that exists**. Excluded or sampled-out logs, missing metrics and changes made outside Google Cloud are invisible to it.
- **Correlation is not cause.** Two things that happened at the same time may be unrelated.
- It can be **wrong or out of date**, and it doesn't know your business context.
- It should not make **changes on its own** in production; you review and apply any fix.

## Permissions and data it can see

An investigation works with the **permissions of the user** who runs it: it can only read logs, metrics and configuration that you can read. If you lack access to a project's logs, the investigation can't use them either. Gemini Cloud Assist must be enabled for the project, and users need the roles that allow them to use it and to create investigations; check the current documentation for the exact role names. Review your organization's policies for AI features before turning it on, and grant access the same way you grant any other operational tool: least privilege.

## Worked example

The 02:10 alert leads to an investigation with three hypotheses:

| Hypothesis | Evidence | Result |
|---|---|---|
| Database connection limit reached | Connection metric near its limit | Ruled out: the limit was reached after the errors began |
| Upstream payment provider slow | Latency on outbound calls | Ruled out: latency normal |
| New revision deployed at 02:04 lacks an environment variable | Audit log of the deploy; error logs naming the variable | Confirmed |

The on-call engineer routes traffic back to the previous revision, the error rate drops within minutes, and the fix goes into the next release.

## Try it

1. In the console, open the Gemini Cloud Assist panel in a project where it is available.
2. Open **Logging > Logs Explorer**, pick a warning or error entry and look for the option to explain or investigate it.
3. Read the hypotheses and open each evidence link.
4. Clean up: delete the investigation if you created one and don't need it.

## Exam tips

- To find likely causes across logs, metrics and recent changes quickly, an investigation is the AI-assisted answer.
- Always confirm a hypothesis against evidence before acting; the safe first action is usually mitigation, such as a rollback.
- An investigation sees only what the user's IAM permissions allow.
- AI can't see logs that were excluded, sampled out or never collected.

## Key terms

- **Gemini Cloud Assist**: the AI assistant in the Google Cloud console.
- **Investigation**: a saved troubleshooting session that gathers signals and proposes causes.
- **Observation**: a fact the investigation found.
- **Hypothesis**: a possible cause with links to its evidence.
