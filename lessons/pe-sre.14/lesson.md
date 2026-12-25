# Mitigate first: rollback, feature flags, traffic shifting and runbooks that work at 3 a.m.

Checkout errors jumped at 13:52. By 14:20 three engineers are deep in a stack trace, sure they are close to the root cause. Meanwhile one in five customers still can't pay. A deploy went out at 13:50, and rolling it back would have taken two minutes. The first job in an incident is to stop the user impact. Understanding comes later.

## Mitigate before you understand

**Mitigation** stops or reduces the harm to users. **Resolution** removes the underlying cause. They are different steps, and during an incident mitigation comes first. A rollback that restores service in two minutes is worth more than a perfect diagnosis in an hour. You can still investigate afterwards: the logs, metrics and traces will still be there.

## The usual levers

| Lever | When it fits |
|---|---|
| **Roll back** the last change | The problem started right after a deploy or configuration change |
| **Turn off a feature flag** | The problem is in a feature that sits behind a flag |
| **Shift traffic** away from a bad zone, region or version | Only one location or one canary is unhealthy |
| **Add capacity** | Overload: latency and saturation rise with traffic |
| **Restart** a stuck component | A process is hung, and you've captured what you need first |
| **Fail over** to a replica or a second region | A primary database or a region is down |

## "What changed?" comes first

Most incidents follow a change: a deploy, a configuration edit, a flag flip, an infrastructure change, a certificate renewal, or a change at a dependency. So the first triage question is **what changed in the last hour?** A change log, deploy annotations on dashboards and the incident tool's recent-changes view answer it fast.

With **GitOps**, every change to the cluster is a commit, so rolling back is a `git revert` that the GitOps controller applies. On Kubernetes without GitOps, `kubectl rollout undo deployment/<name>` returns a Deployment to its previous version.

## Roll forward only when you must

**Rolling forward** means fixing the problem with a new change instead of reverting. Choose it only when a rollback is impossible or riskier, for example after a database migration that the old version can't read, or when the fix is tiny and well understood. Design changes so rollback stays possible: expand-and-contract database migrations, flags for risky features, and keeping the previous version deployable.

## Runbooks

A **runbook** tells the on-call person what to do for a specific alert. Good runbooks:

- are **linked from the alert itself**, so nobody searches a wiki at 3 a.m.;
- describe the **symptoms** and what the alert means for users;
- list **checks** to run, with exact commands or dashboard links;
- list **safe mitigations** in order, with how to confirm each worked;
- say **when and how to escalate**;
- live **next to the code** in the service's repository, and are reviewed like code;
- are **tested**, for example in game days, and updated after every incident that used them.

A short example:

```markdown
## CheckoutHighErrorRate
Meaning: checkout is burning its error budget fast; customers can't pay.
1. Check recent changes: deploy dashboard, `kubectl rollout history deploy/checkout -n shop`
2. If a deploy in the last hour: `kubectl rollout undo deploy/checkout -n shop`, then watch the error SLI for 5 minutes
3. If errors come from the payments provider: enable the `pay-later` fallback flag
4. Still failing after 15 minutes: page the payments team lead
```

## Playbooks and automation

**Playbooks** cover common scenarios that cut across services: a dependency is down, a bad deploy, a full disk, an expiring certificate, a cloud region problem. When a step is always the same, automate it, for example a chat command that rolls back the last deploy with an audit log.

## When is it resolved?

Declare an incident **resolved** when the user impact is gone and has stayed gone for a while, monitoring is watching for a return, and follow-up work (the postmortem, any temporary fix to undo) is captured as tickets.

## Try it

1. Pick one alert you own and write its runbook with the six parts above.
2. Check you can roll back the service in under five minutes, and write down the exact command.
3. List which features have flags you could turn off during an incident.

## Common mistakes

- Hunting for the root cause while users are still affected.
- Rolling forward by habit when a rollback was available.
- Runbooks in a wiki nobody can find, last updated two years ago.
- Declaring resolved the moment graphs look better, then reopening an hour later.

## Key terms

- **Mitigation**: action that stops or reduces user impact.
- **Rollback**: returning to the previous working version or configuration.
- **Roll forward**: fixing the problem with a new change.
- **Runbook**: steps for responding to a specific alert.
- **Playbook**: steps for a common scenario that spans services.
