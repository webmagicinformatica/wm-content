# Conditional Access policies in practice: assignments, conditions, grant and session controls, report-only and What If

You turn on a policy that requires a compliant device for every app. Ten minutes later the help desk is busy, and your own admin account can't sign in. Every sign-in passes through Conditional Access, so design it carefully, test before it enforces, and keep a way back in.

## A policy is if-then

A Conditional Access policy is an if-then statement, evaluated after the user's first authentication.

**If** (assignments and conditions):

- **Users, agents or workload identities**: users, groups, directory roles, guests, and single-tenant service principals. Include broadly and exclude narrowly.
- **Target resources**: apps (or **All resources**), user actions such as registering security info, and **authentication contexts** that apps or Privileged Identity Management can request.
- **Network**: named locations, such as trusted IP ranges or countries.
- **Conditions**: user risk, sign-in risk, insider risk, device platforms, client apps (for example, legacy authentication clients), filter for devices and authentication flows (such as device code flow).

**Then** (access controls): block access, or grant access with requirements, plus session controls.

All policies that apply are combined. Every requirement from every matching policy must be met, and a single **Block** wins over any grant.

## Grant controls

| Control | Typical use |
|---|---|
| **Block access** | Legacy authentication, risky countries |
| **Require multifactor authentication** | Baseline for all users |
| **Require authentication strength** | Phishing-resistant MFA for admins |
| **Require device to be marked as compliant** | Intune-managed devices only |
| **Require Microsoft Entra hybrid joined device** | Domain-joined Windows devices |
| **Require app protection policy** | Intune app protection on mobile apps |
| **Require password change** | High user risk, password users |
| **Require risk remediation** | High user risk, password and passwordless users |

With several controls you choose **Require all the selected controls** (the default) or **Require one of the selected controls**. The older **Require approved client app** control was retired in early 2026; new policies use **Require app protection policy**.

## Session controls

Session controls shape what happens after sign-in:

- **Sign-in frequency**: how often the user must sign in again, or **Every time**.
- **Persistent browser session**: whether the browser stays signed in after it is closed.
- **Use app enforced restrictions**: limited, browser-only experiences in SharePoint Online and Exchange Online on unmanaged devices.
- **Use Conditional Access App Control**: route the session through Microsoft Defender for Cloud Apps to monitor or block downloads.
- **Customize continuous access evaluation**: CAE lets resources react quickly to events such as a disabled account or a changed location, instead of waiting for the token to expire.
- **Require token protection for sign-in sessions**: binds the session token to the device so a stolen token can't be replayed elsewhere.

## Named locations

**Named locations** are IP ranges or countries. Mark office egress ranges as **trusted**, or block countries where you have no staff. Location alone is a weak signal, because VPNs exist; combine it with other controls.

## Risk-based policies

**Microsoft Entra ID Protection** scores two kinds of risk:

- **Sign-in risk**: how likely this sign-in isn't the real user (for example, an anonymous IP address or impossible travel). A typical policy requires MFA when sign-in risk is medium or high.
- **User risk**: how likely the account itself is compromised (for example, leaked credentials). A typical policy for high user risk requires **Require password change** or the newer **Require risk remediation**, which also covers passwordless users and sets **sign-in frequency: Every time**.

The **risky users** and **risk detections** reports let you confirm compromise or dismiss risk.

**Licensing**: Conditional Access needs **Microsoft Entra ID P1**; risk conditions need **P2**; policies for service principals need Workload Identities Premium.

## Deploying safely

1. **Start from a template**. The Conditional Access templates cover common policies, such as requiring MFA for admins or blocking legacy authentication.
2. **Use report-only mode**. The policy is evaluated and logged but not enforced. Check the **Report-only** results in the sign-in logs and the insights workbook.
3. **Use the What If tool**. Enter a user, app, platform, location and risk, and it lists which policies would apply and why.
4. **Exclude emergency access accounts**. Keep two cloud-only break-glass accounts, excluded from every policy, with strong credentials stored safely. Alert on any sign-in by them.
5. **Turn the policy on** and watch the sign-in logs.

Microsoft also creates **Microsoft-managed policies** in some tenants, such as requiring MFA for admin portals. They start in report-only mode and can later be switched on by Microsoft, so review them early and check the current documentation for their schedule.

## Worked example

Contoso wants MFA everywhere and stricter rules for risky sign-ins. The admin creates:

| Policy | Assignments | Controls |
|---|---|---|
| CA01 Block legacy auth | All users; client apps: legacy | Block |
| CA02 MFA for all | All users, all resources | Require MFA |
| CA03 Risky sign-in | All users; sign-in risk medium and high | Require MFA, sign-in frequency Every time |

Each policy excludes the two break-glass accounts and starts in report-only. The What If tool shows that a user signing in from an anonymous IP address gets CA02 and CA03. After a week of clean report-only results, the admin switches them on.

## Try it

You need a test tenant with Entra ID P1 or a trial.

1. In the Microsoft Entra admin center, open **Entra ID > Conditional Access > Policies > New policy**.
2. Name it `CA-test-MFA`. Include a test group, exclude your break-glass account, and target **All resources**.
3. Under **Grant**, select **Require multifactor authentication**. Set **Enable policy** to **Report-only** and create it.
4. Open **What If**, choose a test user, and confirm the policy appears under policies that would apply.
5. Sign in as the test user, then open the sign-in log entry and its **Report-only** tab.
6. Clean up: delete `CA-test-MFA`.

## Exam tips

- Multiple matching policies all apply; **Block** beats grant.
- "Test without affecting users" points to **report-only**; "which policies apply to this user" points to **What If**.
- Risk conditions need **P2**. High user risk calls for a password change or risk remediation; risky sign-ins call for MFA.
- Always exclude emergency access accounts and monitor their sign-ins.

## Key terms

- **Assignments**: who, what resource and which network a policy targets.
- **Grant control**: what a user must satisfy to get in.
- **Session control**: limits that apply after sign-in.
- **Report-only mode**: evaluate and log without enforcing.
- **Break-glass account**: a cloud-only emergency access account excluded from policies.
