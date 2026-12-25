# Lab: Secure your own Google account: 2-Step Verification, passkeys and Security Checkup

**Goal:** apply the identity basics from the lesson (strong authentication, MFA, least privilege for connected apps and reviewing access) to the account you use for Google Cloud.

**Where and cost:** your browser and phone, signed in with your personal Google account. Free. About 20 minutes.

**Before you start**

- Use your own personal account. For a work or school account, your administrator controls these settings; read them but don't change them.
- Have your phone with you. Before turning on 2-Step Verification, make sure you can still sign in if you lose the phone: save **backup codes** in a safe place.

## Run the Security Checkup

1. Open **myaccount.google.com/security-checkup**.
2. Work through each item it shows, such as **Your devices**, **Recent security activity**, **Sign-in and recovery** and **Third-party access**.
3. Under **Your devices**, sign out of any device you don't recognise or no longer use.
4. Under **Recent security activity**, confirm each event was you. If one wasn't, change your password and follow the steps shown.

## Turn on 2-Step Verification

1. Open **myaccount.google.com/security** and select **2-Step Verification**.
2. If it is off, select **Get started** or **Turn on** and follow the steps. Google prompts on your phone are the easiest second step.
3. On the same page, add a second method, such as an authenticator app or backup codes, so that losing one doesn't lock you out.

A password is something you **know**. The phone prompt is something you **have**. Needing both is multi-factor authentication (MFA): a stolen password alone is no longer enough.

## Add a passkey

1. On **myaccount.google.com/security**, select **Passkeys and security keys** and then **Create a passkey**.
2. Follow your device's prompt (fingerprint, face or screen lock).
3. Sign out and sign in again with the passkey to try it.

A passkey can't be phished like a password: it only works on the real Google sign-in page, and the secret never leaves your device.

## Review third-party access

1. Open **myaccount.google.com/connections** (or **Security** > **Your connections to third-party apps and services**).
2. For each app, read what it can access. Remove access for any app you no longer use or that has more access than it needs.

This is least privilege for your own account: each app keeps only the access it needs.

## Write four lines

1. The difference between authentication (proving who you are) and authorisation (what you may do), with one example from this lab.
2. Why MFA matters for a Google Cloud account that can create resources and spend money.
3. How a company would enforce 2-Step Verification for every employee instead of asking each one (an identity provider such as Cloud Identity or Google Workspace, with SSO).
4. One "zero trust" idea from the lesson that the Security Checkup reflects (for example verifying every device and sign-in, not trusting the network).

## Check your work

You completed the Security Checkup, have 2-Step Verification on with a backup method, created a passkey, reviewed third-party access and wrote the four lines.

## Clean up

Nothing to delete. Keep 2-Step Verification and the passkey on, and store your backup codes somewhere safe and offline.

## Troubleshooting

- **The option is greyed out or missing:** the account is managed by an organisation. Ask its administrator, or use a personal account.
- **No passkey option on your device:** your browser or device may not support passkeys yet. Update it, or use your phone as the passkey device.
- **Locked out:** use a backup code or the account recovery steps at **accounts.google.com/signin/recovery**.
