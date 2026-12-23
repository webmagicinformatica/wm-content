# Azure DevOps permissions: security groups, inheritance, allow and deny

A developer reports that they can't push to `main`, although they are in the Contributors group, which allows it. Somewhere, another group they belong to says Deny. Azure DevOps permissions are easy to read once you know three things: which groups exist, which states a permission can be in, and how settings flow down from parent objects.

## Default security groups

Azure DevOps creates groups at two levels.

**Organization (collection) level**

- **Project Collection Administrators**: full control of the organization.
- **Project Collection Build Administrators**, **Project Collection Valid Users** and others for organization-wide roles.

**Project level**

- **Project Administrators**: manage the project, its settings and its permissions.
- **Contributors**: add and change code, work items and pipelines. Most developers belong here.
- **Readers**: view project content only.
- **Build Administrators**: manage build pipelines and their permissions.
- Each team also gets its own group.

Pipelines run as **build service identities**: the organization-wide *Project Collection Build Service (my-org)* and, per project, *octo-app Build Service (my-org)*. When a pipeline can't push a tag or read another repository, check the permissions of these identities.

## Permission states

| State | Meaning |
|---|---|
| **Allow** | Explicitly granted |
| **Deny** | Explicitly refused |
| **Not set** | Nothing set here; the user is refused unless something else allows it (an implicit deny) |
| **Allow (inherited)** | Allowed by a setting on a parent object |
| **Deny (inherited)** | Denied by a setting on a parent object |

Two rules resolve conflicts:

1. When a user is in several groups at the same level, an explicit **Deny wins over Allow**.
2. A setting made on a lower object replaces what that object would inherit from its parent.

So if Contributors allows **Contribute** on a repository but a Contractors group denies it, a user in both groups can't push. Use Deny sparingly: it is hard to debug, and Not set already refuses access.

## Where permissions live

Permissions are set on many kinds of object, and most inherit from a parent:

- **Organization** and **project**
- **Repositories**: all repositories in the project, one repository, then each **branch**
- **Pipelines**: all pipelines, folders, then each pipeline
- **Environments** and **service connections**: role-based (for example User and Administrator)
- **Area paths** and **iteration paths**: who can edit work items in each area, and who can plan iterations

Assign permissions to groups, never to single users. Put **Microsoft Entra groups** inside Azure DevOps groups, so joining or leaving a team in Entra ID updates access everywhere.

## Pipeline access tokens

Each pipeline job gets an access token for its build service identity. Two settings, under **Organization settings > Pipelines > Settings** and the same page in Project settings, limit what that token can reach:

- **Limit job authorization scope to current project** (separate options for release and non-release pipelines): the job uses the project-level build service identity, so it can't read other projects.
- **Protect access to repositories in YAML pipelines**: a YAML pipeline can only reach repositories it names in its `resources` or `checkout` steps, and the first use may need an approval.

Turn both on for new organizations and projects unless you have a reason not to.

## GitHub roles compared

GitHub uses roles rather than allow and deny:

- **Organization roles**: owner and member, plus roles such as billing manager and security manager. GitHub Enterprise Cloud adds custom organization roles.
- **Base permissions**: the default access every member gets on every repository (no permission, read, write or admin).
- **Team permissions**: access a team gets on chosen repositories.
- **Repository roles**: **read**, **triage**, **write**, **maintain** and **admin**, in increasing order. Organizations on GitHub Enterprise Cloud can define **custom repository roles** based on one of these.

A person's effective access is the highest role they get from any source. GitHub has no Deny, so you limit access by keeping base permissions low.

## Worked example

Asha's project has Contributors (all developers, from the Entra group `octo-devs`) and Contractors (an agency).

1. Contributors: **Allow** Contribute on all repositories, inherited by `octo-app` and its branches.
2. On the `main` branch, Contributors: **Not set** for Force push (the default), so developers can't rewrite its history.
3. Contractors: **Deny** Contribute on the `payments` repository. A contractor who is also in Contributors can read it but can't push.
4. Pipelines: job scope limited to the current project, and repository access protected.

## Try it

1. Open **Project settings > Permissions** and look at the members of Contributors and Readers.
2. Open **Project settings > Repositories**, choose a repository, then **Security**. Select Contributors and read each permission and its state.
3. Add a test group, set **Deny** on Contribute for one repository, and add a test user who is also in Contributors. Open that user in the repository's **Security** view to see that Deny wins. (Project Collection Administrators keep full control, so test with an ordinary user, not yourself.)
4. Open **Project settings > Pipelines > Settings** and check both job scope and repository protection settings.
5. Clean up: remove yourself from the test group and delete it.

## Exam tips

- Explicit **Deny** beats Allow when groups conflict; **Not set** means refused unless allowed elsewhere.
- Grant permissions to groups backed by Microsoft Entra groups, not to individual users.
- Pipeline failures on another project's repository often point to the job authorization scope or the build service identity's permissions.
- GitHub repository roles in order: read, triage, write, maintain, admin.

## Key terms

- **Security group**: a named set of users and groups that permissions are given to.
- **Inheritance**: a child object takes the settings of its parent unless set directly.
- **Implicit deny**: the result of Not set when nothing allows the action.
- **Build service identity**: the account a pipeline job uses to call Azure DevOps.
- **Base permissions**: GitHub's default access for all organization members.
