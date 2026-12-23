# Mitigating incidents: drain traffic, add capacity or roll back

It is 14:02. A burn-rate alert fires: one in five checkout requests is failing. A release went out at 13:55. You could open the code, read the logs and find the bug. Or you could put the previous version back first and have users paying again within minutes. Site reliability engineering (SRE) is clear about the order: **mitigate first, investigate second**.

## Mitigate first

Mitigation reduces the impact on users without needing to know the root cause. Investigation finds the cause, and it can take hours. Every minute spent investigating while users fail is error budget burned.

Ask one question first: **what changed?** A recent release, a configuration change, a traffic spike or a failed dependency each points to a different mitigation:

| Likely cause | Mitigation |
|---|---|
| A recent release or config change | Roll back |
| One zone, region or backend is unhealthy | Drain traffic away from it |
| Traffic is higher than capacity | Add capacity |
| A new feature misbehaves | Turn its feature flag off |

### Incident roles

For anything bigger than a quick fix, split the work so one person is not doing everything:

- **Incident commander (IC)**: owns the incident, decides, and assigns the other roles. The IC coordinates rather than typing commands.
- **Operations lead**: the only person (or small group) changing production, so changes don't collide.
- **Communications lead**: updates stakeholders and users on a regular schedule, so engineers are not interrupted.

Keep a running log of what was seen and done, with times. It becomes the timeline of the postmortem.

## Drain and redirect traffic

Draining sends users away from the broken part of the system to a healthy part.

- **Load balancer backends**: on a backend service, set a backend's **capacity scaler** to 0 to stop sending it new requests, or remove the unhealthy instance group:

  ```bash
  gcloud compute backend-services update-backend web-backend \
    --global \
    --instance-group web-mig-us-east1 \
    --instance-group-region us-east1 \
    --capacity-scaler 0
  ```

- **Failover regions**: a global external Application Load Balancer already sends traffic to healthy backends in other regions when health checks fail. Make sure the other regions have the capacity to take the extra load.
- **DNS**: Cloud DNS routing policies with health checks can fail over between endpoints, but clients cache DNS answers, so it is slower.
- **Cloud Run**: move traffic between revisions with `gcloud run services update-traffic`.

## Add capacity

When the cause is load, give the service more room:

- **Cloud Run**: raise maximum instances (`gcloud run services update web --region us-central1 --max-instances 50`).
- **Managed instance groups**: raise the autoscaler maximum, or resize the group.
- **GKE**: raise HPA `maxReplicas`, or resize a node pool:

  ```bash
  gcloud container clusters resize prod-cluster \
    --node-pool default-pool --num-nodes 6 --region us-central1
  ```

- **Quota**: if scaling stops at a quota, request an increase. It can take time, so this is often combined with shedding load.

Check the dependencies first: more instances can overload a database that is already struggling.

## Roll back

Rolling back to the last known good version is the fastest fix for a bad release.

- **Cloud Run**: send all traffic to the previous revision:

  ```bash
  gcloud run services update-traffic web --region us-central1 \
    --to-revisions web-00041-abc=100
  ```

- **Cloud Deploy**: roll a target back to its previous successful release:

  ```bash
  gcloud deploy targets rollback prod \
    --delivery-pipeline web-pipeline --region us-central1
  ```

- **Feature flags**: turn the flag off. No deployment is needed, which makes this the fastest rollback when the code was shipped dark behind a flag.
- **GKE**: `kubectl rollout undo deployment/web` returns a Deployment to its previous revision.

### Database changes

Code rolls back easily; data does not. If a release changed the database schema, the old code may not work with the new schema. Plan for this before it happens: make schema changes **backward compatible** (add new columns first, remove old ones only in a later release, sometimes called expand and contract), so any recent version of the code can run against the current schema. Never "roll back" by restoring a backup during an incident without understanding what data would be lost.

## Blameless postmortems

After the incident, write a **postmortem**. It is **blameless**: it looks for gaps in systems and processes, not for a person to blame, because people will only report problems honestly when it is safe to do so. A postmortem includes:

- **Summary and impact**: what users saw, for how long, and how much error budget was spent.
- **Timeline**: detection, decisions, mitigation and recovery, with times.
- **Root cause and trigger**: why it happened, and what set it off.
- **What went well, what went badly**, and where you got lucky.
- **Action items**: each with an owner and a priority, tracked in the backlog.

## Worked example

| Time | Event |
|---|---|
| 13:55 | Release of version 42 to production |
| 14:02 | Fast-burn alert: 20% of checkouts fail |
| 14:04 | Incident declared; IC assigns operations and communications leads |
| 14:08 | Operations lead rolls back to version 41 (minute 6 after the alert) |
| 14:11 | Error rate back to normal; status page updated |
| Next day | Postmortem: missing integration test for a payment field; action items assigned |

The rollback came before anyone knew the bug. The bug was found the next morning, calmly.

## Try it

1. For a service you know, write down the command or console path to send all traffic to its previous version.
2. Write the three incident roles and who in your team would take each one.
3. Draft a postmortem template with the five headings above.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- An incident that starts **just after a release**: the first action is to **roll back**, not to debug or hotfix forward.
- A failing zone or region: **drain** it at the load balancer and let healthy regions serve.
- A load-driven incident: **add capacity** (max instances, replicas, node pool size, quota).
- Postmortems are **blameless** and end in **owned action items**.
- Schema changes should be **backward compatible** so code can be rolled back.

## Key terms

- **Mitigation**: reducing user impact before the root cause is known.
- **Incident commander**: the person who coordinates an incident and makes decisions.
- **Draining**: moving traffic away from an unhealthy backend, zone or region.
- **Rollback**: returning to the last known good version.
- **Blameless postmortem**: a written review that focuses on systems, not people.
