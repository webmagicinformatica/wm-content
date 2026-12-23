# ABAC and RBAC on AWS: tags, principal tags and session tags

You start with three teams and one role each. A year later there are twelve projects, each with developers, testers and support staff, and someone asks for a role per project per job. That's thirty-six roles and thirty-six policies to keep in step. Attribute-based access control lets one policy cover all of them.

## RBAC: roles per job function

**Role-based access control (RBAC)** gives each job function its own role or IAM Identity Center permission set: `Developer`, `Auditor`, `DatabaseAdmin`. Each role's policy lists the resources that job may touch.

- It is simple to understand and audit: "what can a developer do?" has one answer.
- It suits stable job functions and AWS managed job-function policies.
- But it grows badly. Every new project, team or environment needs new roles or edited policies that list new resource ARNs.

## ABAC: matching tags

**Attribute-based access control (ABAC)** grants access when attributes match. On AWS, the attributes are **tags**:

- A **principal tag** is a tag on the IAM user or role, or a session tag, read with `aws:PrincipalTag/key`.
- A **resource tag** is a tag on the resource, read with `aws:ResourceTag/key`.

One policy says "you may act on a resource when its `project` tag equals your `project` tag". A new project needs only new tags, not a new policy.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "OperateOwnProjectInstances",
      "Effect": "Allow",
      "Action": ["ec2:StartInstances", "ec2:StopInstances", "ec2:RebootInstances"],
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {
        "StringEquals": {"aws:ResourceTag/project": "${aws:PrincipalTag/project}"}
      }
    },
    {
      "Sid": "SeeAllInstances",
      "Effect": "Allow",
      "Action": "ec2:DescribeInstances",
      "Resource": "*"
    }
  ]
}
```

`${aws:PrincipalTag/project}` is a **policy variable**: AWS replaces it with the caller's tag value at request time. A developer tagged `project=blue` can start blue instances; a red instance stays locked. Describe calls are listed separately because many list and describe actions don't support resource tags.

## Session tags

Tagging every IAM role by hand doesn't scale either. With federation, the attributes come from your identity provider:

- **SAML or OIDC federation**: the identity provider sends attributes as **session tags** when the user assumes a role. The role's trust policy must allow `sts:TagSession` as well as the assume action.
- **IAM Identity Center**: turn on **attributes for access control** and map user attributes (such as department or cost center from your directory) to tags. They arrive as session tags in every account the user signs in to.
- **Transitive session tags** stay with the session through role chaining.

Now HR changes someone's department in the directory, and their access follows at the next sign-in. No policy changes.

## Protecting the tags

ABAC is only as strong as control over the tags. If people can change tags, they can change their access.

- **Control tags on new resources** with `aws:RequestTag/key` (the tag values sent in the request) and `aws:TagKeys` (which keys may be sent). For example, allow `ec2:RunInstances` only when `aws:RequestTag/project` equals `${aws:PrincipalTag/project}`.
- **Stop retagging**: deny `ec2:CreateTags` and `ec2:DeleteTags` on resources that belong to another project, and deny untagging the `project` key.
- **Protect principal tags**: deny `iam:TagRole`, `iam:UntagRole`, `iam:TagUser` and `iam:UntagUser` to everyone except identity administrators. With session tags from an identity provider, the directory is the source of truth.
- Tag policies in AWS Organizations can standardise tag keys and allowed values across accounts.

## Where ABAC fits and its limits

- Support varies by service and by action. Check the **ABAC** (authorization based on tags) column in the "AWS services that work with IAM" page before you design around it.
- Many list and describe actions can't be limited by resource tag, so people can often see resources they can't change.
- Tag values are compared as written, so agree on spelling and case.
- Most organizations combine both: RBAC for job functions (a permission set per job), ABAC inside each role for which project's resources it can touch.

## Worked example

Asha's company has projects blue and red. Instead of `blue-developer` and `red-developer` roles, there is one `Developer` permission set with the ABAC policy above. Identity Center maps each user's `project` attribute to a session tag. Asha (`project=blue`) starts `i-0blue` (tagged `project=blue`) and is allowed. She tries to stop `i-0red` (tagged `project=red`) and gets access denied. When project green starts, the admins tag its resources `project=green` and set the attribute on its people. The policy doesn't change.

## Try it

1. In the IAM console, open **Roles**, choose a test role you own, and on the **Tags** tab add `project` = `blue`.
2. Open **Policies > Create policy > JSON** and paste the policy above. Read the validation messages and choose **Cancel**.
3. Clean up: remove the `project` tag from the role.

## Exam tips

- "Thousands of projects, no new policies per project" points to **ABAC** with `aws:PrincipalTag` matched to `aws:ResourceTag`.
- Attributes from a corporate directory reach AWS as **session tags**; the trust policy needs **`sts:TagSession`**. In Identity Center, this is **attributes for access control**.
- Use `aws:RequestTag` and `aws:TagKeys` to force correct tags at creation, and deny tag changes so nobody can tag their way into access.
- If an answer relies on resource tags for a list or describe action, check whether the action supports them.

## Key terms

- **RBAC**: access by job function, one role or permission set per function.
- **ABAC**: access by matching attributes, usually principal tags and resource tags.
- **Session tag**: a tag passed when a role session is created, often from an identity provider.
- **Policy variable**: a placeholder such as `${aws:PrincipalTag/project}` filled in at request time.
- **aws:RequestTag / aws:TagKeys**: condition keys for the tags sent in a request.
