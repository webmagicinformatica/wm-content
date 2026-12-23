# Approvals, automation and deploying to hybrid and multicloud GKE

Your company's rule is simple: nothing reaches production without a named person saying yes. At the same time, the team wants staging to update by itself, and some production clusters run on another cloud. Cloud Deploy handles all three: approvals where you need a person, automation where you don't, and targets outside Google Cloud.

## Requiring approval

Set `requireApproval: true` on a target. Every rollout to it then stops at **Pending approval** until someone approves or rejects it:

```yaml
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: prod
requireApproval: true
run:
  location: projects/my-project/locations/us-east1
```

An approver can click **Review** and **Approve** on the pipeline page, or use the CLI:

```bash
gcloud deploy rollouts approve rel-42-to-prod-0001 \
  --release=rel-42 --delivery-pipeline=web-pipeline --region=us-central1
```

`gcloud deploy rollouts reject` refuses it instead.

**Who can approve** is an IAM decision. The permission is in `roles/clouddeploy.approver`. Grant it to a small group, such as release managers, not to everyone. The people who create releases usually hold `roles/clouddeploy.releaser`, which lets them create and promote releases but not approve them. That split gives you separation of duties: the person who ships a change is not the person who lets it into production. Every approval is recorded in Cloud Audit Logs with the approver's identity.

## Automation: promote and repair

A Cloud Deploy **automation** is a resource attached to a delivery pipeline. It selects targets and runs rules for you, as a service account you choose:

- **Promote release**: after a rollout succeeds on a target, wait a set time (for example one hour on staging) and promote the release to the next target.
- **Advance rollout**: move a canary to its next phase after a wait.
- **Repair rollout**: when a rollout fails, retry it a number of times with a wait between tries, and roll back if it still fails.

You write automations in YAML and register them with `gcloud deploy apply`, like the pipeline itself. Check the current documentation for the exact fields. The automation's service account needs permission to promote and advance releases, and to act as the execution service account.

Automation never skips an approval. If it promotes a release to a target that requires approval, the new rollout still waits for a person. A common design is: automatic promotion from dev to staging, then a required approval for prod.

## Deploy hooks

Some work belongs just before or just after a deployment. **Deploy hooks** run containers at those points:

```yaml
serialPipeline:
  stages:
  - targetId: prod
    strategy:
      standard:
        predeploy:
          actions: ["db-migrate"]
        postdeploy:
          actions: ["smoke-test"]
```

The action names refer to custom actions defined in `skaffold.yaml`, each with a container image and a command. A typical **pre-deploy** job runs a database schema migration that the new version needs. A typical **post-deploy** job runs smoke tests or clears a cache. Design migrations to be backward compatible, so the old version still works if you roll back.

## Deploying beyond Google Cloud

Cloud Deploy can deliver to Kubernetes clusters that are not GKE on Google Cloud, through **fleets**:

- **GKE attached clusters**: you register an existing conformant cluster, such as one on another cloud provider, as a member of your fleet.
- **On-premises clusters** from Google Distributed Cloud are also fleet members.

A Cloud Deploy target then points to the fleet **membership** instead of a GKE cluster:

```yaml
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: aws-prod
anthosCluster:
  membership: projects/my-project/locations/global/memberships/eks-prod
```

Cloud Deploy reaches the cluster through the Connect gateway, so the execution service account needs gateway access and Kubernetes permissions in that cluster. Check the current documentation for the exact roles. The same pipeline, approvals and history then cover clusters on Google Cloud, on other clouds and on-premises.

## Notifications through Pub/Sub

Cloud Deploy publishes messages to Pub/Sub topics with fixed names, if you create them in the project:

| Topic | Messages about |
|---|---|
| `clouddeploy-operations` | rollouts, job runs and releases starting, succeeding and failing |
| `clouddeploy-approvals` | rollouts that need approval, and the decisions |
| `clouddeploy-resources` | pipelines and targets being created, updated or deleted |

Point a Cloud Run function or a chat integration at `clouddeploy-approvals` through a subscription, and approvers hear about waiting rollouts at once. Other topics exist for automation and advances; check the current documentation for the full list.

## Worked example

1. A release is created and deploys to `staging`.
2. An automation rule waits one hour and promotes it to `prod`.
3. The prod rollout stops at **Pending approval**, and a message on `clouddeploy-approvals` posts to the release managers' channel.
4. A release manager with `roles/clouddeploy.approver` approves it.
5. A pre-deploy hook migrates the database, the deploy runs on the attached cluster, and a post-deploy hook runs smoke tests.

## Try it

1. In a project with a Cloud Deploy pipeline, create the topic: `gcloud pubsub topics create clouddeploy-approvals`.
2. Add a subscription: `gcloud pubsub subscriptions create approvals-sub --topic=clouddeploy-approvals`.
3. Promote a release to a target that requires approval, then run `gcloud pubsub subscriptions pull approvals-sub --auto-ack` and read the message attributes.
4. Clean up: `gcloud pubsub subscriptions delete approvals-sub` and `gcloud pubsub topics delete clouddeploy-approvals`.

## Exam tips

- "A named person must sign off before production" means `requireApproval: true` plus `roles/clouddeploy.approver` for a small group.
- Releasers and approvers should be different people for separation of duties.
- Automation can promote and repair, but a required approval still waits for a person.
- Database migrations before a deploy belong in a pre-deploy hook.
- Clusters on other clouds are reached as GKE attached clusters, registered to a fleet.

## Key terms

- **Approval**: a person's decision that lets a rollout to a protected target continue.
- **Automation**: Cloud Deploy rules that promote, advance or repair rollouts for you.
- **Deploy hook**: a container job that runs before or after a deployment.
- **GKE attached cluster**: a Kubernetes cluster outside Google Cloud, registered to a fleet.
- **Fleet membership**: the registration a Cloud Deploy target uses to reach such a cluster.
