# Credentials: connecting apps safely

Your workflow needs to send email from a Gmail account and add rows to a Google Sheet. Google will only allow that if n8n can prove it has permission. Typing a password into every node would leave it in the workflow and in every copy you share. n8n has a better place for it: a credential.

## What a credential is

A **credential** is a saved login that n8n uses when a node calls another app. You create it once, give it a clear name, and select it in any node that needs it. The node then uses it each time it runs.

Credentials come in three common kinds:

- **API key or token**: a long secret string that the app gives you in its settings. You paste it into the credential once.
- **Username and password**: used by some services, such as an email (SMTP) server.
- **OAuth2**: the familiar "Sign in with Google" screen. You approve the access inside the app itself, and n8n receives a token it can renew.

## OAuth2 or an API key

| | OAuth2 | API key |
|---|---|---|
| How you connect | Approve access in the app's own sign-in screen | Copy a secret string and paste it once |
| What it can do | Only the permissions (scopes) you approved | Whatever the key was created to do |
| If it leaks | Revoke the connection in the app | Delete or rotate the key in the app |

OAuth2 is scoped and revocable: you can see what n8n asked for, and you can remove the access later from the app's security settings without changing your password. An API key works for whoever holds it, so treat it like a password. **Rotating** a key means creating a new one and deleting the old one.

## Creating a credential

You can create a credential in two ways:

- From the **Overview** page or a project: select **Create**, then **Credential**, and choose the app.
- From a node: open the node's credential dropdown and choose to create a new credential.

Fill in the fields the app needs. n8n's documentation has a credential page for each app, with the exact steps. When you save, n8n tests the connection where the app allows it. New credentials get a default name such as "Gmail account"; rename them to say what they are for.

### n8n Cloud and self-hosted

On **n8n Cloud**, many OAuth2 apps are one click: select **Sign in with Google** (or the app's equivalent), approve, and the credential shows as connected.

On a **self-hosted** n8n, some providers, such as Google and Slack, first need an app that you register with them. You create it in the provider's developer console, add the **OAuth callback URL** that n8n shows in the credential, and copy the app's **Client ID** and **Client Secret** back into n8n. The screens differ by provider, so follow n8n's credential page for that app.

## How n8n protects credentials

- n8n **encrypts** credentials with the instance's **encryption key** before storing them in its database.
- On a self-hosted n8n in Docker, the key is kept in the n8n data folder, which lives in the `n8n_data` volume. It can also be set with the `N8N_ENCRYPTION_KEY` environment variable. If you lose the key, the saved credentials can't be decrypted, so back it up with the volume.
- A node never holds the secret. It **refers to the credential by name**, so an exported or shared workflow carries the credential's name, not its value.

## Never type a key into a node

A key pasted into a node field, a header, an expression or a Code node becomes part of the workflow. It travels with every export, every copy you share and every screenshot of that node. Anyone who opens the workflow can read it.

**Worked example.** Asha connects her shop's invoicing app with the HTTP Request node and types the API key into a header field called `X-API-Key`. It works, but the key is now in the workflow. The fix: she creates a **Header Auth** credential named "Invoices API (Asha)" with the header name and the key inside it, then sets the node's **Authentication** to **Generic Credential Type**, **Header Auth**, and picks the credential by name.

## Least access

Give each credential only what its job needs:

- **Only the permissions it needs.** A workflow that sends email doesn't need permission to delete mail.
- **Only the accounts it needs.** Use a dedicated mailbox or service account where you can, rather than a personal account that can reach everything.
- **One credential per purpose**, with a clear name such as "Gmail, support notifications". You can see what uses what, and remove one without breaking others.
- **Revoke what you stop using.** Delete the credential in n8n and revoke its access in the app.

## Try it

1. In n8n, open **Overview**, select **Create**, then **Credential**. Search for **Header Auth** and select it.
2. Rename it `Practice header key`. Set **Name** to `X-API-Key` and **Value** to `example-key-not-real`. Save it.
3. Open the credential again. Notice that the value is hidden.
4. Create a scratch workflow, add an **HTTP Request** node, and set **Authentication** to **Generic Credential Type**, then **Header Auth**. Select `Practice header key` from the dropdown. The node shows the credential's name only.
5. Open the **Credentials** list and look at the type and the last update of each entry.
6. Clean up: delete the scratch workflow, then delete the `Practice header key` credential.

## Common mistakes

- Typing a key into a header field, an expression or a Code node "just for testing", then sharing the workflow.
- Approving every permission an OAuth2 screen offers when the workflow only needs one.
- Connecting a personal account with access to everything instead of a dedicated one.
- Reusing one credential for many unrelated workflows, so it can't be revoked without breaking them all.
- Losing the self-hosted volume or encryption key, so saved credentials can't be read.

## Key terms

- **Credential**: a saved login (API key, username and password, or OAuth2 connection) that nodes use by name.
- **API key**: a secret string an app issues; whoever holds it can use it.
- **OAuth2**: a sign-in flow where you approve scoped, revocable access in the app itself.
- **Scope**: one permission an OAuth2 connection asks for, such as sending email.
- **Encryption key**: the instance key n8n uses to encrypt stored credentials.
- **Least access**: giving a credential only the permissions and accounts its job needs.
