# GH-100 question patterns: GHEC or GHES, enterprise or organization, and the traps

"Your company runs GitHub Enterprise Server. A support engineer asks for logs from the last two days. What do you provide?" If you skim past the words "Enterprise Server", the question looks like it is about the audit log. It is really about support bundles, which only exist on Server. Many GH-100 questions work this way: a few words decide the answer, and the wrong options are right in a slightly different setup. This page shows the patterns to read for and the traps that appear again and again.

## Pattern 1: read for the deployment first

Before you read the options, find out where the scenario lives:

- **GitHub Enterprise Cloud (GHEC) or GitHub Enterprise Server (GHES)?** The Management Console, support bundles, `ghe-` commands, LDAP and CAS, and `actions-sync` belong to Server. Enterprise Managed Users, GHE.com data residency, audit log streaming and Azure private networking belong to Cloud.
- **Enterprise Managed Users (EMU) or personal accounts?** With EMU, accounts come from the identity provider through SCIM, managed users cannot contribute outside the enterprise, and team synchronization is not used. With personal accounts, SAML SSO links each account to a corporate identity, and members authorize classic tokens and SSH keys.

An option can be a correct fact about Cloud and still be the wrong answer for a Server question.

## Pattern 2: read for the level

| Level | What it decides | Clue words |
|---|---|---|
| Enterprise | Policies for every organization, enterprise teams, licensing, streaming | "all organizations", "across the company" |
| Organization | Member privileges, organization roles, organization secrets, runner groups | "the organization", "every repository in" |
| Repository | Repository roles, rulesets on one repository, repository and environment secrets | "this repository", "one team's project" |

Also check whether a setting is **enforced from above**. If an enterprise policy is enforced, an organization owner cannot change that setting, so an answer that says "ask the organization owner to change it" is wrong.

## Pattern 3: least privilege and the simplest built-in feature

When two options would both work, the exam usually prefers:

- the role that gives **only what is needed** (security manager rather than owner, triage rather than write, billing manager rather than owner);
- the **built-in feature** over a custom script (SCIM instead of a nightly sync script, a ruleset instead of a webhook that reverts pushes, a security configuration instead of enabling features repository by repository);
- **short-lived credentials** over long-lived ones (a GitHub App or OIDC rather than a stored personal access token).

## The traps

| The trap | The fact |
|---|---|
| Team synchronization in an EMU enterprise | EMU uses SCIM groups connected to teams; team synchronization is not used |
| Enterprise-level Actions secrets | They do not exist. Actions secrets live at organization, repository and environment level |
| Generating a support bundle on Enterprise Cloud | Support bundles are a GHES tool. On Cloud you give times, request IDs and screenshots |
| "The enterprise owner can already see every repository" | Enterprise owners set policies but do not automatically see repository contents |
| A personal access token for automation | Use a GitHub App or `GITHUB_TOKEN`; a person's token leaves with the person |

Sample stems with the deciding words in bold:

1. "An enterprise that uses **managed users** wants team membership to follow Entra groups." The answer is SCIM groups, not team synchronization.
2. "Three of fifty repositories in **one organization** need the same Actions secret." The answer is an organization secret with selected repositories, not an enterprise secret.
3. "Your **GitHub Enterprise Cloud** enterprise has a sign-in problem. What do you send Support?" Not a support bundle.
4. "The **enterprise owner** needs to review code in one repository." They must first add themselves to the organization, for example as an owner.
5. "A nightly job **creates issues** in many repositories." A GitHub App, not a personal access token.

## Multiple-answer and interactive items

The exam may include interactive components as well as single-choice questions. For any item:

1. Read the stem twice and underline the requirement: the deployment, the level and the limit (least privilege, lowest effort, no stored secrets).
2. Read every option before choosing, even if the first one looks right.
3. Eliminate options that belong to the other deployment or the wrong level.
4. For "choose two" items, check each option on its own against the stem. Two options that are each half right do not make a full answer.

For a deeper method, see answering scenario questions with keywords and elimination.

## Find your weak domains

- Take the free practice assessment on Microsoft Learn early, and again near the end of your study.
- Take the two full mock exams under time pressure, then review every question, including the ones you guessed.
- Group your mistakes by domain. The domain with the highest weight, secure software development and compliance, deserves the most time.

## Worked example

"A company on GitHub Enterprise Server wants its self-hosted runners to use an action from github.com. The server has no internet connection." Read for the deployment: Server. Read the limit: no internet. GitHub Connect needs a connection, so the answer is to copy the action with the `actions-sync` tool. An option about Azure private networking is a Cloud feature and can be eliminated at once.

## Try it

1. Take five questions from a quiz you already did. For each one, write the deployment, the level and the limit in the stem.
2. For every wrong option, write which setup it would be right in.
3. Add any trap you fell into to your gap list.

## Exam tips

- Decide Cloud or Server and EMU or personal accounts before you read the options.
- Find the level in the stem, and check whether a policy is enforced from above.
- Prefer least privilege, the built-in feature and short-lived credentials.
- Team sync with EMU, enterprise Actions secrets and Cloud support bundles are always wrong.
- Read every option, then eliminate by deployment and level.

## Key terms

- **Stem**: the question text before the options.
- **Distractor**: a wrong option written to look right.
- **Level**: enterprise, organization or repository, where a setting is made.
- **Enforced policy**: a setting fixed at a higher level that lower levels cannot change.
