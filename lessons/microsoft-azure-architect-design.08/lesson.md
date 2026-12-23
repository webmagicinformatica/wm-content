# Recommending an authentication solution: Microsoft Entra ID, MFA, passwordless and Conditional Access

A phishing email reaches 500 employees. Twelve type their password into a fake page. With passwords alone, that's twelve compromised accounts. With phishing-resistant authentication and Conditional Access, it's none. Authentication design is where most attacks are won or lost.

## Microsoft Entra ID as the identity provider

**Microsoft Entra ID** is the cloud identity service for Azure, Microsoft 365 and thousands of SaaS and custom applications. Applications trust it through standard protocols:

- **OpenID Connect** and **OAuth 2.0** for modern web, mobile and API apps,
- **SAML 2.0** for many enterprise SaaS apps,
- header-based and Kerberos apps through application proxy (covered with on-premises access).

**Single sign-on (SSO)** means a user signs in once and reaches every connected app.

## Authentication methods and strength

Not all methods are equal. From weakest to strongest:

| Method | Phishing-resistant? |
|---|---|
| Password only | No |
| Password with SMS or voice code | No |
| Microsoft Authenticator push with number matching | No, but much better |
| **Passkeys** (FIDO2 security keys, or passkeys in Microsoft Authenticator) | Yes |
| **Windows Hello for Business** | Yes |
| **Certificate-based authentication** | Yes |

**Passwordless** methods remove the password entirely. **Phishing-resistant** methods are bound to the real sign-in site, so a fake page can't reuse them. **Authentication strengths** in Conditional Access let you require, for example, phishing-resistant MFA for administrators.

Microsoft enforces **mandatory MFA** for signing in to Azure management tools such as the Azure portal, Azure CLI and Azure PowerShell, so every design should assume MFA for Azure administration.

## Conditional Access

**Conditional Access** is the policy engine of Microsoft Entra ID. Each policy combines:

- **assignments:** which users, groups or workload identities, and which apps or actions;
- **conditions (signals):** location (named locations, countries), device platform, device compliance or hybrid join, client app, **sign-in risk** and **user risk**;
- **grant controls:** block, or require MFA, an authentication strength, a compliant device, an approved app, or a password change;
- **session controls:** sign-in frequency, persistent browser session, app-enforced restrictions.

Use **report-only mode** to test a policy before enforcing it, and always keep **emergency access (break-glass) accounts** excluded from policies that could lock everyone out.

## Risk-based protection and small tenants

- **Microsoft Entra ID Protection** detects risky sign-ins (for example unfamiliar locations or leaked credentials) and risky users, and Conditional Access can act on that risk. It needs **Microsoft Entra ID P2**.
- **Security defaults** turn on basic protections (MFA registration and prompts, blocking legacy authentication) for tenants without Conditional Access. They are all-or-nothing; when you need exceptions or conditions, use Conditional Access (Microsoft Entra ID P1) instead.

## Worked example

A company's requirements: staff sign in once to Microsoft 365, Salesforce and an internal web app; MFA is required outside the office; administrators must use phishing-resistant methods; access from countries where the company doesn't operate is blocked. The design:

- Microsoft Entra ID as the identity provider, with SAML SSO for Salesforce and OpenID Connect for the internal app.
- A named location for the office IP ranges; a policy requiring MFA for all users except from that location.
- A policy for directory and Azure admin roles requiring the **phishing-resistant MFA** authentication strength.
- A policy blocking sign-ins from unwanted countries.
- Two break-glass accounts excluded and monitored; every policy tested in report-only mode first.

## Try it

1. In the Microsoft Entra admin center, open **Entra ID > Conditional Access > Policies** and look at the templates.
2. Open **Entra ID > Authentication methods > Policies** and see which methods are enabled.
3. Open **Entra ID > Authentication methods > Authentication strengths** and look at the built-in **Phishing-resistant MFA** strength.
4. If you create a test policy, use **Report-only** and delete it afterwards.

## Exam tips

- "Require MFA only when outside the corporate network" means Conditional Access with a named location.
- "Administrators must not be phishable" means a phishing-resistant authentication strength (passkeys, Windows Hello for Business, certificates).
- "Block sign-ins when risk is high" needs Microsoft Entra ID Protection (P2) with Conditional Access.
- Security defaults suit small tenants with no P1 licences; anything conditional needs Conditional Access.

## Key terms

- **Single sign-on:** one sign-in for many applications.
- **Phishing-resistant MFA:** methods that a fake site can't capture and replay.
- **Conditional Access:** policies that combine signals and decisions for each sign-in.
- **Authentication strength:** a named set of allowed methods that a policy can require.
- **Break-glass account:** an emergency administrator account excluded from normal policies.
