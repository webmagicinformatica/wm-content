# Privileged Identity Management: eligible and active assignments, activation settings, approvals and access reviews

An attacker phishes a helpdesk engineer who holds the User Administrator role permanently but needs it an hour a week. Within minutes the attacker resets other admins' passwords. **Privileged Identity Management (PIM)** removes standing access: people hold privileged roles only when they need them, with checks on the way in and an automatic way out.

## Why standing access is risky

A permanent admin role is a permanent target. Every phished password, stolen token or forgotten account that holds it gives an attacker full power at any hour. PIM makes privilege **just-in-time** (only when needed) and **time-bound** (it expires), and it records who used what and why.

PIM needs **Microsoft Entra ID P2** or **Microsoft Entra ID Governance** licences for the users who benefit from it.

## Eligible and active assignments

| Assignment | What it means |
|---|---|
| **Eligible** | The user can activate the role when needed, after meeting its requirements |
| **Active** | The user has the role now, with no activation step |

Either type can be **permanent** or **time-bound**, with a start and end date. The safest pattern is **eligible and time-bound** for people, so access must be activated each time and the eligibility itself ends on a date you chose. Keep **active** assignments for break-glass accounts and the rare service that truly needs it.

## What PIM can protect

- **Microsoft Entra roles**: directory roles such as Global Administrator, User Administrator and Conditional Access Administrator.
- **Azure resource roles**: roles such as Owner, Contributor or User Access Administrator, at **management group, subscription, resource group or resource** scope.
- **PIM for Groups**: just-in-time **membership** or **ownership** of a security group. Use it when a group grants access to many things at once, such as several Azure roles or apps.

## Role settings

Each role has its own settings (**Role settings > Edit**). For Microsoft Entra roles, you need at least the Privileged Role Administrator role to change them.

- **Activation maximum duration**: from 1 to 24 hours. Shorter is safer.
- **On activation, require**: multifactor authentication, or a **Microsoft Entra Conditional Access authentication context**. Plain MFA may not prompt again if the user already did MFA earlier in the session. An authentication context lets a Conditional Access policy demand more at activation, such as a phishing-resistant authentication strength and a compliant device.
- **Require justification** and **require ticket information** on activation. The ticket number is recorded, not checked against a ticket system.
- **Require approval to activate**, with the approvers you choose. Choose at least two specific approvers. If none are chosen, the default approvers are Privileged Role Administrators and Global Administrators.
- **Assignment duration**: allow permanent eligible or active assignments, or require them to expire after a set time.
- **Notifications**: who gets emails when roles are assigned or activated.

## Activating, approving and extending

1. The user opens **Privileged Identity Management > My roles**, finds the eligible role and selects **Activate**.
2. They complete MFA or the authentication context, enter a duration, a justification and, if required, a ticket number.
3. If approval is required, approvers see the request under **Approve requests**, read the justification and approve or deny.
4. The role becomes active for the chosen duration and is removed automatically at the end.

Users can request to **extend** an assignment that is about to expire, or **renew** one that has expired. An administrator approves these requests.

## Access reviews

Eligible assignments can pile up. **Access reviews** ask reviewers to confirm that each person still needs a role or group membership.

- **Reviewers**: selected users, the members themselves (self-review) or managers.
- **Recurrence**: one-time, or recurring, such as quarterly.
- **Auto apply results to resource**: removals happen automatically when the review ends.
- **If reviewers don't respond**: choose **Remove access** for privileged roles, so silence doesn't keep access.

## Alerts and audit history

**PIM alerts** flag risky configurations, for example:

- there are too many Global Administrators;
- roles are being assigned outside of Privileged Identity Management;
- administrators aren't using their privileged roles;
- roles don't require multifactor authentication for activation.

**Resource audit** and **My audit** show every assignment, activation and approval, with justifications. Send the Microsoft Entra audit logs to a Log Analytics workspace to keep them longer and alert on them.

## Worked example

Contoso has six permanent Global Administrators. The security engineer:

1. Converts five of them to **eligible**, ending in 12 months, and keeps two cloud-only break-glass accounts active and excluded from Conditional Access.
2. Sets Global Administrator activation to **2 hours**, requiring an authentication context linked to a policy that demands phishing-resistant MFA, plus justification and approval by two named approvers.
3. Makes the Owner role on the production subscription eligible-only for the platform team.
4. Creates a **quarterly access review** of both roles, with **Remove access** if reviewers don't respond.

When an admin activates Global Administrator to fix a sign-in problem, the approvers see the reason, approve, and the role drops off two hours later. The "too many Global Administrators" alert clears.

## Try it

You need a test tenant with Entra ID P2 or a trial.

1. In the Microsoft Entra admin center, open **ID Governance > Privileged Identity Management > Microsoft Entra roles > Roles**; select **Security Reader**.
2. Open **Role settings > Edit**. Set the activation maximum to 1 hour and require justification. Select **Update**.
3. Select **Add assignments**, choose a test user, set **Assignment type** to **Eligible** and an end date one week away.
4. Sign in as the test user, open **My roles**, activate Security Reader with a justification, and check that the role appears under **Active assignments**.
5. Check the activation in **Resource audit**.
6. Clean up: remove the test user's assignment and restore the role settings you changed.

## Exam tips

- "Just-in-time", "time-bound" or "approval before using a role" points to **PIM** with **eligible** assignments.
- PIM covers Entra roles, Azure resource roles at any scope, and **PIM for Groups** membership or ownership.
- To demand phishing-resistant MFA at activation, use **Conditional Access authentication context** with an authentication strength.
- Access reviews with **auto apply** and **Remove access** on no response clean up unused privilege.

## Key terms

- **Eligible assignment**: a role the user can activate when needed.
- **Active assignment**: a role the user holds now.
- **Activation**: the just-in-time step that turns eligibility into a time-limited role.
- **Authentication context**: a label a Conditional Access policy targets to demand stronger checks.
- **Access review**: a scheduled check that people still need their access.
