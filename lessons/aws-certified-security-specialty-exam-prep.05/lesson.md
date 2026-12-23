# Amazon Cognito: user pools, identity pools and MFA for applications

You're building a mobile app for a chain of gyms. Members need to sign up, sign in with MFA or with their Google account, call your booking API, and upload a profile photo straight to S3. You don't want to store passwords yourself, and you must never put AWS access keys inside the app. **Amazon Cognito** covers all of this with two separate parts: **user pools** and **identity pools**. Telling them apart is the most common Cognito question.

## User pools: sign-in for your app

A **user pool** is a user directory with sign-up and sign-in for your application's users (customers, not your workforce). It gives you:

- sign-up, sign-in, password reset and a hosted sign-in page you can brand;
- a **password policy** and **MFA**, such as SMS codes, authenticator apps (TOTP) and email codes, depending on the feature plan;
- **threat protection**, which can detect risky sign-ins and compromised credentials and ask for MFA or block the attempt (check which feature plan includes it);
- **federation** with social providers (such as Google, Apple, Facebook and Login with Amazon) and with enterprise providers through **SAML** or **OIDC**;
- **app clients**: each application that uses the pool has an app client with its own ID, allowed sign-in flows and callback URLs.

## The three tokens

After sign-in, a user pool returns three tokens. The ID and access tokens are **JSON Web Tokens (JWTs)**, signed by Cognito so anyone can verify them.

| Token | Contains | Used for |
|---|---|---|
| ID token | Who the user is: name, email, other attributes | The app, to show the user's details |
| Access token | What the user may do: scopes and groups | Calling your APIs |
| Refresh token | An opaque value | Getting new ID and access tokens without signing in again |

Send the **access token** to your API. An **Amazon API Gateway** authorizer or your own code checks the JWT's signature against the pool's public keys, its expiry, its issuer (the user pool) and the app client it was issued to. A Cognito authorizer on a REST API that requires OAuth scopes needs the access token. An **Application Load Balancer** can also authenticate users against a user pool itself, then pass the user's claims to your targets in request headers.

## Identity pools: AWS credentials for app users

A user pool proves who the user is. It doesn't give AWS credentials. That's the job of an **identity pool** (also called federated identities).

1. The app signs the user in with a user pool, or a social, SAML or OIDC provider.
2. It sends that token to the identity pool.
3. The identity pool calls AWS STS for it and returns **temporary AWS credentials** for an IAM role.
4. The app calls AWS directly, for example to put an object in S3.

An identity pool has two kinds of role:

- an **authenticated role** for signed-in users;
- an **unauthenticated (guest) role**, if you allow guest access. Keep it very narrow.

**Role mapping** can choose a different role per user: by **rules** on token claims (for example, `custom:tier` equals `premium`), or from the token itself, using the roles attached to user pool groups. **Attributes for access control** map token claims to session tags, so one policy can use `aws:PrincipalTag` to give each user access to their own data.

## User pool or identity pool

| User pool | Identity pool |
|---|---|
| Authenticates users | Authorizes access to AWS services |
| Issues JWTs | Issues temporary AWS credentials |
| For your APIs and app | For direct calls to AWS, such as S3 |
| Has MFA, password policy, threat protection | Trusts a user pool or other provider |

Many apps use both: the user pool for sign-in, the identity pool for AWS access.

## Worked example: the identity pool's role

The authenticated role's trust policy must trust Cognito, for this identity pool only, and only for signed-in users:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Federated": "cognito-identity.amazonaws.com" },
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": { "cognito-identity.amazonaws.com:aud": "us-east-1:11111111-2222-3333-4444-555555555555" },
      "ForAnyValue:StringLike": { "cognito-identity.amazonaws.com:amr": "authenticated" }
    }
  }]
}
```

If the `aud` value doesn't match the identity pool ID, the exchange fails and the app gets no credentials.

## Common troubleshooting

- **Wrong app client**: the token was issued to a different app client ID than the API or authorizer expects.
- **Callback URL mismatch**: the redirect URL in the sign-in request isn't in the app client's allowed callback URLs.
- **Expired tokens**: ID and access tokens are short-lived; the app should use the refresh token.
- **Trust policy doesn't match**: the identity pool role's `aud` condition names another identity pool, or the `amr` condition blocks the user type.

## Try it

1. Open **Amazon Cognito** in us-east-1 and choose **Create user pool** (the wizard may call it an application).
2. Choose a single-page application, email as the sign-in option, and create it.
3. Open the new pool and look at **Sign-in** (MFA settings) and **App clients**.
4. Clean up: open the user pool, turn off deletion protection if it is on, and delete it.

## Exam tips

- User pool = who the user is (JWTs). Identity pool = AWS credentials for that user.
- Send the access token to APIs; the ID token describes the user.
- A guest role must be minimal, or omitted.
- Use attributes for access control or role mapping, not one IAM user per app user.
- "Never embed access keys in a mobile app": an identity pool is the answer.

## Key terms

- **User pool**: a Cognito user directory that signs users in and issues JWTs.
- **Identity pool**: a Cognito feature that exchanges a token for temporary AWS credentials.
- **App client**: an application's configuration in a user pool.
- **JWT**: a signed JSON token that carries claims.
- **Role mapping**: choosing an IAM role per user from rules or token claims.
