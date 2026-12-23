# Amazon Cognito: sign-in for web and mobile app users

You are building a photo app. Users need to sign up, sign in (perhaps with a Google account) and upload pictures straight to Amazon S3. You do not want to build and protect a password database, and you must never put AWS access keys inside an app that anyone can download. **Amazon Cognito** solves both halves: **user pools** sign people in, and **identity pools** give signed-in users short-lived AWS credentials.

## User pools: a managed user directory

A user pool handles:

- **Sign-up and sign-in**, including email or phone verification and password reset, through a managed sign-in page or your own screens using the SDK.
- **Security**: password policies and multi-factor authentication (MFA).
- **Federation**: sign-in with social providers (such as Google, Apple, Facebook or Login with Amazon) or with enterprise identity providers over **SAML 2.0** or **OpenID Connect (OIDC)**. Federated users still appear as users in your pool.

A successful sign-in returns **tokens**, not AWS credentials.

## The three tokens

| Token | Contains | Used for |
|---|---|---|
| **ID token** | Claims about the user (name, email, groups) | The app displays who is signed in |
| **Access token** | Scopes and groups | Sent to your APIs to authorise calls |
| **Refresh token** | An opaque value | Gets new ID and access tokens without signing in again |

ID and access tokens are signed JSON Web Tokens (JWTs) that expire quickly; the refresh token lives longer. Token lifetimes are configurable; check the current documentation for defaults and limits.

## How your API checks the token

- **Amazon API Gateway**: a Cognito user pool authorizer (REST APIs) or a JWT authorizer (HTTP APIs) verifies the token's signature, issuer and expiry before the request reaches your backend. Invalid or expired tokens are rejected with `401 Unauthorized`.
- **Application Load Balancer**: an `authenticate-cognito` action on a listener rule sends unauthenticated users to the user pool's sign-in page, then forwards requests with the user's claims in headers. This suits server-rendered web apps.

## Identity pools: temporary AWS credentials

An identity pool exchanges a token from a user pool (or from a social, SAML or OIDC provider) for **temporary AWS credentials** for an IAM role you choose. The credentials expire on their own, so nothing long-lived is stored on the device.

The role's policy can use the user's identity ID as a policy variable to scope access per user:

```json
{
  "Effect": "Allow",
  "Action": ["s3:PutObject", "s3:GetObject"],
  "Resource": "arn:aws:s3:::example-photos/users/${cognito-identity.amazonaws.com:sub}/*"
}
```

Each user can then read and write only their own folder.

## Guest (unauthenticated) access

Identity pools can optionally give credentials to users who have not signed in, through a separate **unauthenticated role**. Anyone on the internet can obtain those credentials, so:

- allow only harmless actions, such as reading public catalogue data;
- never allow writes, deletes or access to personal data;
- leave guest access off unless the app really needs it.

## Cognito or IAM Identity Center?

| | Amazon Cognito | IAM Identity Center |
|---|---|---|
| Who signs in | Customers of your application | Your own employees and contractors |
| Scale | Very large numbers of self-registered users | Your workforce |
| Signs in to | Your web or mobile application | AWS accounts and business applications |

## Worked example

The photo app uses a user pool with email sign-up, optional MFA and Google federation. The app sends the access token to an API Gateway REST API with a Cognito authorizer, which fronts Lambda functions for likes and comments. For uploads, the app exchanges its ID token at an identity pool for credentials for the role `photo-app-user`, whose policy allows `s3:PutObject` only under `users/${cognito-identity.amazonaws.com:sub}/`. Guest access is enabled with a role that can only read the public `featured/` prefix.

## Try it

1. In the Amazon Cognito console in `us-east-1`, choose **Create user pool** (the console may call this setting up an application). Choose a single-page application and sign-in with email.
2. Open the new pool's **Users** page and create a test user.
3. Look at the **App clients** page and note the client ID: an app uses it to sign users in.
4. Clean up: delete the user pool (turn off deletion protection first if it is on).

## Exam tips

- "Sign-up and sign-in for millions of app users" points to Cognito user pools; "temporary AWS credentials for app users" points to identity pools.
- "Each user may access only their own S3 prefix" points to an identity pool role using the identity ID policy variable.
- API Gateway validates Cognito tokens with a Cognito user pool authorizer.
- Workforce access to many AWS accounts points to IAM Identity Center, not Cognito.

## Key terms

- **User pool**: a Cognito user directory that signs users in and issues tokens.
- **Identity pool**: exchanges a sign-in for temporary AWS credentials.
- **ID / access / refresh token**: who the user is, what they may call, and how to get new tokens.
- **Federation**: signing in with an external identity provider.
- **Unauthenticated role**: the IAM role given to guests by an identity pool.
