# Principal Access Boundary policies with Agent Identity

Your support-desk agent has its own identity and a few small roles. Then someone in a hurry grants it a viewer role on the finance project, and nobody notices. Least-privilege roles alone cannot stop that mistake. A Principal Access Boundary (PAB) policy can. It sets an outer limit on the resources an identity can ever reach, whatever roles it is given later.

## What a Principal Access Boundary is

A **principal** is anything that can be given access in Google Cloud: a user, a group, a service account or an agent identity.

- An **IAM allow policy** says what a principal may do. It grants roles on a resource.
- A **Principal Access Boundary policy** says which resources a principal is *eligible* to reach. Resources outside the boundary are out of reach, even if a role grants access to them.

A boundary never grants access by itself. It only limits where granted roles can take effect. For agents this matters because an agent acts on its own and can be hijacked through prompt injection. The boundary caps the blast radius, the amount of damage a misused identity can do.

## How access is decided

When a principal calls a Google Cloud API, IAM checks three kinds of policy. Access is granted only when all three agree.

| Check | Question it answers | Attached to |
|---|---|---|
| Principal Access Boundary | Is this resource inside a boundary that applies to this principal? | Principal sets, through policy bindings |
| Deny policy | Is this permission explicitly blocked? | An organisation, folder or project |
| Allow policy | Does a role grant this permission? | The resource or one of its parents |

One detail is easy to miss: a principal with no boundary policy bound to it is eligible for every resource. Boundaries only protect the identities you bind them to.

## Applying a PAB policy to agent identities

A boundary has two parts:

1. **The policy.** It is created at the organisation level. Its rules list resources: the organisation, folders or projects.
2. **The policy binding.** It attaches the policy to a **principal set**, for example every principal in one project or folder. A binding can also carry a condition to narrow which principals it applies to; check the documentation for the supported attributes.

Agent identities are principals, so a binding on the right principal set puts your agents inside the boundary. Agent Identity is a newer product. Check the current documentation for how agent identities appear in principal sets and which console pages manage them.

Each policy also has an **enforcement version**. `latest` picks up newly supported services automatically. A pinned version keeps behaviour stable until you choose to move. Not every Google Cloud service enforces boundaries, so check the supported list.

Because boundaries are organisation-level resources, you need a Google Cloud organisation and the right IAM permissions to create them. A personal account without an organisation cannot.

## Combining PAB, deny policies and least-privilege roles

The three controls answer different questions, so use them together:

- **Boundary:** the agent can only reach resources in its own project or folder.
- **Deny policy:** inside that project, block risky permissions such as deletes, even if a role grants them.
- **Least-privilege roles:** grant only the permissions each tool needs, for example read access to one dataset.

A common pattern is **one project or folder per agent**, with a boundary that lists only that project or folder. A new agent gets a new project and a new binding, and nothing it does can spill into other teams' resources.

## Testing before you enforce

A boundary that is too tight breaks an agent quietly. Its tools start failing with permission errors. Roll it out in steps:

1. Bind the policy to a test project's principal set first.
2. Run the agent's evalset through it, so every tool call is exercised.
3. Look for denied requests in Cloud Audit Logs, and use the IAM Policy Troubleshooter to see which policy blocked a call. Check the current documentation for its boundary support.
4. When the tests pass, move the binding to the production project or folder.

Policy changes can take some time to take effect, so wait before you judge a test.

## Worked example

The support-desk agent runs in its own project. The policy has one rule that allows resources in that project only, and the binding applies it to the principal set of the same project.

```bash
gcloud iam principal-access-boundary-policies create support-agent-pab \
  --organization=$ORG_ID --location=global \
  --display-name="Support agent boundary" \
  --details-rules=description="Own project only",resources=//cloudresourcemanager.googleapis.com/projects/$PROJECT_ID,effect=ALLOW \
  --details-enforcement-version=latest

gcloud iam policy-bindings create support-agent-pab-binding \
  --project=$PROJECT_ID --location=global \
  --policy=organizations/$ORG_ID/locations/global/principalAccessBoundaryPolicies/support-agent-pab \
  --target-principal-set=//cloudresourcemanager.googleapis.com/projects/$PROJECT_ID
```

Now go back to the hurried grant on the finance project. The role still exists, but the finance project is outside the boundary, so every request the agent makes there is refused. Flags change as these commands evolve: check `--help` and the current documentation.

## Try it

This needs a Google Cloud organisation. Do it only in your own lab project, never in a shared one.

1. In Cloud Shell, check whether your project has an organisation: `gcloud projects describe $PROJECT_ID --format="value(parent.type,parent.id)"`. If the output is empty or not `organization`, stop here and read the steps instead.
2. Confirm you have permission to manage principal access boundary policies and policy bindings. Check the documentation for the current role names.
3. Set `ORG_ID` and `PROJECT_ID`, then run the two commands from the worked example.
4. List the policy: `gcloud iam principal-access-boundary-policies list --organization=$ORG_ID --location=global`. You should see `support-agent-pab`.
5. After a short wait, run your agent and confirm its tools still work inside the project.
6. Clean up. Delete the binding first, then the policy:

```bash
gcloud iam policy-bindings delete support-agent-pab-binding --project=$PROJECT_ID --location=global
gcloud iam principal-access-boundary-policies delete support-agent-pab --organization=$ORG_ID --location=global
```

## Exam tips

- A boundary limits eligibility and never grants access. The agent still needs an allow-policy role for anything it does.
- Access needs all three checks to pass: boundary, deny and allow. A role on a resource outside the boundary is useless.
- A principal with no boundary bound to it is eligible for every resource.
- Boundary versus deny: a boundary limits *which resources*, a deny policy blocks *which permissions*.
- For many agents, expect the answer "each agent bounded to its own project or folder, tested before enforcement".

## Key terms

- **Principal:** an identity that can be given access, such as a user, service account or agent identity.
- **Principal Access Boundary (PAB) policy:** an organisation-level policy listing the resources a principal is eligible to reach.
- **Policy binding:** the link between a PAB policy and a principal set.
- **Principal set:** a group of principals, such as every principal in a project or folder.
- **Enforcement version:** the setting that decides which services enforce the boundary.
- **Deny policy:** a policy that blocks permissions even when a role grants them.
