# IAM in practice: reading policies with gcloud and troubleshooting access

A developer says, "I can't upload to the reports bucket, but I'm sure I was given access." You open the project's IAM page and see a long list of principals and roles. Is the grant there? Is it on the folder above? Is a deny policy blocking it? A few commands and two tools answer these questions in minutes.

## Reading a policy

An **allow policy** is a list of **bindings**; each binding gives one **role** to one or more **members** (principals), optionally with a **condition**. Projects, folders, organizations and many resources, such as buckets, each have one.

```bash
gcloud projects get-iam-policy my-proj \
  --flatten="bindings[].members" \
  --format="table(bindings.role, bindings.members)" \
  --filter="bindings.members:user:dev@example.com"
```

`--flatten` turns each member into its own row, `--format` picks the columns, and `--filter` narrows to one principal. The same pattern works with `gcloud resource-manager folders get-iam-policy`, `gcloud organizations get-iam-policy` and `gcloud storage buckets get-iam-policy gs://BUCKET`.

## Changing a policy safely

```bash
gcloud storage buckets add-iam-policy-binding gs://reports \
  --member="group:reports-writers@example.com" \
  --role="roles/storage.objectCreator"

gcloud projects remove-iam-policy-binding my-proj \
  --member="user:former@example.com" --role="roles/editor"
```

- `add-iam-policy-binding` and `remove-iam-policy-binding` change **one binding** and leave everything else alone. Add `--condition` for conditional access, such as an expiry time.
- `set-iam-policy` **replaces the whole policy** with a file. If you edit an old copy, you can remove grants someone else just added.
- Every policy carries an **etag**. If the policy changed since you read it, a `set-iam-policy` with the old etag fails instead of overwriting, which prevents lost updates. Read again, reapply your change, and retry.

## How effective access is worked out

- **Allow** bindings are **inherited** down the hierarchy: organization, folders, project, resource. Effective access is the **union** of all of them; a lower level can't remove a grant made higher up.
- **Deny policies** override allow bindings: a denied permission is refused even if a role grants it.
- **Principal access boundary** policies limit which resources a principal can access at all.
- **Conditions** can make a binding apply only to certain resources or times.

## Policy Troubleshooter

**Policy Troubleshooter** answers one question: can this principal use this permission on this resource, and why? It checks allow bindings up the hierarchy, conditions and deny policies, and shows which binding grants or which rule blocks access.

```bash
gcloud policy-intelligence troubleshoot-policy iam \
  //storage.googleapis.com/projects/_/buckets/reports \
  --principal-email=dev@example.com \
  --permission=storage.objects.create
```

In the console, open **IAM & Admin > Policy Troubleshooter**.

## Policy Analyzer

**Policy Analyzer** answers the wider question: who has which access to what, across a project, folder or the whole organization. It is built on Cloud Asset Inventory.

```bash
gcloud asset analyze-iam-policy --organization=123456789012 \
  --permissions="storage.buckets.delete"
```

Use it for audits, such as "who can delete buckets anywhere in the organization".

## Custom roles in practice

When no predefined role fits least privilege, create a **custom role** in a project or the organization. For example, a group that should upload and list objects, but not read or delete them, has no exact predefined role.

```yaml
# role.yaml
title: Report Uploader
description: Upload and list objects only
stage: GA
includedPermissions:
- storage.objects.create
- storage.objects.list
```

```bash
gcloud iam roles create reportUploader --project=my-proj --file=role.yaml
gcloud iam roles copy --source="roles/storage.objectViewer" \
  --destination=myViewer --dest-project=my-proj
```

- The **launch stage** (such as ALPHA, BETA, GA or DEPRECATED) tells users how ready the role is.
- Some permissions **can't be used in custom roles**; `gcloud iam list-testable-permissions` shows each permission's support level.
- Custom roles don't get new permissions automatically when Google updates predefined roles, so review them.

## Testing access

Test with a second, low-privilege account, or **impersonate** a service account that has the intended roles:

```bash
gcloud storage ls gs://reports --impersonate-service-account=uploader@my-proj.iam.gserviceaccount.com
```

You need the Service Account Token Creator role on that service account to impersonate it.

## Worked example

You flatten the project policy and filter for the developer: no binding. The folder policy has none either. Policy Troubleshooter shows that the developer's group has `roles/storage.objectViewer` only, so `storage.objects.create` is missing. You grant the group the predefined Storage Object Creator role on the bucket:

```bash
gcloud storage buckets add-iam-policy-binding gs://reports \
  --member="group:reports-writers@example.com" \
  --role="roles/storage.objectCreator"
```

The developer's upload works. A custom role such as Report Uploader is a separate case, for when the group needs exactly upload plus list and no predefined role matches.

## Try it

1. Run `gcloud projects get-iam-policy` with `--flatten` and `--format` on a sandbox project.
2. Grant a test group `roles/viewer` with `add-iam-policy-binding`, then remove it.
3. Create the custom role from the YAML above and describe it with `gcloud iam roles describe`.
4. Run Policy Troubleshooter for your own account and one permission.
5. Clean up: `gcloud iam roles delete reportUploader --project=my-proj`.

## Exam tips

- To list who has which role in readable rows, use `get-iam-policy` with `--flatten="bindings[].members"`.
- Prefer `add-iam-policy-binding` over `set-iam-policy` to avoid overwriting others' changes.
- "Why can't this user do X" points to Policy Troubleshooter; "who can do X across the organization" points to Policy Analyzer.
- Allow policies are inherited and additive; deny policies override them.

## Key terms

- **Binding**: a role granted to members, optionally with a condition.
- **Etag**: a version marker that stops concurrent policy updates from overwriting each other.
- **Deny policy**: rules that block permissions regardless of allow bindings.
- **Custom role**: a role you define with a chosen set of permissions.
- **Launch stage**: a custom role's readiness label.
