# IAM roles, organization policies and data residency

A new developer joins and needs to deploy one Cloud Run service. The fastest way is to give them Editor on the project. It works, and now they can also delete databases, change firewall rules and create service account keys. Six months later, an auditor asks why. This page is about doing it the right way: the smallest role, granted to the right group at the right level, with organization policies as guard rails and data kept where it is allowed to be.

## Principals, roles and allow policies

IAM answers one question: **who** can do **what** on **which resource**.

- A **principal** is the who: a Google account, a group, a service account, or an external identity through federation.
- A **role** is a named set of **permissions**, such as `run.services.update`.
- An **allow policy** on a resource binds principals to roles. It inherits down the resource hierarchy.

There are three kinds of role:

| Kind | Example | Use it? |
|---|---|---|
| Basic | `roles/owner`, `roles/editor`, `roles/viewer` | Avoid in production: thousands of permissions across every service |
| Predefined | `roles/run.developer`, `roles/artifactregistry.writer` | The default choice; Google maintains them as services change |
| Custom | `projects/my-project/roles/releaseManager` | When no predefined role fits; you maintain the permission list |

Basic roles are avoided because they break least privilege. Editor on a project can change almost anything in it, which makes a mistake or a stolen credential far more damaging.

## Granting well

- **Grant to groups, not individuals.** Add people to `devops-team@example.com` and grant the group. Joiners and leavers then change group membership, not policies.
- **Grant at the right level.** A role on a folder reaches every project below it. Grant on the project, or on a single resource, when that is all that is needed.
- **IAM Conditions** add an expression to a binding, for example "only until 31 March", "only resources whose name starts with `staging-`", or "only resources tagged `environment=dev`".
- **Deny policies** block specific permissions for chosen principals, whatever allow policies say. They are evaluated before allow policies and can have exceptions, for example "nobody except the security group may delete projects".

## Organization policies

IAM decides who can act. **Organization policies** decide what can be configured at all, whoever asks. Each policy enforces a **constraint** on a node of the hierarchy, and it inherits downward. Constraints DevOps teams meet often:

| Constraint | Effect |
|---|---|
| `iam.disableServiceAccountKeyCreation` | No one can create service account key files |
| `compute.vmExternalIpAccess` | Restricts which VMs, if any, may have external IP addresses |
| `storage.uniformBucketLevelAccess` | Buckets must use IAM only, not per-object ACLs |
| `iam.allowedPolicyMemberDomains` | Domain-restricted sharing: only identities from your own domains can be granted roles |

Google also offers newer managed versions of some constraints, and newly created organizations may have several of these enforced by default. Check the current documentation for the constraint names in your organization.

### Worked example: blocking key creation

Set the policy on a project with a small YAML file:

```yaml
name: projects/my-project/policies/iam.disableServiceAccountKeyCreation
spec:
  rules:
  - enforce: true
```

```bash
gcloud org-policies set-policy policy.yaml
gcloud iam service-accounts keys create key.json \
  --iam-account=app@my-project.iam.gserviceaccount.com
```

The second command now fails with a precondition error that names the constraint. In the console, the same setting is under **IAM & Admin > Organization policies**: search for the constraint, click **Manage policy**, choose **Override parent's policy**, add a rule with **Enforcement** on, and save. You need the Organization Policy Administrator role, which is granted at the organization level.

## Data residency

Some data must stay in a country or region. Three tools help:

- **Resource locations constraint** (`gcp.resourceLocations`): an organization policy listing where resources may be created, for example the value group `in:eu-locations`. Supported services refuse to create resources elsewhere. It does not move existing resources, and some global services are not covered.
- **Regional resources**: choose regional buckets, datasets and services, and set regions explicitly in your code and pipelines.
- **Assured Workloads**: creates a folder with controls for a compliance regime, including data location and support personnel restrictions. Use it when a regulation, not just a preference, sets the rules.

## Policy Intelligence

- **Policy Analyzer** answers "who has access to this resource?" or "what can this principal reach?".
- **IAM recommender** suggests removing permissions a principal has not used, based on observed activity, often replacing basic roles with smaller ones.
- **Policy Troubleshooter** explains why a principal was allowed or denied a permission, including deny policies.

## Try it

1. In your lab project, open **IAM & Admin > IAM** and look for any principal with Owner or Editor. Note which predefined role would do instead.
2. Open **IAM & Admin > Policy Troubleshooter** and check whether your account has `run.services.create` on the project.
3. Open **IAM & Admin > Organization policies** and search for `gcp.resourceLocations` to read its description. Without an organization you can browse but not set most policies.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- If one answer grants Owner or Editor and another grants a predefined role, the predefined role is almost always right.
- "Prevent anyone from creating keys" or "block external IPs everywhere" is an organization policy, not an IAM role.
- "Resources must stay in the EU" points to `gcp.resourceLocations`; a regulated workload with personnel controls points to Assured Workloads.
- "Why can't this user deploy?" points to Policy Troubleshooter. "Remove unused permissions" points to the IAM recommender.
- Deny policies override allow policies; IAM Conditions narrow a single grant.

## Key terms

- **Principal**: an identity that can be granted a role.
- **Predefined role**: a Google-maintained role for one service and job.
- **Custom role**: a role you define from a list of permissions.
- **IAM Condition**: an expression that limits when a role binding applies.
- **Deny policy**: a policy that blocks permissions regardless of allow policies.
- **Constraint**: the rule an organization policy enforces.
- **Assured Workloads**: compliance controls, including data location, for a folder of projects.
