# Lab: Require phishing-resistant MFA in report-only mode and make a role eligible in PIM

**Goal:** build a Conditional Access policy that requires phishing-resistant MFA for a pilot group, test it safely in report-only mode, and replace standing access with an eligible role in Privileged Identity Management (PIM).

**Where and cost:** the Microsoft Entra admin center and the Azure portal, in a test tenant where you are Global Administrator. About 30 minutes. Conditional Access needs Microsoft Entra ID P1, and PIM needs P2 (or a suite that includes it). If your test tenant has neither, start a Microsoft Entra ID P2 trial from **Entra ID > Overview > Licenses** or the Microsoft 365 admin center; trials end on their own. Do not do this lab in a production tenant.

**Before you start:** the `rg-sc500-labs` resource group from the first lab exists, and you know your tenant's domain (for example `contoso.onmicrosoft.com`). If security defaults are still on in the test tenant, leave them on: the policy in this lab is created in report-only mode, and new test users are asked to register MFA at first sign-in.

## Create the test users and group

1. Open the [Microsoft Entra admin center](https://entra.microsoft.com) and go to **Entra ID > Users > All users > New user > Create new user**.
2. Create `sc500-admin`: **User principal name:** `sc500-admin@<your domain>`, **Display name:** `SC500 Admin`, select **Auto-generate password**, and copy the password. Select **Review + create > Create**.
3. Repeat for `sc500-user` (`SC500 User`).
4. Go to **Entra ID > Groups > All groups > New group**: **Group type:** Security, **Group name:** `SC500-Pilot`, **Members:** add `SC500 User`. Select **Create**.

## Enable the methods for the pilot group

5. Go to **Entra ID > Authentication methods > Policies**.
6. Select **Microsoft Authenticator**. If it is already enabled for **All users**, leave it as it is. Otherwise set **Enable** to on, and under **Include** choose **Select groups > Add groups > SC500-Pilot**. Select **Save**.
7. Select **Passkey (FIDO2)** and do the same: leave it if it already targets **All users**, or enable it for `SC500-Pilot`, and select **Save**. Don't narrow a method that already targets all users, or everyone else loses it.

## Look at the authentication strength

8. Go to **Entra ID > Authentication methods > Authentication strengths**.
9. Open the built-in **Phishing-resistant MFA** strength and read its allowed method combinations: passkeys (FIDO2), Windows Hello for Business or platform credential, and certificate-based authentication (multifactor). Push notifications and SMS are not in the list, because a user can be tricked into approving them.

## Create the policy in report-only mode

10. Go to **Entra ID > Conditional Access > Policies > New policy**.
11. **Name:** `CA-SC500 require phishing-resistant MFA`.
12. **Users:** **Include > Select users and groups > Users and groups** and choose `SC500-Pilot`.
13. **Target resources:** **Include > All resources** (formerly "All cloud apps").
14. **Grant:** **Grant access**, tick **Require authentication strength** and choose **Phishing-resistant MFA**. Select **Select**.
15. **Enable policy:** **Report-only**. Select **Create**.

Report-only evaluates the policy at every sign-in and logs the result, but it never blocks anyone.

## Test with the What If tool

16. On **Conditional Access > Policies**, select **What If**.
17. **User or workload identity:** `SC500 User`. **Target resources:** select **Office 365**. Leave the other conditions as they are (any location, any device).
18. Select **What If**. Under **Policies that will apply**, find `CA-SC500 require phishing-resistant MFA` with the state **Report-only** and the grant control listed.

## Make a role eligible in PIM

19. In the Entra admin center, go to **ID Governance > Privileged Identity Management > Azure resources** (or search for **Privileged Identity Management** in the Azure portal). If your subscription isn't listed, select **Discover resources** and manage it.
20. In the **Subscriptions** list choose your lab subscription, then in **Resource groups** choose `rg-sc500-labs`, and select **Select** to open the resource group's PIM page.
21. Under **Manage**, select **Roles > + Add assignments**. **Select role:** `Reader`. **Select member(s):** `SC500 Admin`. Select **Next**.
22. On the **Settings** tab, set **Assignment type** to **Eligible** and the end date to one day from now. Select **Assign**.

## Tighten the role settings

23. On the same resource group's PIM page, select **Settings**, find the **Reader** role and select **Edit**.
24. On the **Activation** tab, set **Activation maximum duration (hours)** to `1` and tick **Require justification on activation**. Note whether **Azure MFA** is required on activation; if it is, SC500 Admin will be asked to register Microsoft Authenticator when activating, so make sure step 6 left Authenticator available to that user (add SC500 Admin to `SC500-Pilot` if you targeted the group). Select **Update**.

## Activate the role as the admin

25. Open a private browser window, sign in to the [Azure portal](https://portal.azure.com) as `sc500-admin@<your domain>` and set a new password when asked.
26. Open **Privileged Identity Management > My roles > Azure resources**. On the **Eligible assignments** tab, select **Activate** next to Reader on `rg-sc500-labs`.
27. Enter a justification such as `Lab test`, keep the duration at 1 hour or less, and select **Activate**.
28. After a minute, the **Active assignments** tab shows the role with an end time about one hour away.

## Check your work

- The What If result lists `CA-SC500 require phishing-resistant MFA` as **Report-only** for SC500 User.
- PIM shows SC500 Admin's Reader role on `rg-sc500-labs` as **Active**, ending in about one hour.

## Clean up

1. **Conditional Access > Policies:** delete `CA-SC500 require phishing-resistant MFA`.
2. **PIM > Azure resources > rg-sc500-labs > Assignments:** remove SC500 Admin's eligible and active Reader assignments, and set the Reader role settings you changed back to their previous values.
3. **Users:** delete `sc500-admin` and `sc500-user`. **Groups:** delete `SC500-Pilot`.
4. If you enabled Microsoft Authenticator or Passkey (FIDO2) only for this lab, set them back to their previous state.
5. If you started a Microsoft Entra ID P2 trial, note its end date; it ends on its own.
