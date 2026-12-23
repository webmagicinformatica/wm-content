# Auditing access and permissions: who can do what, and how to prove it

An auditor sends one question: "Who can push to your payments repository, and how do you know the list is right?" You can open the repository and read its access page. But the auditor also wants to know who approved each grant, when it was made, and whether anyone who left the company still has access. That is an access review: a regular check of who can do what, with evidence you can show afterwards.

## What an access review answers

A good review answers four questions:

1. **Who** has access: members, owners, outside collaborators, teams, apps and keys.
2. **What** each one can do: their organization role and repository roles.
3. **Why**: which team, role or direct grant gives that access, and who made it.
4. **What changed**: what you removed, with a record of the review.

GitHub gives you a page, an export or an API for each part.

## Where the data lives

| Question | Where to look | Plan |
|---|---|---|
| Members, roles and 2FA status | Organization **People** page, **Export** (CSV or JSON) | All organization plans |
| Who can reach one repository | Repository **Settings > Collaborators and teams** | All plans |
| People outside the organization | **People > Outside collaborators** | All plans |
| People across all organizations | Enterprise **People** pages | GitHub Enterprise Cloud and Server |
| Inactive accounts | Dormant users report | Enterprise (Cloud and Server) |
| Who changed access, and when | Organization or enterprise **audit log** | All organization plans; more on Enterprise |

The **People export** is available to organization owners. It lists each person's username, whether they are an owner or a member, whether two-factor authentication (2FA) is on, and whether their membership is public. On GitHub Enterprise Cloud with SAML single sign-on, it can also include the person's SAML identity (`NameID`).

The **dormant users report** lists enterprise members and outside collaborators who have not been active. On GitHub Enterprise Cloud, a user is dormant after 30 days without activity linked to the enterprise. On GitHub Enterprise Server, the site administrator sets the threshold. Dormant users are candidates for removal, which also frees licenses.

## The audit log for access changes

The audit log records who changed access, when and to what. Search it with `action:` qualifiers:

| Event | What it means |
|---|---|
| `org.add_member` | A user joined the organization |
| `org.update_member` | A person's role changed between owner and member |
| `org.add_outside_collaborator` | An outside collaborator was added to a repository |
| `org.update_default_repository_permission` | The base permission changed |
| `team.add_repository` | A team was given access to a repository |
| `repo.add_member` | A collaborator was added to a repository |
| `repo.update_member` | A person's permission on a repository changed |

For example, `action:team.add_repository repo:my-org/payments-api` shows every time a team was given access to that repository, with the actor who did it and the time. You can export a search as CSV or JSON. On GitHub Enterprise Cloud, the audit log is also available through the REST API and can be streamed to other systems.

## Scripted reviews

Pages are good for one repository. For many, use the REST API through the GitHub CLI. These commands use real endpoints; replace `my-org` with your organization:

```bash
# Owners of the organization
gh api "orgs/my-org/members?role=admin" --paginate --jq '.[].login'

# Members without two-factor authentication (owners only)
gh api "orgs/my-org/members?filter=2fa_disabled" --paginate --jq '.[].login'

# Outside collaborators
gh api orgs/my-org/outside_collaborators --paginate --jq '.[].login'

# Teams with access to one repository, and their permission
gh api repos/my-org/payments-api/teams --jq '.[] | {name, permission}'

# Deploy keys on a repository, and installed GitHub Apps
gh api repos/my-org/payments-api/keys --jq '.[] | {title, read_only}'
gh api orgs/my-org/installations --jq '.installations[].app_slug'
```

Put these into a script, run it on a schedule (a scheduled GitHub Actions workflow works well), and save the output with the date. Each run becomes evidence that the review happened and what it found.

## A quarterly checklist

- **Owners**: at least two, and no more than needed. Is each one still in the right job?
- **Outside collaborators**: does each still need access, and to which repositories?
- **Admin roles**: who has admin on repositories, and why?
- **Stale teams**: teams with no members, no recent activity, or access to repositories they no longer work on.
- **Deploy keys**: anyone with a deploy key's private key can reach the repository, even after leaving the organization. Remove keys nobody owns.
- **Apps**: installed GitHub Apps and authorized OAuth apps, and the repositories they can reach.
- **Dormant users and 2FA**: remove inactive accounts and anyone without 2FA if you require it.

Record what you removed and why. That record, plus the exports and audit log searches, is what you hand to an auditor.

## Worked example

An organization runs its review every quarter:

1. The owner exports the People list and confirms three owners, all still in platform roles.
2. A scheduled workflow saves the owners, outside collaborators and team-to-repository lists as files.
3. The review finds an outside collaborator from a finished project. The owner removes them.
4. An audit log search, `action:team.add_repository created:>=2026-10-01`, shows that the `payments` team was given admin on `payments-api` last month by a repository admin. The owner lowers it to write.
5. The owner saves the exports, the search results and a short note of the changes.

## Try it

In a free organization you own:

1. Open **People** and use **Export** to download the member list as CSV. Check the role and 2FA columns.
2. In a Codespace, run `gh api orgs/<your-org>/outside_collaborators --jq '.[].login'`.
3. Open the organization's audit log and search `action:org.add_member`.
4. Clean up: delete the CSV if it contains anything personal.

## Exam tips

- The People export shows each member's role and 2FA status; it is the quickest start for a review.
- To find who gave a team access to a repository, search the audit log for `action:team.add_repository`.
- Dormant user reports are enterprise features; on Enterprise Cloud the threshold is 30 days.
- Deploy keys and apps are part of access: include them in every review.
- Scripted, scheduled reviews with saved output are your evidence.

## Key terms

- **Access review**: a regular check of who can do what, with recorded results.
- **Outside collaborator**: a person with repository access who is not an organization member.
- **Dormant user**: an account with no recent activity in the enterprise.
- **Audit log**: the record of actions taken in an organization or enterprise.
- **Deploy key**: an SSH key that gives access to a single repository.
