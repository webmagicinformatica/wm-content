# External identities and Microsoft Entra Conditional Access

A manufacturer works with a design agency that needs access to a project site and a few Teams channels. It also runs a customer portal where thousands of buyers create accounts. And its own staff sign in from the office, from home and sometimes from airports. Two Microsoft Entra capabilities manage this: **external identities** decide how people outside the organisation get in, and **Conditional Access** decides, for every sign-in, whether to allow it, ask for more proof or block it.

## External identities

An **external identity** is a person or organisation outside your company, such as a partner, supplier, vendor or customer, who needs access to your apps and resources. They sign in with an identity they already have: their own work or school account, a personal Microsoft account, a social account such as Google, or a one-time passcode sent by email.

**Microsoft Entra External ID** brings these scenarios together.

### B2B collaboration

**Business-to-business (B2B) collaboration** lets you invite external users to your tenant as **guest users**.

- You invite a partner by email; they accept and sign in with **their own** identity.
- Guests appear in your directory, so you can add them to groups and give them access to apps, SharePoint sites or Azure resources.
- Their organisation manages their account and password; you manage what they can access, and you can remove it at any time.

**B2B direct connect** creates a mutual trust with another Microsoft Entra organisation, mainly for **Teams shared channels**, without adding guest accounts.

### Customer identity

For apps used by the public, **Microsoft Entra External ID in an external tenant** provides **customer identity and access management (CIAM)**: self-service sign-up and sign-in, social sign-in, and branded pages for your own web and mobile apps. It is Microsoft's current service for this scenario (Azure AD B2C is no longer offered to new customers).

## Microsoft Entra Conditional Access

**Conditional Access** is the tool Microsoft Entra ID uses to bring **signals** together, make a **decision** and **enforce** policies. A policy is an **if-then** statement: if these conditions are met, then apply these controls.

**Signals** (the "if"):

- **User or group** (for example administrators or guests)
- **Location** (IP address range or country)
- **Device** (platform, or whether it is compliant or company-joined)
- **Application** being accessed
- **Sign-in and user risk** (for example a sign-in from an unusual place, detected by Microsoft Entra ID Protection)

**Decisions** (the "then"):

- **Block** access
- **Grant** access, optionally **requiring** MFA, a compliant device, an approved app or a password change

### Examples

- Require **MFA** for all administrators.
- Require MFA when users sign in from **outside the corporate network**, but not from the office.
- **Block** sign-ins from countries where the company doesn't operate.
- Allow access to finance apps only from **compliant devices**.
- Require MFA for **guest users**.

Conditional Access needs **Microsoft Entra ID P1** (or P2, for risk-based policies) licences. Smaller tenants without them can use the free **security defaults**.

## A worked example

1. The design agency's staff are invited as **B2B guests** and added to a group with access to the project site.
2. The customer portal uses **Microsoft Entra External ID** for sign-up and social sign-in.
3. A Conditional Access policy requires **MFA for guests and for staff outside the office network**.
4. Another policy **blocks** sign-ins flagged as **high risk**.

## Exam tips

- External identities = **partners, suppliers and customers** using their own identities.
- **B2B collaboration** = invite **guest users**; **External ID in an external tenant** = customer sign-up and sign-in.
- Conditional Access = **if signals, then decision**: allow, require MFA or a compliant device, or block.
- Conditional Access needs **Microsoft Entra ID P1/P2**.

## Key terms

- **Guest user**: an external user invited into your tenant.
- **CIAM**: customer identity and access management.
- **Signal**: information about a sign-in, such as user, location or device.
- **Compliant device**: a device that meets your organisation's management rules.
