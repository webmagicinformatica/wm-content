# How AWS evaluates a request: explicit deny, SCPs, RCPs, permissions boundaries and session policies

A developer's role has `AdministratorAccess`, yet every call to delete a bucket fails with "access denied". Another role has no S3 permissions at all, yet it reads a bucket in another account without trouble. Both results make sense once you know how AWS combines the policies that apply to a request. That combination is called **policy evaluation logic**.

## Default deny and the explicit deny

Every request starts as denied. This is the **implicit deny**: nothing is allowed unless some policy allows it.

An **explicit deny** is a statement with `"Effect": "Deny"` that matches the request. An explicit deny in **any** policy that applies (identity-based, resource-based, SCP, RCP, permissions boundary or session policy) ends the evaluation. No allow anywhere can override it.

So there are three possible outcomes: explicit deny, allow, or implicit deny (nothing allowed it).

## Fences and doors

Some policy types can **grant** permissions. Others can only **limit** them.

- **Doors (can grant):** identity-based policies and resource-based policies.
- **Fences (only limit):** AWS Organizations service control policies (SCPs), resource control policies (RCPs), permissions boundaries and session policies.

A fence never opens a door. If an SCP allows `s3:*` but no identity or resource policy allows the action, the request is still denied. If a fence is present and doesn't allow the action, the request is denied even when a door allows it. The effective permission is the overlap of the doors and every fence that applies.

## The order AWS checks

For a request inside one account, AWS works through these checks:

1. **Explicit deny** in any applicable policy: denied.
2. **SCPs** (for principals in member accounts) and **RCPs** (for resources in member accounts, on the services that support RCPs) must allow the action. Every level of the organization (root, each OU, the account) must allow it.
3. **Resource-based policy**: if it allows the principal, that can be enough within one account.
4. **Identity-based policy**: must allow the action if the resource policy did not.
5. **Permissions boundary**, if the user or role has one: must also allow it.
6. **Session policy**, if the session was created with one: must also allow it.

Two notes. SCPs and RCPs do not affect the organization's **management account**, and they do not restrict service-linked roles. And the interaction between a resource policy and a boundary or session policy has fine detail: within one account, a resource policy that names a role session's ARN directly is not limited by an implicit deny in a boundary or session policy, and one that names an IAM user is not limited by that user's boundary. A resource policy that names the role's ARN is limited by both. Check the policy evaluation logic page when a question depends on it.

## Same account and cross-account

| Request | What must allow it |
|---|---|
| Same account | The identity-based policy **or** the resource-based policy (with the fences above) |
| Cross-account | The identity-based policy in the caller's account **and** the resource-based policy in the resource's account |
| Cross-account through a role | The role's trust policy allows the caller, and the caller's identity policy allows `sts:AssumeRole`; then the role's own policies apply |

In a cross-account request, the caller's account SCPs apply to the caller, and the resource account's RCPs apply to the resource.

## Two special cases

**KMS key policies.** For an AWS KMS key, the key policy is the main control. An IAM policy can only grant use of a key if the key policy allows it, usually through the default statement that gives the account (`arn:aws:iam::111122223333:root`) access and so lets IAM policies take effect. If the key policy doesn't allow that, even an administrator's IAM policy does nothing for that key. Cross-account use needs the key policy to allow the other account and an IAM policy in that account to allow the user.

**IAM role trust policies.** A role's trust policy is a resource-based policy that controls who can assume the role. The trust policy must allow the caller. If it trusts the whole account, the caller also needs `sts:AssumeRole` in an identity-based policy. Across accounts, both are always needed. After the role is assumed, only the role's own policies (and any session policy) decide what the session can do.

## Worked example: four layers

A role `app-dev` in a member account sends `s3:GetObject` to a bucket in its own account.

| Layer | Policy | Result for this request |
|---|---|---|
| SCP | Allows all actions, denies Regions outside the approved list | Allows (the bucket is in an approved Region) |
| Identity policy | Allows `s3:*` on the bucket | Allows |
| Permissions boundary | Allows only `s3:GetObject` and `s3:PutObject` | Allows |
| Bucket policy | Denies requests that don't come through the VPC endpoint (`aws:SourceVpce`) | Explicit deny from a laptop; no match from inside the VPC |

From a laptop: explicit deny from the bucket policy. From an instance using the VPC endpoint: allowed. And `s3:DeleteObject` from inside the VPC: implicit deny, because the boundary doesn't allow it, even though the identity policy does.

## Try it

1. In the IAM console, open **Roles**, choose any role, and open its **Permissions** tab.
2. Note the attached policies and whether a **Permissions boundary** is set.
3. Open the **IAM Policy Simulator** from the IAM dashboard tools (or policysim.aws.amazon.com), choose that role and simulate `s3:DeleteBucket` on `*`.
4. Read the result and which policy statement matched. Nothing is created, so there is nothing to clean up.

## Exam tips

- An explicit deny in any policy wins. An allow never overrides it.
- An SCP, RCP, permissions boundary or session policy never grants a permission. "The SCP allows it" does not mean the user can do it.
- SCPs don't affect the management account. Don't use the management account for workloads.
- Cross-account access needs both sides: an identity policy in the caller's account and a resource policy (or role trust policy) in the other account.
- For KMS, the key policy must allow access; IAM policies alone are not enough.

## Key terms

- **Implicit deny**: the default result when nothing allows a request.
- **Explicit deny**: a matching Deny statement; it always wins.
- **SCP**: an Organizations policy that sets the maximum permissions for principals in member accounts.
- **RCP**: an Organizations policy that sets the maximum permissions on resources in member accounts.
- **Permissions boundary**: a managed policy that caps a user's or role's permissions.
- **Session policy**: a policy passed when creating a temporary session, which narrows that session.
