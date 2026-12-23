# Authentication methods: single sign-on, multifactor authentication and passwordless

An accountant signs in to email, the payroll app, a file share and the Azure portal, each with its own password. She reuses one password everywhere because remembering five is hard. One phishing email captures it, and an attacker is in all five systems. Three authentication ideas fix this story: **single sign-on**, **multifactor authentication** and **passwordless** sign-in.

## Authentication and authorisation

- **Authentication (AuthN)** proves **who you are**: "you are Priya".
- **Authorisation (AuthZ)** decides **what you can do** once you are known: "Priya can read the payroll reports".

Authentication always comes first. Microsoft Entra ID handles authentication for Azure; Azure RBAC and app permissions handle authorisation.

## Single sign-on (SSO)

**Single sign-on** lets a user sign in **once** and then use **many applications** without signing in again.

- Users have **one identity and one strong credential** to remember instead of many weak ones.
- When someone leaves, IT disables **one account**, and access to every connected app ends.
- Fewer passwords also means fewer password-reset calls.

SSO is only as safe as the first sign-in, which is why it goes together with MFA.

## Multifactor authentication (MFA)

**Multifactor authentication** asks for **two or more** kinds of evidence (factors):

| Factor | Examples |
|---|---|
| **Something you know** | A password or PIN |
| **Something you have** | A phone with the Microsoft Authenticator app, a security key |
| **Something you are** | A fingerprint or face scan |

A stolen password alone is no longer enough, so MFA blocks most attacks that rely on stolen or guessed passwords.

**Microsoft Entra multifactor authentication** provides MFA with options such as Authenticator app notifications and codes, hardware or software tokens, and (as weaker fallbacks) SMS and voice calls. **Security defaults** turn on basic MFA for everyone in a tenant at no cost. Microsoft now also **requires MFA** for signing in to the Azure portal and other Azure management tools.

## Passwordless authentication

Passwords are the weakest link: they can be guessed, reused and phished. **Passwordless** methods remove the password from the sign-in, while still using more than one factor. They are both **more secure** and **more convenient**:

- **Windows Hello for Business:** sign in to a Windows PC with a PIN or biometrics tied to that device.
- **Microsoft Authenticator app:** approve a sign-in on your phone, confirmed with your fingerprint, face or PIN.
- **FIDO2 security keys and passkeys:** a hardware key or a passkey on your device that proves your identity with public-key cryptography and resists phishing.

## A worked example

The accountant's company changes three things:

1. **SSO** through Microsoft Entra ID: one sign-in reaches email, payroll, the file share and the Azure portal.
2. **MFA** for every user: a captured password is now useless without her phone.
3. **Passwordless** with the Authenticator app and Windows Hello for Business: there is no password left to phish.

## Try it

1. Sign in to your own Microsoft account security page and look at the **sign-in options** offered (for example the Authenticator app or a passkey).
2. If you manage a test tenant, open **Microsoft Entra ID > Security > Authentication methods** in the Azure portal to see which methods are allowed.
3. Change nothing you don't own.

## Exam tips

- **Authentication** = who you are; **authorisation** = what you can do.
- **SSO** = one sign-in for many apps.
- **MFA** = two or more of something you know, have and are.
- **Passwordless** = Windows Hello for Business, Microsoft Authenticator, FIDO2 keys and passkeys: highest security and convenience.

## Key terms

- **Factor**: one kind of evidence of identity.
- **Security defaults**: a free Microsoft Entra setting that turns on basic MFA and other protections.
- **FIDO2**: an open standard for phishing-resistant, passwordless sign-in.
- **Passkey**: a FIDO credential stored on a device or in an authenticator.
