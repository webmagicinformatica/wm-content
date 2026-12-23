# n8n Cloud or self-hosted: choosing where to run it

A small travel agency wants to automate its enquiry inbox. The owner asks two questions: what will it cost, and who looks after it? A hospital IT team asks a different question: where will patient messages be stored? n8n can run in two places, and the right one depends on which of these questions matters most to you.

## Two ways to run n8n

**n8n Cloud** is n8n run for you by n8n. You sign up, open the editor in your browser and start building. n8n installs it, updates it, keeps it running and backs it up.

**Self-hosted n8n** is n8n you run yourself, on your own computer or on a server you control. The free version is the **Community Edition**. You do the installing, updates, backups and security.

## n8n Cloud

- **Setup**: none beyond creating an account.
- **Cost**: paid plans after a free trial. At the time of writing, the trial gives you 14 days of the Pro plan's features with a capped number of executions. Plan names and prices change, so check the current pricing page.
- **Updates and uptime**: handled by n8n.
- **Data**: your workflows, credentials and execution data are stored on n8n's servers.
- **AI**: you can connect your own AI model API keys. Some plans also include AI credits for certain features; check the current plan details.

When a trial ends and you don't upgrade, the trial expires and n8n **deletes your instance**. The current documentation gives you 90 days after the trial ends to download your workflows. Don't rely on that: export any workflow you want to keep before the trial ends.

## Self-hosted Community Edition

- **Setup**: you install it. From n8n 3.0, self-hosting is supported **only with Docker**; the older npm install is no longer supported. Docker runs an app in a container with everything it needs.
- **Cost**: the software is free. You pay for the computer or server, and your own time.
- **Updates, backups and security**: your job.
- **Data**: stays on your machine or your server.
- **AI**: you bring your own API key for a model provider.

Some features are only in the paid editions, on Cloud or self-hosted with a licence. The Community Edition does not include sharing workflows and credentials with other users, team projects, custom variables, environments, external secrets, single sign-on (SSO), log streaming or Git-based version control. For one person learning and building, none of these are needed.

## Data and privacy

Where your data lives is often the deciding question. Every execution can store the data that passed through each node: names, emails, messages, order details. On n8n Cloud that data is stored by n8n. Self-hosted, it stays on infrastructure you control.

Some companies **must** self-host. A bank, a hospital or a government team may have rules that customer data never leaves its own network or its own country. Others simply prefer to control backups and access themselves.

## Side by side

| | n8n Cloud | Self-hosted (Community Edition) |
|---|---|---|
| Cost | Free trial, then a paid plan | Free software; you pay for the machine |
| Setup | Sign up in a browser | Install Docker, run n8n |
| Updates and backups | Done by n8n | Done by you |
| Data location | n8n's servers | Your computer or server |
| Team features | In paid plans | Mostly in paid editions |
| Best for | Getting started fast, no IT work | Full control, data rules, low running cost |

## Worked example: two teams, two choices

**The travel agency** has four staff and no IT person. They want a form and an AI reply drafter running by next week. n8n Cloud fits: nothing to install or patch, and the monthly plan cost is predictable.

**The hospital IT team** must keep patient messages inside its own network. It already runs servers and has people who patch them. Self-hosted n8n fits: the data stays inside, and the team controls access and backups.

## For the labs

Either option works for the labs.

- **Self-hosted** needs Docker Desktop on your computer. It is free, your work stays on your machine, and it does not expire.
- **n8n Cloud** needs only a browser. Note the trial end date. Before it ends, download the workflows you want to keep or move to a paid plan.

Not sure? If Docker Desktop runs on your computer, start self-hosted. You can move a workflow between the two later by downloading it and importing it.

For the AI labs, you bring an API key from a model provider. A free-tier key from Google AI Studio works for learning.

## Try it

1. Write down your situation: Do you have Docker Desktop, or can you install it? Will you send real customer data through n8n? Do you need others to edit your workflows?
2. Open the n8n pricing page and read what the current trial and plans include.
3. Decide on Cloud or self-hosted for the labs, and note why in one sentence.
4. If you choose Cloud, put the trial end date in your calendar with a reminder to export workflows two days before.

## Common mistakes

- **Losing work when a trial ends.** Export workflows before the trial date, not after.
- **Thinking self-hosted means no cost.** The software is free, but your time, the server and backups are real costs.
- **Following an old npm install guide.** From n8n 3.0, use Docker.
- **Sending real customer data while learning.** Use made-up data in the labs, whichever option you choose.

## Key terms

- **n8n Cloud**: n8n run, updated and backed up by n8n.
- **Self-hosted**: n8n run by you on your own computer or server.
- **Community Edition**: the free self-hosted version of n8n.
- **Docker**: a tool that runs an app in a container with everything it needs.
- **Free trial**: a limited period of Pro features on n8n Cloud; the instance is deleted if you don't upgrade.
- **Paid editions**: plans that add team features such as sharing, SSO and Git version control.
