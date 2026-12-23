# Permissions boundaries and session policies: delegating safely

Your platform team is a bottleneck. Every new Lambda function needs a role, and every role goes through one person. So you let developers create their own roles. The next morning, one of them has a role with `AdministratorAccess`, created by themselves, for themselves. This is the **delegation problem**: anyone who can create roles and attach policies can give themselves any permission. Permissions boundaries solve it.

## What a permissions boundary is

A **permissions boundary** is a managed policy (AWS managed or customer managed) that you set on an IAM user or role. It sets the **maximum** permissions that identity can ever have.

- The effective permissions are the overlap of the identity-based policies **and** the boundary.
- A boundary never grants anything. An action allowed by the boundary but not by an identity policy is still denied.
- An identity policy that allows more than the boundary is simply cut down to the boundary.
- Boundaries apply to users and roles, not to groups.

Think of it as a sandbox with a fence. Developers can build whatever they like inside it, but nothing they build can step outside.

## Making delegation safe

A boundary on its own doesn't stop escalation. The developer could create a new role **without** a boundary. So the delegated admin's own policy must force every new role to carry the boundary. The condition key for that is `iam:PermissionsBoundary`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "CreateOnlyWithBoundary", "Effect": "Allow",
     "Action": ["iam:CreateRole", "iam:AttachRolePolicy", "iam:PutRolePolicy", "iam:PutRolePermissionsBoundary"],
     "Resource": "arn:aws:iam::111122223333:role/team-a/*",
     "Condition": {"StringEquals": {"iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/team-a-boundary"}}},
    {"Sid": "NoBoundaryRemoval", "Effect": "Deny",
     "Action": "iam:DeleteRolePermissionsBoundary", "Resource": "*"},
    {"Sid": "NoBoundaryEdits", "Effect": "Deny",
     "Action": ["iam:CreatePolicyVersion", "iam:DeletePolicy", "iam:DeletePolicyVersion", "iam:SetDefaultPolicyVersion"],
     "Resource": "arn:aws:iam::111122223333:policy/team-a-boundary"},
    {"Sid": "PassOnlyTeamRoles", "Effect": "Allow",
     "Action": "iam:PassRole", "Resource": "arn:aws:iam::111122223333:role/team-a/*"}
  ]
}
```

Reading it line by line:

1. The developer can create roles and attach policies **only** if the role carries the team boundary.
2. Nobody with this policy can remove a boundary.
3. Nobody can rewrite the boundary policy itself, which would move the fence.
4. `iam:PassRole` lets the developer hand roles to services such as Lambda, but only the team's own roles.

Put the same boundary on the developer's own role as well, so the delegated admin can't do more than the roles they create.

## IAM paths

An **IAM path** is a prefix in a user's or role's name, such as `/team-a/`. The ARN becomes `arn:aws:iam::111122223333:role/team-a/orders-function`. Paths let you write one policy for a whole group of roles (`role/team-a/*`). Paths are set when the role or user is created, usually through the CLI, API or infrastructure as code; check the current console for whether it offers a path field.

## Session policies

A **session policy** narrows one temporary session. You pass it when you create the session:

- `sts:AssumeRole` (and `AssumeRoleWithSAML` and `AssumeRoleWithWebIdentity`) with `--policy` (inline JSON) or `--policy-arns` (managed policies).
- `sts:GetFederationToken`, which an IAM user calls to get credentials for a federated user. Pass a session policy here, because without one the session gets no permissions from the user's own policies.

The session's permissions are the overlap of the role's policies and the session policy. Like a boundary, a session policy never grants anything extra. Use it when one shared role must do less for a particular job, such as a support tool that reads only one customer's prefix.

## How boundaries show up in errors

For many services, the access denied message says which policy type stopped the request:

- `... because no permissions boundary allows the s3:DeleteObject action`
- `... because no session policy allows the s3:PutObject action`

The first tells you the identity policy allowed the action but the boundary didn't. Change the boundary (if that is what you want), not the identity policy.

## Worked example

A developer with the delegation policy above runs:

```bash
aws iam create-role --role-name orders-function --path /team-a/ \
  --assume-role-policy-document file://lambda-trust.json
```

It fails: no boundary, so the `StringEquals` condition doesn't match. With `--permissions-boundary arn:aws:iam::111122223333:policy/team-a-boundary` added, it succeeds. Attaching `AdministratorAccess` to that role also succeeds, but the role can still do only what the boundary allows.

## Try it

The lab that follows builds this end to end. To look first without creating anything:

1. In the IAM console, open **Roles** and choose any role.
2. On the **Permissions** tab, find **Permissions boundary** and note whether one is set.
3. Open **Policies**, filter by **AWS managed**, and open `PowerUserAccess` to see a typical policy you might use as a boundary.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Let developers create roles without escalating privilege" points to a **permissions boundary** plus an `iam:PermissionsBoundary` condition on `iam:CreateRole`.
- Also deny `iam:DeleteRolePermissionsBoundary` and edits to the boundary policy. Without these, the boundary can be removed.
- A boundary or session policy never grants permissions. Effective permissions are the overlap.
- "Narrow one session of a shared role" points to a **session policy**, not a new role.
- Limit `iam:PassRole` to specific role ARNs or a path. A broad `iam:PassRole` is a classic escalation route.

## Key terms

- **Permissions boundary**: a managed policy that caps a user's or role's permissions.
- **iam:PermissionsBoundary**: the condition key that checks which boundary a request sets or a role carries.
- **Session policy**: a policy passed when creating a session, which narrows it.
- **IAM path**: a name prefix used to group users and roles.
- **iam:PassRole**: the permission to give a role to an AWS service.
