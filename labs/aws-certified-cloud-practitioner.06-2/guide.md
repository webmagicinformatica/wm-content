# Lab: Sign users in to an app with an Amazon Cognito user pool

**Goal:** create an Amazon Cognito user pool for a web app, see its managed sign-in page, add a user, sign the user in and get tokens back, and see what the tokens say about the user.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. A user pool on the Lite or Essentials feature plan with a few users is inside Cognito's free monthly allowance of active users. Delete the user pool at the end.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`. Have an email address you can read, for the test user.

## 1. Create the user pool and app client

1. Open **Amazon Cognito** and choose **Get started for free in less than five minutes** or **Create user pool**.
2. **Define your application**: choose **Traditional web application**. **Name your application**: `clf-lab-web`.
3. **Configure options**: under **Options for sign-in identifiers**, select **Email**. Under **Self-registration**, select **Enable self-registration**. Under **Required attributes for sign-up**, keep `email`.
4. **Add a return URL**: `https://example.com/callback` (a placeholder; nothing runs there).
5. Choose **Create user directory**.

Cognito creates a **user pool** (the user directory), an **app client** (the settings for your app) and a **domain** for the managed sign-in pages. The page shows quick-start code for your app; you don't need it.

6. Choose **Go to overview**. Note the **User pool ID** (like `us-east-1_AbCdEf123`).
7. In the left menu, choose **App clients**, open `clf-lab-web`, and note the **Client ID**. The client also has a **Client secret**, because a traditional web app runs on a server that can keep a secret.

## 2. Look at the managed sign-in page

1. On the app client page, choose **View login page**. A new tab opens with Cognito's hosted sign-in page, on the Cognito domain, with **Sign in** and **Create an account** links.
2. Choose **Create an account**, enter your email address and a password, and choose **Sign up**. Cognito sends a code to your email; enter it and choose **Confirm account**.
3. After sign-in, the browser goes to `https://example.com/callback?code=...`. That page doesn't exist, which is expected: a real app would exchange that `code` for tokens on its server.

You signed up and signed in without writing any sign-in code. That is the point of Cognito: user sign-up, sign-in, password reset and MFA as a managed service.

## 3. See the user in the console

1. Back in the Cognito console, choose **Users** in the left menu.
2. Open your user: **Confirmation status** is **Confirmed**, and **email_verified** is **true**.

## 4. Sign in from CloudShell and read the tokens

Apps that use their own sign-in screens call the Cognito API instead of the hosted page. Try that with a second app client that has no secret.

1. Open **AWS CloudShell** and set the pool ID you noted:

```bash
POOL=us-east-1_AbCdEf123   # your User pool ID
```

2. Create an app client that allows user name and password sign-in from the API:

```bash
CLIENT=$(aws cognito-idp create-user-pool-client --user-pool-id $POOL \
  --client-name clf-lab-cli --no-generate-secret \
  --explicit-auth-flows ALLOW_USER_PASSWORD_AUTH ALLOW_REFRESH_TOKEN_AUTH \
  --query UserPoolClient.ClientId --output text); echo $CLIENT
```

3. Create a test user as an administrator, with a permanent password and a verified email (use your own email with `+test` added, or any address; no email is sent):

```bash
aws cognito-idp admin-create-user --user-pool-id $POOL --username test.user@example.com \
  --user-attributes Name=email,Value=test.user@example.com Name=email_verified,Value=true \
  --message-action SUPPRESS --query User.UserStatus --output text
aws cognito-idp admin-set-user-password --user-pool-id $POOL --username test.user@example.com \
  --password 'Practice-Only-2026!' --permanent
```

The first command prints `FORCE_CHANGE_PASSWORD`; after `--permanent`, the user is `CONFIRMED`.

4. Sign in and get tokens:

```bash
ID=$(aws cognito-idp initiate-auth --client-id $CLIENT --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters USERNAME=test.user@example.com,PASSWORD='Practice-Only-2026!' \
  --query AuthenticationResult.IdToken --output text)
echo ${#ID}
```

The second line prints the token's length, around a thousand characters. A sign-in returns three tokens: an **ID token** (who the user is), an **access token** (what the user may do) and a **refresh token** (to get new tokens without signing in again).

5. Decode the middle part of the ID token, which is plain JSON:

```bash
echo "$ID" | cut -d. -f2 | tr '_-' '/+' | base64 -d 2>/dev/null; echo
```

You see the user's `email`, `cognito:username`, the issuer `iss` (your user pool) and the expiry `exp`. Apps and services such as Amazon API Gateway check this token instead of storing passwords themselves.

## Check your work

- The managed sign-in page let you create and confirm an account, and the user appears as **Confirmed** in the console.
- `initiate-auth` returned an ID token whose decoded payload shows `test.user@example.com`.

## Clean up

1. Pools created in the console have **deletion protection** turned on. Open the user pool, choose **Settings**, and turn **Deletion protection** off.
2. A pool with a domain can't be deleted. In the left menu, under **Branding**, choose **Domain**, then **Actions**, **Delete Cognito domain**, and confirm.
3. Back on the pool's overview, choose **Delete user pool** (top right), type the user pool name to confirm, and choose **Delete**. This also deletes the users and the app clients.

## Troubleshooting

- **`InvalidParameterException: USER_PASSWORD_AUTH flow not enabled for this client`**: you used the web app client; use `$CLIENT` from step 4.2.
- **`InvalidPasswordException`**: the password doesn't meet the pool's policy; use at least 8 characters with upper and lower case, a number and a symbol.
- **`NotAuthorizedException: Incorrect username or password`**: check the email and password match step 4.3 exactly, including the quotes around the password.
- **The decoded token is cut off**: base64 padding is missing; the readable JSON is enough for this lab.
