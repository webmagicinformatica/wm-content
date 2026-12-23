# Lab: Send a notification for every technical request

**Goal:** When a Technical request arrives, the request desk sends you one short message by email (Gmail) or Telegram, with the sender's name, email address and the start of their message. The login lives in an n8n credential, and the node refers to it by name only.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial. About 15 minutes. Free: you need a Google account for Gmail or a Telegram account for Telegram. No paid service is used.

## Before you start

- Continue in the `Request desk` workflow from the previous lab, with the `Save request` node on the true output of `Long enough`, next to `Route by topic`.
- Choose one channel:
  - **Gmail**: quickest on **n8n Cloud** (one click). On a **self-hosted** n8n it needs an app in Google Cloud first, which adds about 10 minutes.
  - **Telegram**: quickest on a **self-hosted** n8n. You need the Telegram app on your phone or computer.
- Send every test to yourself only.

## Step 1: Create the credential

**Path A: Gmail**

1. In n8n, go to **Overview**, select **Create**, then **Credential**, and choose **Gmail OAuth2 API**.
2. On **n8n Cloud**: select **Sign in with Google**, choose your account and approve the access Google shows you.
3. On a **self-hosted** n8n: follow n8n's **Google OAuth2 single service** credential page. In short, in the Google Cloud console you create a project, enable the **Gmail API**, configure the OAuth consent screen (add your own address as a test user), and create an **OAuth client ID** of type **Web application** with the **OAuth Redirect URL** that the n8n credential shows. Paste the **Client ID** and **Client Secret** into n8n, then select **Sign in with Google**.
4. Rename the credential `Gmail, request desk alerts`. It should show as connected.

**Path B: Telegram**

1. In Telegram, open a chat with **@BotFather** and send `/newbot`. Give the bot a name, then a username that ends in `bot`, such as `asha_requestdesk_bot`.
2. BotFather replies with a token. Copy it. Treat it like a password.
3. In n8n, select **Create**, then **Credential**, choose **Telegram API**, and paste the token into **Access Token**. Save, and rename it `Telegram, request desk bot`.
4. In Telegram, open your new bot and send it `/start`. A bot can't message you until you have messaged it first.
5. Find your chat id. In a private chat with a bot, the chat id is your own numeric Telegram user id. A helper bot such as **@userinfobot** shows it when you send it any message. Note the number.

## Step 2: Add the notification node

1. In `Request desk`, select **+** on the **Technical** output of `Route by topic`.
2. Add the node for your channel:

**Gmail:** choose **Gmail**, then **Send a message** (Resource **Message**, Operation **Send**).

- **Credential to connect with:** `Gmail, request desk alerts`
- **To:** your own email address
- **Subject:** `Technical request from {{ $json.name }}`
- **Email Type:** **Text**
- **Message:**

```text
New technical request
From: {{ $json.name }} ({{ $json.email }})
Message: {{ $json.message.slice(0, 200) }}
```

**Telegram:** choose **Telegram**, then **Send a text message** (Resource **Message**, Operation **Send Message**).

- **Credential to connect with:** `Telegram, request desk bot`
- **Chat ID:** your number from Step 1
- **Text:** the same three lines as above
- **Additional Fields:** select **Add Field**, then **Parse Mode**, and choose **HTML**. Without it, Telegram reads the text as Markdown, and an underscore in an email address can make it reject the message.

3. Rename the node `Notify technical`.

`slice(0, 200)` keeps the first 200 characters of the message, so a long complaint stays readable.

## Step 3: Send yourself a test

1. Select **Execute workflow** and open the `Form` node's **Test URL** in another tab. The workflow has two triggers now (`Form` and the Manual Trigger of the `Get new requests` branch), so if n8n asks which trigger to run, choose `Form`.
2. Submit: Name `Ravi Kumar`, Email `ravi@example.com`, Topic `Technical`, Message `The checkout page shows an error after I enter my card.`
3. Check your inbox or Telegram. You should get one message with the name, the email address and the message text.
4. Look for empty spots, such as `From:  ()`. An empty value means a field name is wrong: open `Notify technical`, check the preview under each field and fix it.
5. Submit one **Billing** request too. It's saved to the data table, but no message is sent.

## Step 4: Check the credential is kept apart

1. Open the credential from the **Credentials** list. The token or secret is hidden.
2. Select the `Notify technical` node on the canvas, press Ctrl+C (Cmd+C on a Mac) and paste into a text editor. Find the `credentials` part: it holds the credential's id and name, not the secret. Close the text editor without saving.

## Check your work

- A test Technical request produces one email or Telegram message to you with the sender's name, email address and message.
- A Billing request produces no message.
- The node refers to the credential by name, and the secret appears nowhere in the workflow.

## Clean up

Keep the credential and the `Notify technical` node: the daily digest uses the same channel later. If you publish `Request desk` again now, real Technical submissions will message you, so publish only when you want that. If you created a Telegram bot only for this lab and stop using it later, you can delete it by sending `/deletebot` to @BotFather, then delete the Telegram credential in n8n.
