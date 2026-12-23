# Multi-tenant SaaS architectures: silo, pool and bridge isolation

A software company sells an invoicing product to two hundred small businesses and one large bank. The small customers want a low price; the bank's security team wants proof that no other customer can ever see its data, and a separate encryption key. A single architecture rarely satisfies both. Multi-tenant design is about choosing, tier by tier, how much each tenant shares, and then enforcing isolation wherever resources are shared.

## The three models

| Model | What tenants share | Strengths | Costs |
|---|---|---|---|
| **Silo** | Nothing: resources (or a whole AWS account) per tenant | Strongest isolation, simple per-tenant cost and compliance | Higher cost, more to operate, slower onboarding |
| **Pool** | Everything: one set of resources with tenant context on every request | Lowest cost, easy to operate, fast onboarding | Isolation must be enforced in code and policy; noisy neighbours |
| **Bridge** | A mix per tier, for example a pooled web tier and siloed databases | Balance of cost and isolation | More design work |

Many products offer tiers: basic tenants in the pool, premium tenants in silos.

## Carrying tenant context

In a pooled system, every request must carry *which tenant* it belongs to, in a way the tenant can't forge.

- Store the tenant ID as a user attribute in **Amazon Cognito** user pools (for example `custom:tenant_id`), and add it to tokens, if needed with a pre token generation Lambda trigger.
- **Amazon API Gateway** validates the token with a Cognito or JWT authorizer, and passes the tenant ID to the backend.
- Services read the tenant from the verified token, never from a request parameter.

## Enforcing isolation in pooled resources

- **Amazon DynamoDB:** make the tenant ID the leading part of the partition key, and use the IAM condition key `dynamodb:LeadingKeys` so a request can only touch items that start with its own tenant ID. The service assumes a role with the tenant ID as a **session tag**, and the policy compares the key with `${aws:PrincipalTag/TenantID}`. This pattern is often called a token vending machine.
- **Relational databases:** PostgreSQL **row-level security** policies (on Amazon RDS or Amazon Aurora) filter every query by a tenant setting on the connection, so a missing `WHERE` clause can't leak data.
- **Amazon S3:** a prefix per tenant, with IAM conditions on the prefix.
- **Encryption:** a separate AWS KMS key per tenant for strict tenants, or one key with the tenant ID in the **encryption context**, which must match on decrypt and appears in CloudTrail.

```json
"Condition": {
  "ForAllValues:StringLike": {
    "dynamodb:LeadingKeys": ["${aws:PrincipalTag/TenantID}#*"]
  }
}
```

Use a delimiter after the tenant ID in the key, such as `acme#order-1`, so one tenant ID can't be a prefix of another.

## Siloing at the account level

For the strictest tenants, give each its own **AWS account**, created and configured automatically through AWS Organizations and your account vending process. Account boundaries are the strongest isolation on AWS, and per-tenant cost comes straight from the bill. The price is more accounts to operate, so automation is essential.

## Noisy neighbours and cost per tenant

- **Throttling per tenant:** API Gateway usage plans and API keys per tenant or tier; Lambda reserved concurrency per tier.
- **Cost per tenant:** in silos, use cost allocation tags or accounts. In pools, emit metrics with a tenant dimension (requests, storage, compute time) and apportion shared costs.

## A worked example

The invoicing product uses a bridge model. The web and API tiers are pooled on AWS Lambda behind API Gateway with a Cognito authorizer. Basic tenants share one DynamoDB table with `dynamodb:LeadingKeys` isolation and one KMS key with encryption context. The bank gets its own AWS account with a dedicated table and its own KMS key, deployed by the same pipeline. Usage plans give each tier its own request limits.

## Try it

1. In the IAM console, open **Policies > Create policy > JSON** and paste a policy that allows `dynamodb:GetItem` on a table with the `dynamodb:LeadingKeys` condition shown above.
2. Use the policy editor's validation to check it, then cancel without creating it.
3. Nothing to clean up.

## Exam tips

- Strongest isolation, per-tenant compliance: **silo**, often **account per tenant**.
- Lowest cost with many small tenants: **pool**, with tenant context and policy-enforced isolation.
- Tenant isolation in DynamoDB: **`dynamodb:LeadingKeys`** with session tags.
- Relational data in a pool: **row-level security**.
- Noisy neighbours: **usage plans** and per-tier concurrency.

## Key terms

- **Tenant:** a customer organization using a shared software product.
- **Silo, pool, bridge:** dedicated, shared and mixed resource models.
- **Tenant context:** the verified tenant identity carried with each request.
- **Encryption context:** extra authenticated data bound to a KMS encryption operation.
