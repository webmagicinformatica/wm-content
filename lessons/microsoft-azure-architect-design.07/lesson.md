# Identity governance: access reviews, entitlement management, PIM and lifecycle workflows

Priya joined as a developer three years ago, moved to the data team last year and is now a manager. She still has her developer access, her data access, and Owner on a subscription someone gave her "for a week". Nobody removed anything, because nobody was asked to. Identity governance is the set of controls that grants access on purpose, reviews it regularly and removes it when it's no longer needed.

## The identity lifecycle

Every identity goes through **joiner, mover and leaver** stages. Governance makes each stage deliberate:

- **Joiner:** the right access on day one, no more.
- **Mover:** new access for the new role, and old access removed.
- **Leaver:** everything removed on the last day.

**Microsoft Entra ID Governance** provides the tools. Most of them need **Microsoft Entra ID P2** or the **Microsoft Entra ID Governance** licence; check the current licensing documentation.

## Lifecycle workflows

**Lifecycle workflows** automate joiner, mover and leaver tasks based on attributes from the HR system or Microsoft Entra ID, such as the employee hire date or leave date: enable the account and send a temporary access pass before the start date, add the user to groups, or remove all group memberships and licences on the last day.

## Entitlement management

**Entitlement management** bundles access into **access packages**: a set of groups, applications and SharePoint sites that a role needs, with **policies** that say:

- who can request it (internal users, a connected partner organisation, anyone),
- who approves it (a manager, a sponsor, several stages),
- how long it lasts (for example 90 days) and whether it can be extended,
- whether it needs an access review.

When the assignment expires, access is removed automatically. For partners, **connected organisations** let external users request packages; guest accounts can be removed when their last package ends.

## Access reviews

**Access reviews** ask reviewers to confirm who still needs access to a group, an application, an access package or a privileged role. Reviewers can be the resource owner, the user's manager, the users themselves, or selected people. Reviews can recur (for example quarterly), and you choose what happens when access is denied or nobody responds: remove it, keep it, or apply recommendations based on sign-in activity.

## Privileged Identity Management (PIM)

**Privileged Identity Management** replaces permanent admin rights with **eligible** assignments. An eligible user **activates** the role only when needed, for a limited time, with requirements such as:

- multifactor authentication,
- a justification or ticket number,
- approval by another person.

PIM works for **Microsoft Entra roles** (such as Global Administrator), **Azure roles** (such as Owner on a subscription) and **PIM for Groups** (membership or ownership of a group). It sends alerts, keeps an audit history and supports access reviews of privileged roles.

## Choosing the right feature

| Requirement | Feature |
|---|---|
| "Administrators get rights only when they need them" | PIM eligible assignments |
| "Partners lose access automatically after 90 days" | Access package with an expiry |
| "Managers confirm every quarter who still needs the finance app" | Recurring access review |
| "Accounts are enabled on the hire date and cleaned up on the last day" | Lifecycle workflows |
| "Remove guests who haven't signed in for months" | Access review of guests with inactivity recommendations |

## Worked example

For Priya's company: **lifecycle workflows** handle joiners and leavers from the HR feed; each team's access becomes an **access package** that movers request and that expires; a quarterly **access review** of every access package and of guests; and **PIM** for Owner on production subscriptions and for Global Administrator, with MFA, justification and approval. Next time Priya changes role, her old package expires and the review would catch anything left behind.

## Try it

1. In the Microsoft Entra admin center, open **ID Governance** and look at **Entitlement management > Access packages**, **Access reviews** and **Privileged Identity Management**.
2. In PIM, open **Azure resources** and see which roles on your subscription are permanent.
3. Write down one role you would make eligible, with its activation time and requirements.
Nothing to clean up if you only looked. Some features need a P2 or ID Governance licence, and lifecycle workflows need the Microsoft Entra ID Governance licence specifically; a trial may be available.

## Exam tips

- "Just-in-time", "time-limited" or "requires approval to elevate" points to PIM.
- "Request access with approval and an expiry" points to entitlement management access packages.
- "Recertify", "attest" or "confirm periodically" points to access reviews.
- Joiner and leaver automation from HR dates points to lifecycle workflows.

## Key terms

- **Eligible assignment:** a role a user can activate when needed, instead of holding it permanently.
- **Access package:** a bundle of resources with request, approval and expiry policies.
- **Access review:** a recurring check that people still need their access.
- **Lifecycle workflow:** an automated set of tasks for joiners, movers and leavers.
