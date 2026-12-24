# IAM policies: principals, roles, bindings and inheritance

Priya can read every storage bucket in the company, but nobody remembers giving her that access. Her project's IAM page shows only a Viewer role on one project. The answer is a few levels up: someone granted a role to her team on a folder, and it flowed down to every project inside. To understand access in Google Cloud you need to read policies and follow inheritance.

## The three parts of access

Identity and Access Management (IAM) answers one question: **who** can do **what** on **which resource**.

- **Who** is a principal: a user, a group, a service account or a federated identity, written with a prefix such as `user:priya@example.com`, `group:devs@example.com` or `serviceAccount:app@my-project.iam.gserviceaccount.com`.
- **What** is a **role**, a named set of **permissions**. A permission looks like `service.resource.verb`, for example `compute.instances.start` or `storage.objects.get`. You never grant a permission directly; you grant a role that contains it.
- **Which resource** is where the policy is attached: an organization, a folder, a project, or an individual resource such as a bucket, a service account or a Pub/Sub topic.

## Allow policies and bindings

Each resource has one **allow policy**. It is a list of **bindings**, and each binding joins one role to a list of members:

```json
{
  "bindings": [
    {
      "role": "roles/compute.instanceAdmin.v1",
      "members": ["group:ops@example.com"]
    },
    {
      "role": "roles/viewer",
      "members": ["user:priya@example.com", "group:auditors@example.com"]
    }
  ],
  "etag": "BwXhqDlyV5Y=",
  "version": 1
}
```

A binding can also have a **condition**, for example "only until a date" or "only for resources whose name starts with `dev-`". Policies with conditions use `version: 3`.

## Inheritance

Allow policies **flow down** the resource hierarchy. A role granted on the organization applies to every folder, project and resource below it; a role granted on a folder applies to every project in that folder.

Your **effective access** to a resource is the **union** of the allow policies on that resource and all its ancestors. Two consequences:

- A lower policy **can't remove** access granted higher up. If the folder gives Priya's group Storage Object Viewer, removing her from the project's policy changes nothing.
- Grant at the **lowest level that works**. A role on the organization reaches everything, including projects created next year.

Taking access away against inheritance needs a different tool: **deny policies**, covered with the other guardrails.

## Changing policies safely

```bash
# Read the project's policy
gcloud projects get-iam-policy my-project --format=yaml

# Add one binding
gcloud projects add-iam-policy-binding my-project \
  --member="group:devs@example.com" --role="roles/run.developer"

# Remove one binding
gcloud projects remove-iam-policy-binding my-project \
  --member="group:devs@example.com" --role="roles/run.developer"
```

`add-iam-policy-binding` and `remove-iam-policy-binding` change one binding and leave the rest alone. `set-iam-policy` replaces the **whole** policy with a file you supply. It uses the `etag` to refuse your change if someone else changed the policy since you read it, so you don't overwrite their work, but a mistake in the file can still remove everyone's access. Prefer the add and remove commands.

The same commands exist for folders and organizations (`gcloud resource-manager folders add-iam-policy-binding`, `gcloud organizations add-iam-policy-binding`) and for many resources, such as `gcloud storage buckets add-iam-policy-binding`.

## Finding out who has access, and why

- The console's **IAM** page lists principals and roles for a resource, including inherited ones.
- **Policy Analyzer** answers "who can access this resource?" or "what can this principal access?" across the organization.
- **Policy Troubleshooter** answers "why can (or can't) this principal use this permission on this resource?" and shows which policy grants or blocks it.
- **Cloud Audit Logs** record every policy change in the Admin Activity log.

## Worked example: Priya's bucket access

You run Policy Troubleshooter for `priya@example.com`, permission `storage.objects.get`, on a bucket in project `shop-prod`. It reports: granted, through the binding `roles/storage.objectViewer` for `group:data-team@example.com` on folder `Production`. Priya is in that group. To change it, you edit the folder's policy or the group's membership, not the project.

## Try it

1. Run `gcloud projects get-iam-policy PROJECT_ID --format=yaml` on your practice project.
2. In the console, open **IAM & Admin > IAM** and look for roles marked as inherited from a folder or the organization.
3. Open **IAM & Admin > Policy Troubleshooter**, enter your own account, the project and `compute.instances.delete`, and read the result.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Effective access is the union of policies from the resource up to the organization; a child policy can't remove inherited access.
- Use `add-iam-policy-binding` rather than `set-iam-policy`, which replaces the whole policy.
- "Why can't this user do X?" points to Policy Troubleshooter; "who can access this?" points to Policy Analyzer.
- Grant roles at the lowest level of the hierarchy that meets the need.

## Key terms

- **Permission**: one allowed action, such as `compute.instances.start`.
- **Role**: a named collection of permissions.
- **Allow policy**: the list of bindings attached to a resource.
- **Binding**: one role granted to a list of members, optionally with a condition.
- **Effective access**: the combined result of every policy from the resource up the hierarchy.
- **etag**: a version tag that stops one update overwriting another.
