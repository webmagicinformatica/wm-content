# Sending messages: email, Slack and other chat apps

A customer reports that your checkout page is broken. The request is saved, but nobody looks at the list until tomorrow. A workflow can tell the right person straight away, in their inbox or their team chat. The skill is not only sending the message: it's sending the right message, to the right place, only when it matters.

## One pattern for every app

Every messaging node needs three things:

1. A **credential**: the login for the app.
2. A **destination**: an email address, a channel or a chat.
3. A **message**: the text, usually built from the item's data with expressions.

Gmail, Slack, Telegram, Microsoft Teams, Discord and WhatsApp nodes all follow this pattern, so once you have set up one, the others feel familiar.

## Email: Gmail and Send Email

The **Gmail** node sends from a Gmail or Google Workspace account. Choose **Resource: Message** and **Operation: Send**, then fill in:

- **To**: the recipient address.
- **Subject**: the subject line.
- **Email Type**: Text or HTML.
- **Message**: the body.

It connects with an **OAuth2** credential. On n8n Cloud you can use **Sign in with Google**; on a self-hosted n8n you first create an OAuth app in Google Cloud, as n8n's Google credential page describes. By default the node appends the line "This email was sent automatically with n8n"; turn off the **Append n8n attribution** option if you don't want it.

The **Send Email** node works with any **SMTP** server, the standard way mail servers accept outgoing email. Its credential holds the server's host, port, username and password, which your mail provider or IT team gives you.

## Slack

The **Slack** node can post a message to a channel (Resource Message, Operation Send). It uses a Slack app credential:

- On **n8n Cloud**, you connect your account through the browser.
- On a **self-hosted** n8n, you create the Slack app yourself at Slack's API site, give it the scopes it needs (such as permission to post messages), install it to your workspace and copy its token or OAuth details into n8n. n8n's Slack credential page has a ready app manifest and the exact steps.
- From **n8n 3.0**, the **Slack API** credential needs the app's **signing secret**. Copy the **Signing Secret** from the app's **Basic Information** page into the credential's **Signature Secret** field. A workflow with a Slack Trigger won't publish without it.

Invite the app to the channel it posts in; otherwise Slack usually refuses the message.

## Telegram, Teams, Discord and WhatsApp

These work the same way. **Telegram** is handy for testing: you create a bot by chatting with **BotFather**, paste the bot token into a Telegram credential, and send messages to your own chat id with the **Send Message** operation. Microsoft Teams, Discord and WhatsApp need their own credentials, described on n8n's credential page for each.

## Build the message with expressions

A good notification answers three questions at a glance: who, what, and where to act. For a request from the form:

```text
New technical request
From: {{ $json.name }} ({{ $json.email }})
Topic: {{ $json.topic }}
Message: {{ $json.message.slice(0, 200) }}
Full record: requests table, status new
```

`slice(0, 200)` keeps the first 200 characters, so a long message doesn't flood a channel. Include a pointer to the full record, such as the sheet or table where it is saved, so the reader can act without searching. Check the preview under each field: an empty value usually means a wrong field name.

## Avoid spamming people

If every item sends a message, people stop reading them, and the important one gets missed.

- **Notify on what needs action now**: a technical fault, an angry customer, a payment problem.
- **Batch the rest** into one daily summary at a fixed time, which you can build with a Schedule Trigger.
- **Pick one channel per kind of alert**, so people know where to look.
- **Test with yourself as the only recipient** before you publish. A wrong expression or a loop can send many messages to real customers, and you can't unsend them.

## Worked example

Ravi submits a technical request. The workflow routes it with a Switch, and the Technical output goes to a Slack node posting to `#support` with the message above. Billing and other topics send nothing now; they appear in the evening summary. The support team sees one short, complete card for each technical fault, and nothing else.

## Try it

1. Create a workflow with a **Manual Trigger** and an **Edit Fields** node that sets `name` to `Ravi`, `email` to `ravi@example.com` and `message` to a sentence of your choice.
2. Add a **Gmail** node (Send) or a **Send Email** node. Create its credential, set **To** to your own address, and build the subject and message from the fields with expressions.
3. Run the workflow and check the email: no empty fields, and the sender name filled in.
4. Clean up: delete the workflow. Keep the credential if you plan to send notifications from your own workflows; otherwise delete it too.

## Common mistakes

- Sending a test to a real customer or a busy channel instead of yourself.
- Notifying on every item, so the team starts ignoring the channel.
- Forgetting the signing secret on a self-hosted Slack API credential.
- Pasting a bot token into a node field instead of a credential.
- Long messages with no pointer to where the record lives.

## Key terms

- **SMTP**: the standard way to send email through a mail server.
- **Signing secret**: a value from a Slack app that lets n8n check that requests really come from Slack.
- **Bot token**: the secret that lets n8n act as a chat bot, such as a Telegram bot.
- **Chat id**: the number that identifies a Telegram chat to send to.
- **Daily summary (digest)**: one message that gathers many items, sent at a fixed time.
