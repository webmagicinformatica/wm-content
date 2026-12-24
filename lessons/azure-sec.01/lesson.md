# Authentication methods in Microsoft Entra ID: the authentication methods policy, MFA, passkeys and authentication strengths

A finance user types a password into a fake sign-in page and approves the push prompt that follows. The account had MFA and was still taken over, because the method could be relayed. You need the right methods switched on for the right people, and a rule that sensitive access accepts only methods that can't be phished.

## The authentication methods policy

In the Microsoft Entra admin center, **Entra ID > Authentication methods > Policies** is the single place to decide which methods each group may register and use. Each method has two tabs:

- **Enable and Target**: turn the method on for all users or selected groups, and exclude groups.
- **Configure**: method-specific options, such as passkey profiles or Authenticator features.

The methods include **Passkey (FIDO2)**, **Microsoft Authenticator**, **certificate-based authentication**, **Temporary Access Pass**, **hardware OATH tokens**, **third-party software OATH tokens**, **SMS**, **voice call** and **email OTP**. A new tenant has every method off in this policy. **Windows Hello for Business** is set up through device management, such as Intune, rather than as a switch here, but it counts as a strong method everywhere.

### Legacy settings are gone

Older tenants also set methods in the legacy **per-user MFA** settings and the **self-service password reset (SSPR)** methods page. Microsoft set a deadline of **30 September 2025** to migrate both into the authentication methods policy. With **Migration Complete**, only the new policy applies (SSPR security questions stay on the old page).

Per-user MFA ("enabled" and "enforced" states on each user) is also legacy. Enforce MFA with **Conditional Access** instead.

### Security defaults or Conditional Access

**Security defaults** is a free, one-switch baseline: every user registers for MFA and legacy authentication is blocked. It suits tenants without Microsoft Entra ID P1. When you have P1 and build Conditional Access policies, **turn security defaults off**; the two are not used together.

## Phishing-resistant methods

A method is phishing-resistant when it is bound to the real sign-in site, so a fake page can't relay it.

| Method | Notes |
|---|---|
| **Passkeys (FIDO2)** | On a security key, device-bound in Microsoft Authenticator, or synced by a passkey provider |
| **Windows Hello for Business** | Key tied to the user's Windows device |
| **Certificate-based authentication** | A smart card or certificate, set as multifactor |

**Passkey profiles** in the Passkey (FIDO2) settings let you apply different rules to different groups: passkey type (device-bound or synced), **enforce attestation**, and allow or block models by their **AAGUID**. A common pattern is device-bound passkeys with attestation for admins, and synced or device-bound passkeys for everyone else. Synced passkeys can't be attested, so Microsoft treats them as phishing-resistant but with the posture of an unattested authenticator. Passkeys need no extra licence.

**Microsoft Authenticator** push notifications use **number matching**: the user types the number shown on the sign-in screen. **Additional context** shows the app name and location in the prompt. Both make push fatigue attacks harder, but push is still not phishing-resistant.

## Temporary Access Pass

A **Temporary Access Pass (TAP)** is a time-limited passcode an admin issues. It lets a new user sign in without a password and register a passkey or Authenticator, or lets someone who lost their device recover. You set its lifetime and whether it is one-time use, within the limits in the TAP policy. It satisfies MFA but is not passwordless or phishing-resistant strength, so use it only to bootstrap stronger methods.

## Authentication strengths

An **authentication strength** is a list of allowed method combinations, used as the **Require authentication strength** grant control in Conditional Access. There are three built-in strengths:

| Strength | What it accepts |
|---|---|
| **Multifactor authentication strength** | Any MFA combination, including password plus SMS or push |
| **Passwordless MFA strength** | Passwordless MFA, such as Authenticator phone sign-in or passkeys |
| **Phishing-resistant MFA strength** | Passkeys (FIDO2), Windows Hello for Business or platform credential, and multifactor certificate-based authentication |

You can also create **custom strengths**, such as passkeys from one security key model. A policy can't combine **Require multifactor authentication** with **Require authentication strength**. A strength only accepts methods the methods policy allows the user.

## Registration and reporting

Users register in the **combined security info registration** experience (**My Sign-Ins > Security info**). A **registration campaign** prompts users at sign-in to set up Microsoft Authenticator. **Authentication methods > Activity** shows who registered and uses which methods, so you can find SMS users before you raise the bar.

## Worked example

Contoso wants phishing-resistant sign-in for its administrators.

1. In **Passkey (FIDO2)**, a passkey profile allows device-bound passkeys with attestation enforced, targeted at the group **Admins**.
2. **Temporary Access Pass** is enabled for Admins, one-time use. Each admin gets a TAP, signs in, and registers a passkey in Microsoft Authenticator or on a security key.
3. The activity report confirms every admin has a passkey.
4. A Conditional Access policy targets admin roles with the grant control **Require authentication strength: Phishing-resistant MFA strength**, in report-only mode first, then on. Emergency access accounts are excluded.

A fake page can now capture an admin's password, but not a sign-in that works.

## Try it

Use a test tenant, never production.

1. In the Microsoft Entra admin center, open **Entra ID > Authentication methods > Policies** and note which methods are on.
2. Open **Temporary Access Pass**, enable it for a test group that contains one test user, and save.
3. Open the test user, select **Authentication methods > Add authentication method > Temporary Access Pass**, and create a one-time pass.
4. In a private browser window, sign in as the test user with the pass and register a passkey or Microsoft Authenticator at **Security info**.
5. Clean up: delete the test user's TAP and registered method, and turn the TAP policy back off if you enabled it only for this test.

## Exam tips

- "Enable a method for one group" points to the **authentication methods policy**, not per-user MFA.
- "Require phishing-resistant MFA for admins" points to a Conditional Access policy with the **Phishing-resistant MFA strength**.
- A **Temporary Access Pass** onboards passwordless users and recovers lost access; it doesn't meet passwordless or phishing-resistant strength.
- Security defaults are for tenants without P1; turn them off before relying on Conditional Access.

## Key terms

- **Authentication methods policy**: the per-group switchboard for sign-in and SSPR methods.
- **Passkey (FIDO2)**: a phishing-resistant credential bound to the real site.
- **Temporary Access Pass**: a time-limited passcode for onboarding and recovery.
- **Authentication strength**: the allowed method combinations a Conditional Access policy requires.
