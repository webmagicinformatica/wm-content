# AWS IAM Identity Center: workforce sign-in, permission sets and identity providers

A company has forty AWS accounts and two hundred engineers. If each engineer had an IAM user in each account they need, that would be thousands of passwords and access keys, and every leaver would have to be removed from every account. **AWS IAM Identity Center** solves this. People sign in once, with the identity they already use at work, and pick the account and the level of access they need.

## What IAM Identity Center is

IAM Identity Center is the AWS service for **workforce** access: employees and contractors, not your application's customers. It gives:

- one sign-in for every account in an AWS Organizations organization, and for applications that support it;
- an **AWS access portal**, a web page that lists the accounts and roles each person can use;
- **temporary credentials** for the console and the CLI, instead of long-term access keys.

It doesn't replace IAM. Underneath, each sign-in to an account becomes a normal IAM role session in that account.

## Identity sources

Identity Center needs to know who your users are. You choose one **identity source**:

| Identity source | Where users live | Typical use |
|---|---|---|
| Identity Center directory | Inside Identity Center | Small teams with no corporate directory |
| Active Directory | AWS Managed Microsoft AD, or your own AD through AD Connector | Companies that already run Active Directory |
| External identity provider (IdP) | Microsoft Entra ID, Okta and other SAML 2.0 providers | Companies with a cloud identity provider |

With an external IdP, two standards work together:

- **SAML 2.0** handles **sign-in**. The IdP checks the password and MFA, then sends Identity Center a signed SAML assertion that says who the user is.
- **SCIM** handles **provisioning**. It copies users and groups from the IdP into Identity Center and keeps them up to date, so you can assign access to a group before its members ever sign in. When someone leaves and is disabled in the IdP, SCIM disables them in Identity Center too.

If you skip SCIM, users must exist in Identity Center with matching usernames before they can sign in.

## Permission sets

A **permission set** is a template of permissions. It can contain AWS managed policies, references to customer managed policies, an inline policy and a permissions boundary. It also sets a **session duration** for the role sessions it creates.

When you assign a permission set to an account, Identity Center creates an IAM **role** in that account, with a name that starts with `AWSReservedSSO_` and the permission set's name. It manages that role for you. If you change the permission set, Identity Center updates the role in every account it is assigned to.

## Assignments

An **assignment** links three things:

**user or group** + **permission set** + **AWS account**

For example: the group `Developers` gets the permission set `ReadOnly` in the account `prod`, and `PowerUser` in the account `dev`. Assigning to groups, not individual users, keeps this manageable.

## MFA, sessions and the access portal

- When Identity Center manages sign-in (its own directory or Active Directory), you configure **MFA** in Identity Center, for example authenticator apps and security keys or passkeys. With an external IdP, the IdP enforces MFA.
- There are two session settings: how long a user stays signed in to the **access portal**, and how long each **role session** lasts, which the permission set controls.
- The access portal has its own sign-in URL, which you can customise. Users can also get CLI credentials from it, or use `aws configure sso` with the AWS CLI.

## Organization instance or account instance

- An **organization instance** is enabled from the management account and covers every account in the organization. This is the instance that supports permission sets and multi-account access. You can register a **delegated administrator** account to manage it, so daily work stays out of the management account.
- An **account instance** lives in one account and only supports access to certain AWS managed applications. It doesn't give access to AWS accounts through permission sets.

## Worked example: one engineer's sign-in

1. Meera opens the access portal URL and is sent to the company's IdP.
2. She signs in with her password and MFA. The IdP sends a SAML assertion back to Identity Center.
3. The portal lists the accounts her groups are assigned to. She picks `dev` and the `PowerUser` permission set.
4. Identity Center gives her temporary credentials for the `AWSReservedSSO_PowerUser_...` role in `dev`, and she lands in the console.
5. In CloudTrail, her actions show that role and a session name that identifies her.

The same assignment can be made from the CLI. The values in angle brackets come from `aws sso-admin list-instances` and `aws sso-admin list-permission-sets`:

```bash
aws sso-admin create-account-assignment \
  --instance-arn <instance-arn> \
  --target-id 111122223333 \
  --target-type AWS_ACCOUNT \
  --permission-set-arn <permission-set-arn> \
  --principal-type GROUP \
  --principal-id <group-id>
```

## Try it

1. Open the **IAM Identity Center** console and read the **Dashboard**. If it isn't enabled, don't enable it just for this.
2. If it is enabled, open **Settings** and note the **Identity source** and the access portal URL.
3. Open **Permission sets** and look at one set's policies and session duration.
4. Open **AWS accounts**, choose an account and see which users and groups are assigned.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Many accounts plus a corporate directory points to IAM Identity Center, not IAM users in each account.
- A permission set becomes an IAM role in each account it is assigned to.
- SAML is for sign-in; SCIM is for automatic user and group provisioning.
- Multi-account access needs an organization instance; an account instance can't assign permission sets to accounts.
- Assign permission sets to groups, and manage group membership in the identity source.

## Key terms

- **Identity source**: where Identity Center gets its users and groups.
- **SAML 2.0**: a standard for passing a signed sign-in assertion from an IdP.
- **SCIM**: a standard for provisioning users and groups automatically.
- **Permission set**: a template of policies that Identity Center turns into a role in each assigned account.
- **Assignment**: a user or group, a permission set and an account.
- **AWS access portal**: the page where users choose an account and role.
