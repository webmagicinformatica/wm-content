# External identities: B2B collaboration and Microsoft Entra External ID for customers

Two requests reach you on the same day. A partner's engineers need to use your project portal with their own company accounts. And marketing wants a customer app where a million shoppers can sign up with their email or Google account. Both are "external identities", but they need very different designs.

## Microsoft Entra External ID

**Microsoft Entra External ID** is Microsoft's solution for people outside your organisation. It comes in two configurations:

| | Workforce tenant (B2B) | External tenant (customers) |
|---|---|---|
| Who | Partners, suppliers, contractors | Consumers and business customers |
| Where they live | As **guests** in your workforce tenant | In a separate **external tenant** |
| How they sign in | Their own work account, Microsoft account, Google, email one-time passcode | Self-service sign-up with email and password, one-time passcode, or social providers |
| What they reach | Your Microsoft 365, Teams and internal apps | Your customer-facing apps |

## B2B collaboration for partners

With **B2B collaboration**, you invite external users (or let them sign up through a self-service flow), and they appear as **guest users** in your tenant. They authenticate with their **own** identity provider, so they keep one password and their company can disable them when they leave.

Controls to design:

- **External collaboration settings:** who can invite guests and which domains are allowed or blocked.
- **Cross-tenant access settings:** default and per-organisation rules for inbound and outbound collaboration, and whether to trust the partner's MFA and device compliance claims.
- **B2B direct connect:** for Teams shared channels with another Microsoft Entra organisation, without creating guest accounts.
- **Conditional Access for guests:** require MFA, and apply terms of use.

## Customers in an external tenant

For a customer-facing app (CIAM, customer identity and access management), create an **external tenant**. It is separate from your workforce tenant, so consumers never appear among your employees. You configure:

- **user flows** for sign-up and sign-in, with the attributes to collect,
- **identity providers:** email with password or one-time passcode, Google, Facebook, Apple and others, or custom OpenID Connect providers,
- **company branding** on the sign-in pages,
- **custom authentication extensions** to call your own API during sign-up or token issuance, for example to validate a loyalty number.

**Azure AD B2C** was the previous product for customer identity. It stopped being available to new customers in May 2025; existing B2C tenants remain supported. New customer identity projects use External ID external tenants.

## Governance for external users

- **Access packages** in entitlement management with a **connected organisation**, an approval and an **expiry**, so partners lose access automatically.
- **Access reviews** of guests, using sign-in activity to remove inactive guests.
- **Lifecycle:** guest accounts can be removed when their last access package expires.

## Worked example

The partner engineers: B2B collaboration in the workforce tenant. Cross-tenant access settings allow the partner's domain and trust its MFA claims, so engineers aren't asked twice. An access package for the project portal, requested through a connected organisation, approved by the project sponsor, expiring after 180 days. A quarterly access review of all guests.

The customer app: an external tenant with a sign-up user flow using email one-time passcode and Google, the shop's branding, and a custom authentication extension that checks the customer's loyalty number during sign-up.

## Try it

1. In the Microsoft Entra admin center, open **Entra ID > External Identities > External collaboration settings** and read the guest invite options.
2. Open **Entra ID > External Identities > Cross-tenant access settings** and look at the default inbound settings.
3. Read the Microsoft Learn overview that compares workforce and external tenant configurations.
Nothing to clean up if you only looked.

## Exam tips

- "Partners sign in with their own corporate credentials" means B2B collaboration (guests).
- "Consumers sign up with Google or email, separate from employees" means an External ID external tenant.
- "Remove partner access automatically after a period" means an access package with an expiry; "remove inactive guests" means an access review.
- Azure AD B2C is closed to new customers; choose External ID for new designs.

## Key terms

- **Guest user:** an external user in your workforce tenant who signs in with their own identity.
- **External tenant:** a separate tenant for customer-facing apps.
- **Cross-tenant access settings:** rules for collaboration with other Microsoft Entra organisations.
- **User flow:** a configured sign-up and sign-in experience.
- **CIAM:** customer identity and access management.
