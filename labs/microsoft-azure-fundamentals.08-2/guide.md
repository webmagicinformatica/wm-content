# Lab: Create a user and group in Microsoft Entra ID and require MFA at sign-in

## Goal

Work with identity, the first layer of Zero Trust: create a test user and a group in Microsoft Entra ID, check that security defaults require multifactor authentication (MFA), sign in as the user and register Microsoft Authenticator, then look at Conditional Access and Microsoft Defender for Cloud's secure score.

## Where and cost

- **Where:** your own Azure subscription's Microsoft Entra tenant, in the Microsoft Entra admin center (entra.microsoft.com) and the Azure portal, plus the Microsoft Authenticator app on your phone.
- **Time:** about 25 minutes.
- **Cost:** nothing. Users, groups, security defaults and the free view of Defender for Cloud have no charge.

## Before you start

Use the account that created the Azure subscription: it's a Global Administrator of the tenant. Install **Microsoft Authenticator** on your phone. Use a private (incognito) browser window for the test user so your own session isn't affected. Watch the lessons on authentication methods, Conditional Access and Zero Trust in this section.

## Create a user and a group

1. Open https://entra.microsoft.com. Select **Entra ID > Users > All users** > **+ New user** > **Create new user**.
2. Enter:
   - **User principal name:** `az900-learner` (the domain after `@` is filled in for you, such as `yourname.onmicrosoft.com`)
   - **Display name:** `AZ900 Learner`
   - Keep **Auto-generate password** ticked and copy the password shown.
3. Select **Review + create** > **Create**.
4. Select **Entra ID > Groups > All groups** > **New group**. Set **Group type:** **Security**, **Group name:** `AZ900 Readers`, then under **Members** select **No members selected**, add `AZ900 Learner` and select **Create**.

Groups are how you give access at scale: you assign a role to the group once, and everyone added later gets it.

## Check security defaults

5. Select **Entra ID > Overview > Properties**, then **Manage security defaults**. Tenants are normally created with **Security defaults** **Enabled**: every user must register for MFA when they next sign in, administrators must use MFA every time, anyone using the Azure portal, CLI or PowerShell must use MFA, and legacy sign-in protocols that can't do MFA are blocked. Leave it enabled and close the pane.

## Sign in as the user and register MFA

6. In a private browser window, open https://portal.azure.com and sign in as `az900-learner@<your domain>` with the temporary password.
7. Set a new password when asked. Then a **More information required** (or **Let's keep your account secure**) page appears: that's security defaults requiring MFA registration.
8. Follow the steps to add **Microsoft Authenticator**: scan the QR code with the app, then approve the test notification (enter the number shown, if asked).
9. Finish signing in. The portal opens, but the user sees no subscriptions or resources: being able to sign in (authentication) isn't the same as having access (authorisation). Access comes from Azure RBAC, as in the RBAC lab.
10. Close the private window.

## Look at passwordless options and Conditional Access

11. Back in the Entra admin center as yourself, open **Entra ID > Authentication methods > Policies**. Read the methods you can enable, including **Passkey (FIDO2)** and **Microsoft Authenticator** (passwordless sign-in). Windows Hello for Business is another passwordless option, set up on Windows devices. Passwordless methods are both easier to use and harder to phish than passwords.
12. Open **Entra ID > Conditional Access**. Read **Overview** and the policy templates: Conditional Access applies "if this, then that" rules, such as requiring MFA for admins, blocking sign-ins from risky locations or requiring a compliant device. It needs Microsoft Entra ID P1 or P2, so on a free tenant you can only look; security defaults are the free baseline.

## Look at Defender for Cloud

13. In the Azure portal, search for `Microsoft Defender for Cloud` and open **Overview**. Read your **Secure score** and select **Recommendations**. The free foundational tier checks your resources against the Microsoft cloud security benchmark and suggests fixes; paid plans add threat protection for servers, storage, databases and more.
14. Write down how this lab touched three layers of defence in depth: identity (MFA), access (no RBAC role, so no resources) and security posture (Defender for Cloud).

## Check your work

- `AZ900 Learner` exists, is a member of `AZ900 Readers`, and has Microsoft Authenticator registered (its **Authentication methods** page lists it).
- You can explain the difference between authentication and authorisation, and between security defaults and Conditional Access.

## Clean up

15. Delete the group (**Groups > AZ900 Readers > Delete**) and the user (**Users > AZ900 Learner > Delete**). In the Authenticator app, remove the `az900-learner` account. Deleted users stay under **Deleted users** for 30 days unless you delete them permanently there.

## Troubleshooting

- **No MFA registration prompt:** security defaults may be off in your tenant (for example, if it has Conditional Access policies instead). Open **My sign-ins** (https://mysignins.microsoft.com/security-info) as the user and add Authenticator there.
- **You can't create users:** you're not an administrator of this tenant. Sign in with the account that created the subscription.
- **The temporary password doesn't work:** reset it from the user's **Overview** > **Reset password**.
