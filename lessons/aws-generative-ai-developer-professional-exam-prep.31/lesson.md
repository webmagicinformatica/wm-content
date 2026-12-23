# Secure and hybrid access: federation, RBAC, Outposts and Wavelength

A bank wants its analysts to use a GenAI research assistant. The analysts sign in with the corporate identity provider. Customer records must stay in the bank's own data centre, regulators require that data processed in the cloud stays inside the country's geography, and a branch app needs answers in milliseconds on mobile networks. None of this is about prompts. It is about who can reach which model and data, from where, and over which network path.

## Federation: one identity, many apps

Users should sign in once with the identity provider (IdP) they already have, such as Microsoft Entra ID or Okta.

- **AWS IAM Identity Center** connects your IdP to AWS accounts and AWS applications. Workforce users get **permission sets**, which become IAM roles in each account.
- **Amazon Cognito** handles sign-in for your own applications' users. A user pool can federate with an enterprise IdP through SAML or OpenID Connect, and the app exchanges the user's token for limited AWS credentials or passes it to your API.
- No long-lived access keys on laptops: federated sessions use short-term credentials.

## Role-based access control to models and data

Group users by role (analyst, support agent, developer) and give each role only what it needs.

- In IAM policies, allow `bedrock:InvokeModel` (which also covers Converse) and `bedrock:InvokeModelWithResponseStream` (which also covers ConverseStream) only on specific **model ARNs** and **inference profile ARNs**. A role allowed one model cannot call another.
- For cross-Region inference profiles, the policy must allow the profile and the model in the destination Regions the profile uses.
- Control data the same way: knowledge base IDs, Amazon S3 prefixes and AWS KMS keys per role. Tags on users and resources (attribute-based access control) scale this when roles multiply.

```json
{
  "Effect": "Allow",
  "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  "Resource": [
    "arn:aws:bedrock:*::foundation-model/<model-id>",
    "arn:aws:bedrock:us-east-1:111122223333:inference-profile/<inference-profile-id>"
  ]
}
```

Copy the exact IDs from the Amazon Bedrock model catalog. `111122223333` is a placeholder account ID.

## Data residency

- **Choose the Region** where data is processed and stored.
- **Geographic cross-Region inference profiles** (for example `us.` or `eu.` profiles) route requests only to Regions inside that geography. **Global** profiles can route to any supported commercial Region, so avoid them when data must stay in one geography.
- Enforce the rule with a **service control policy** that denies requests outside approved Regions (the `aws:RequestedRegion` condition key).
- Keep the most sensitive data **on premises** and send only what the model needs, or redact it first.

## Hybrid and edge: AWS Outposts and AWS Wavelength

- **AWS Outposts** puts AWS infrastructure in your own data centre. Data that must stay on site can be stored and processed there, for example by a self-hosted model on Amazon EC2 instances on the Outpost, while a Region provides the rest. Check the current documentation for supported instance types and services.
- **AWS Wavelength** puts AWS compute inside telecom providers' 5G networks, so mobile and edge apps reach your inference code with very low latency.

## Secure routing between on premises and AWS

- **AWS PrivateLink** interface VPC endpoints for Amazon Bedrock (`bedrock-runtime`, `bedrock-agent-runtime` and others) keep model calls on private IP addresses in your VPC, not on the internet.
- On-premises systems reach the VPC through **AWS Site-to-Site VPN** or **AWS Direct Connect**, then use the endpoint.
- **VPC endpoint policies** can limit which principals and actions use the endpoint, and IAM policies can require calls to come through it (`aws:SourceVpce`).

## Developer tools follow the same rules

Coding assistants are also GenAI apps. **Kiro** and **Amazon Q Developer** can be managed for an organisation through IAM Identity Center, so the same identities, groups and policies apply. Amazon Q Developer IDE plugins and paid subscriptions reach end of support on 30 April 2027, and AWS points users to Kiro.

## Worked example

The bank's design: analysts sign in through IAM Identity Center federated with the corporate IdP. Their permission set allows Converse on one approved model through a `eu.` geographic profile. Customer records stay on an AWS Outposts rack in the bank's data centre, where a pre-processing service on Amazon EC2 redacts names before any text leaves. Traffic goes over Direct Connect to a PrivateLink endpoint for `bedrock-runtime`. An SCP denies all other Regions.

## Try it

1. In the IAM console in us-east-1, create a customer managed policy with the statement above, using a real model ID and inference profile ID.
2. Use the **policy simulator** to check that `bedrock:InvokeModel` is allowed on that ARN and denied on another model.
3. Clean up: delete the policy.

## Exam tips

- "Workforce users sign in with the corporate IdP" points to **IAM Identity Center**. "Customers sign in to our app" points to **Amazon Cognito**.
- "Only approved models per role" points to IAM policies on **model and inference profile ARNs**.
- "Data must stay in a geography" points to the Region choice plus **geographic** (not global) inference profiles and SCPs.
- "Data must stay on premises" points to **AWS Outposts**. "Very low latency on 5G mobile" points to **AWS Wavelength**.
- "No internet path to Bedrock" points to **PrivateLink** endpoints with VPN or Direct Connect.

## Key terms

- **Permission set**: an IAM Identity Center template that becomes a role in accounts.
- **Geographic inference profile**: routes requests only within one geography.
- **AWS Outposts**: AWS infrastructure in your data centre.
- **AWS Wavelength**: AWS compute at the edge of 5G networks.
- **Interface VPC endpoint**: a private entry point to an AWS service in your VPC.
