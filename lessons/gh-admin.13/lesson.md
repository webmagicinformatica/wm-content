# Enterprise teams: groups that span organizations

Your company has six organizations in one enterprise. The cloud platform group works in all of them, and every time someone joins that group, an administrator adds them to six organizations, six teams and a Copilot license. When they leave, someone has to remember all of those steps in reverse. **Enterprise teams** exist for exactly this kind of group.

## What an enterprise team is

An enterprise team is a team defined at the **enterprise** level instead of inside one organization. It is a feature of enterprise accounts on **GitHub Enterprise Cloud**. Its members can come from anywhere in the enterprise, and enterprise owners manage the team from the enterprise account: at the top of the enterprise page select **People**, then **Enterprise teams** in the sidebar. Menus change, so check the current documentation if yours looks different.

The idea is simple: define the group once, then use it in many places.

## What you can do with one

According to GitHub's documentation, an enterprise team can be used to:

- **Add its members to organizations.** Assign the team to several organizations and its members become members there. Inside each organization, the organization's administrators can then give the team more access, such as repository roles or organization roles.
- **Grant licenses**, such as Copilot Business, directly from the enterprise to everyone in the team.
- **Grant enterprise roles**, both pre-defined and custom, that give access to enterprise settings.
- **Give ruleset bypass access**, so the team can be listed as allowed to bypass a ruleset.

GitHub is still extending enterprise teams, and some uses are in preview. What a team can be assigned to, and the limits on teams, members and organizations, change over time, so **check the current documentation** before you design around them.

## Managing membership

There are two ways to keep an enterprise team's membership up to date:

| | Managed by hand | Linked to an identity provider group |
|---|---|---|
| Who changes members | Enterprise owners, in the enterprise settings | The identity provider, when the group changes |
| Typical enterprise | Enterprise Cloud with personal accounts | Enterprise Cloud with Enterprise Managed Users |
| Effort | Grows with every joiner and leaver | Follows the company directory |

In an enterprise with **Enterprise Managed Users**, you can link an enterprise team to an identity provider group. When someone is added to the group in the identity provider, they join the team, and through it they gain the organizations, licenses and roles the team carries. When they leave the group, all of that is removed.

Team synchronization for personal accounts (the Microsoft Entra ID and Okta feature for organization teams) is **not** supported for enterprise teams.

## Enterprise teams vs organization teams

| | Enterprise team | Organization team |
|---|---|---|
| Defined in | The enterprise | One organization |
| Managed by | Enterprise owners | Organization owners and team maintainers |
| Reaches | Many organizations | One organization |
| Nested teams | Not supported | Supported |
| Code owners (CODEOWNERS) | Not supported | Supported |
| Team maintainers | Not supported | Supported |
| Secret teams | Not supported | Supported |

Enterprise teams can be mentioned and requested for review on issues and pull requests, but the mention syntax differs from organization teams; check the documentation.

GitHub's own guidance gives the rule of thumb:

- Use an **enterprise team** when the group spans several organizations or the whole enterprise, and enterprise owners should control it.
- Use an **organization team** when the need is inside one organization and that organization's administrators should manage it, especially when you need nested teams, code owners or team maintainers.

The two work together: an enterprise team can put people into an organization, and organization teams there can then shape their day-to-day repository access.

## Worked example

An enterprise has three organizations: `my-org-web`, `my-org-data` and `my-org-tools`.

1. An enterprise owner creates the enterprise team `platform-engineers`, linked to the identity provider group of the same name (the enterprise uses Enterprise Managed Users).
2. The team is assigned to all three organizations, so its members become members of each.
3. The team is given Copilot Business licenses from the enterprise.
4. In `my-org-tools`, the organization owner gives the team the CI/CD admin organization role so it can manage runners there.
5. When a new engineer is added to the group in the identity provider, they receive all of this. When they leave, it is all removed.

Code ownership inside each repository still uses organization teams, because enterprise teams cannot be code owners.

## Try it

Enterprise teams need an enterprise account on GitHub Enterprise Cloud. If you have a trial enterprise:

1. Open your enterprise, go to the **People** area and find **Enterprise teams**.
2. Create a team called `practice-team` and add yourself.
3. Assign it to one organization and check that the organization now lists the team.
4. Clean up: remove the team from the organization and delete `practice-team`.

Without an enterprise, read the enterprise teams page in the GitHub Enterprise Cloud documentation and compare its list of unsupported features with your organization's teams.

## Exam tips

- Enterprise teams are defined and managed at the enterprise level on GitHub Enterprise Cloud; they can span many organizations.
- They can add members to organizations, grant licenses such as Copilot and grant enterprise roles.
- In Enterprise Managed Users enterprises, link them to identity provider groups; team synchronization for personal accounts does not apply to them.
- Need nested teams, team maintainers or CODEOWNERS? Use an organization team.

## Key terms

- **Enterprise team**: a team defined at the enterprise level that can reach many organizations.
- **Organization team**: a team inside one organization.
- **Identity provider group**: a group in the company directory that can drive team membership.
- **Enterprise role**: a role that grants access to enterprise settings.
