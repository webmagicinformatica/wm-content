# Guardrails: organization policies, IAM conditions, deny policies and Privileged Access Manager

Your company's rule is simple: customer data stays in Europe, and nobody leaves a VM open to the internet. Then a project owner, who legitimately has full control of their project, creates a bucket in the US and a VM with a public IP. Allow policies gave them that power. To make rules that even owners can't break, you need guardrails.

## Organization policies: rules about configuration

The **Organization Policy Service** restricts how resources can be configured, whoever creates them. You set a **policy** for a **constraint** on the organization, a folder or a project, and it is inherited down the hierarchy like IAM.

Common constraints:

| Constraint | Effect |
|---|---|
| `gcp.resourceLocations` | Resources can only be created in the listed locations |
| `compute.vmExternalIpAccess` | VMs can't have external IP addresses (or only the listed ones) |
| `storage.uniformBucketLevelAccess` | Buckets must use uniform bucket-level access |
| `iam.disableServiceAccountKeyCreation` | Nobody can create service account keys |
| `iam.allowedPolicyMemberDomains` | IAM roles can only be granted to identities in your own domains (domain restricted sharing) |

There are **list constraints** (allow or deny values) and **boolean constraints** (enforced or not). Newer **managed constraints** and **custom constraints**, written in the Common Expression Language (CEL) about a resource's fields, let you express rules Google doesn't provide. Run a new policy in **dry-run** mode first to see what it would block without blocking anything, and use the policy simulator to test changes. New organizations get a set of **secure-by-default** policies, such as no service account keys.

Organization policies don't care *who* you are; they restrict *what* can be configured. That's the difference from IAM. Setting them needs the Organization Policy Administrator role, usually held by a small central team.

```yaml
# policy.yaml: no service account keys in this project
name: projects/my-project/policies/iam.disableServiceAccountKeyCreation
spec:
  rules:
  - enforce: true
```

```bash
gcloud org-policies set-policy policy.yaml
gcloud org-policies describe iam.disableServiceAccountKeyCreation --project=my-project --effective
```

## IAM conditions: access with attributes

An **IAM condition** adds a check to one binding. The role applies only when the condition is true. Typical uses:

- **Temporary access**: `request.time < timestamp("2027-01-31T00:00:00Z")`.
- **Only some resources**: a resource name that starts with a prefix, or a resource type.
- **Tags**: grant a role only on resources carrying a certain tag.

```bash
gcloud projects add-iam-policy-binding my-project \
  --member="user:contractor@example.com" --role="roles/viewer" \
  --condition='expression=request.time < timestamp("2027-01-31T00:00:00Z"),title=until-end-of-january'
```

## Deny policies: take access away

Allow policies only add access, and a child can't remove what a parent grants. **Deny policies** fix that. A deny policy, attached to an organization, folder or project, lists **denied permissions** for **denied principals**, with optional **exception principals** and conditions. Deny rules are checked before allow policies, so a denied permission is refused whatever roles the principal has. For example: nobody except the platform team may delete projects anywhere under the Production folder.

Two newer controls work alongside them:

- **Principal access boundary policies** limit which resources a principal can ever access, for example only resources in their own organization.
- **Privileged Access Manager (PAM)** replaces standing admin rights with **just-in-time** access. You define an **entitlement** (a role, on a resource, for at most a set time, with optional approvers, which can be up to two levels). An engineer requests it with a reason, an approver approves, the role is granted for, say, two hours, and then removed automatically. Every step is logged.

## How the layers fit

1. **Organization policies** set what is allowed to exist.
2. **Allow policies** grant access, optionally with **conditions**.
3. **Deny policies** and **principal access boundaries** remove or limit access, whatever the allow policies say.
4. **PAM** grants rare, powerful access only when needed, for a short time.

## Worked example: the European data rule

- Organization policy `gcp.resourceLocations` on the organization, allowing only `in:eu-locations`.
- Organization policy `compute.vmExternalIpAccess` set to deny all on the Production folder.
- A deny policy on Production denying project deletion to everyone except `group:platform@example.com`.
- PAM entitlement "Production Owner, 2 hours, approval by a platform lead" instead of permanent Owner grants.

## Try it

1. Run `gcloud org-policies list --project=PROJECT_ID` to see constraints set on your practice project (or inherited).
2. Describe one constraint with `--effective` to see the result of inheritance.
3. Add a Viewer binding with a time condition for a test account, or just run the command with `--condition` against your own account, then remove it.
4. Clean up: remove any binding you added with `gcloud projects remove-iam-policy-binding ... --condition=...` (or `--all`).

## Exam tips

- "Restrict where resources can be created" is the `gcp.resourceLocations` organization policy, not IAM.
- Organization policies restrict configuration for everyone; IAM decides who can act.
- Temporary or scoped access: IAM conditions. Removing inherited access: deny policies.
- Standing admin access in a scenario is usually replaced by just-in-time access with Privileged Access Manager.

## Key terms

- **Organization policy**: a rule, based on a constraint, about how resources may be configured.
- **Constraint**: the setting a policy controls, list or boolean.
- **IAM condition**: an attribute check on a binding, such as an expiry time.
- **Deny policy**: a policy that refuses permissions to principals, overriding allow policies.
- **Principal access boundary**: a limit on which resources a principal can access at all.
- **Privileged Access Manager**: just-in-time, time-bound, approved role grants.
