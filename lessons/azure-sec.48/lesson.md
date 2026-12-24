# Protecting back-end APIs with API Management: JWT validation, rate limits, IP filters, client certificates and managed identities

A company exposes five back-end APIs, each with its own authentication code, its own idea of rate limits, and a public endpoint. One of them trusts any caller that sends an API key, and the key is in a mobile app anyone can download. **Azure API Management** fixes this by becoming the single entry point: callers talk only to API Management, policies check every request in one place, and the back ends accept traffic only from API Management.

## Policy sections

Policies are XML statements that run in four sections:

| Section | Runs | Typical security use |
|---|---|---|
| **inbound** | On the request, before the back end | Validate tokens, rate limits, IP filters, header checks |
| **backend** | When forwarding to the back end | Retry, timeouts, back-end routing |
| **outbound** | On the response | Remove headers that reveal technology, mask data |
| **on-error** | When something fails | Return a safe, generic error |

Policies apply at global, workspace, product, API and operation scope; `<base />` includes the parent scope's policies.

## Authenticate callers

- **validate-azure-ad-token** checks a token issued by **Microsoft Entra ID**: the tenant, accepted **audiences**, accepted **client application IDs** and **required claims** such as roles. It returns 401 by default if validation fails.
- **validate-jwt** does the same for any OpenID Connect provider, with issuer, audience, signing keys or an OpenID configuration URL.
- **Subscription keys** identify which product or subscription a caller uses. They're useful for usage tracking and quotas, but they are **not strong authentication**: a key is a shared secret that can be copied. Combine them with token validation.
- **Client certificates** (mutual TLS) from callers can be checked with **validate-client-certificate**.

## Limit abuse

- **rate-limit-by-key** limits calls per key (for example per client IP or per user ID from the token) over a short period, returning 429 when exceeded. **rate-limit** works per subscription.
- **quota-by-key** caps calls or bandwidth over a longer period, such as a month.
- **ip-filter** allows or blocks addresses and ranges.
- **check-header** rejects requests that lack a header or value you require.
- **validate-content**, **validate-parameters** and related policies check requests against the API's schema, which blocks unexpected fields and oversized payloads.

## Secure the back end

API Management should be the only thing that can call the back end:

- **authentication-managed-identity** gets a token for the back end using API Management's managed identity and adds it to the request. The back end validates that token, so no shared secret is needed.
- **Client certificates to the back end**: API Management presents a certificate (mutual TLS) that the back end trusts.
- **Network**: put API Management in a virtual network (on classic tiers, **external** or **internal** mode VNet injection; on v2 tiers, VNet integration or injection depending on the tier), and reach back ends over private endpoints, so back ends have no public address. Inbound private endpoints to API Management are also supported on several tiers; check the current documentation for your tier.

## Secrets: named values from Key Vault

Store secrets used in policies as **named values** that reference **Azure Key Vault** secrets. API Management reads them with its managed identity and refreshes them when they change, so secrets never sit in policy XML.

## OWASP API Security Top 10

These policies map to the OWASP API Security Top 10: broken object and function level authorization (validate tokens and required claims), broken authentication (no key-only APIs), unrestricted resource consumption (rate limits and quotas), and security misconfiguration (remove revealing headers, validate content).

## Defender for APIs

The **Defender for APIs** plan in **Microsoft Defender for Cloud** protects APIs published in API Management. It gives you an **inventory** of APIs, **security findings** such as unauthenticated, unused or externally exposed endpoints, **data classification** of sensitive payloads, and **threat detection** on runtime traffic, including OWASP API Top 10 threats. Alerts can flow to Microsoft Sentinel.

## Worked example

Contoso's orders API:

```xml
<inbound>
  <base />
  <ip-filter action="forbid">
    <address-range from="198.51.100.0" to="198.51.100.255" />
  </ip-filter>
  <validate-azure-ad-token tenant-id="{{tenant-id}}">
    <audiences><audience>api://orders-api</audience></audiences>
    <required-claims>
      <claim name="roles" match="any"><value>Orders.Read</value></claim>
    </required-claims>
  </validate-azure-ad-token>
  <rate-limit-by-key calls="100" renewal-period="60"
    counter-key="@(context.Request.IpAddress)" />
  <authentication-managed-identity resource="api://orders-backend" />
</inbound>
```

A call without a valid token for `api://orders-api` with the `Orders.Read` role gets 401. A client over 100 calls a minute gets 429. Valid calls go to the private back end with a managed identity token, and the back end rejects anything without one.

## Try it

1. Create a Consumption or Developer API Management instance in a test resource group (check the current pricing page).
2. Import a sample API and add a `rate-limit-by-key` policy with a low limit.
3. Call it repeatedly from the test console and watch for 429.
4. Clean up: delete the resource group.

## Exam tips

- Validate Entra ID tokens: **validate-azure-ad-token**; other providers: **validate-jwt**.
- Subscription keys **identify**; they don't authenticate strongly.
- Per-caller throttling: **rate-limit-by-key**; long-term caps: **quota-by-key**.
- Back end without secrets: **authentication-managed-identity**.
- API inventory and threat detection: **Defender for APIs**.

## Key terms

- **Policy**: an XML statement that changes or checks a request or response.
- **Named value**: a reusable value in policies, optionally backed by Key Vault.
- **Subscription key**: a key that identifies a caller's subscription to a product or API.
