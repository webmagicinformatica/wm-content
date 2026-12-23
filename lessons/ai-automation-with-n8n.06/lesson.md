# Triggers: manual, schedule, form and webhook

Your manager wants a sales summary in the team inbox every weekday at 9:00. A customer fills in a contact form at 11 at night. Your online shop tells another system that a new order has arrived. Each of these is a different reason for a workflow to start, and in n8n each one is a different **trigger**. A trigger is the first node of a workflow: it waits for something to happen and then starts a run with the data it received.

## The four triggers you will use most

| Trigger | What starts the workflow | Typical use |
|---|---|---|
| **Manual Trigger** | You select **Execute workflow** in the editor | Building and testing |
| **Schedule Trigger** | A time: every day at 9:00, every hour, or a custom rule | Daily reports, regular clean-ups |
| **n8n Form Trigger** | Someone submits a web form that n8n hosts | Requests, sign-ups, internal forms |
| **Webhook** | Another app sends an HTTP request to an n8n address | Events from other systems |

## Manual Trigger

The Manual Trigger runs only when you start it from the editor. It is the simplest way to try a few nodes. It never runs on its own, so it is not used for real work once a workflow is finished.

## Schedule Trigger

The Schedule Trigger starts the workflow at set times. You pick an interval such as **Minutes**, **Hours**, **Days**, **Weeks** or **Months** and set the details, for example "Days, at hour 9, minute 0". For unusual patterns there is **Custom (Cron)**, where you write a cron expression. A cron expression is a short code for a schedule: `0 9 * * 1-5` means 9:00 on Monday to Friday.

Times follow the **workflow's time zone** if you set one in the workflow settings, and otherwise the **instance time zone**. That is why the Docker command sets `GENERIC_TIMEZONE`. If your report arrives at the wrong hour, check the time zone first.

A schedule runs only after you **publish** the workflow.

## n8n Form Trigger

The **n8n Form Trigger** gives you a simple web form without any website of your own. You add fields such as text, email, dropdown and textarea, mark some as required, and give the form a title. Each submission starts the workflow once, and the answers arrive as **one item**, with one field per form field.

The form has two addresses:

- **Test URL**: works while you are building. Select **Execute step** or **Execute workflow** first, then submit the form, and the data appears in the editor.
- **Production URL**: works after you publish. Submissions run on their own, and you see them in the workflow's **Executions** list, not on the canvas.

## Webhook

A **webhook** is an address that another app calls to say "something happened, here is the data". The **Webhook** node gives your workflow such an address. Another app sends an **HTTP request** (the same kind of message a browser sends to a website) to that address, and the request body becomes the item.

Like the form, the Webhook node has a **test URL** and a **production URL**. For testing, select **Listen for test event** and then send the request; n8n listens for a short time (120 seconds at the time of writing). The production URL works once the workflow is published.

## App triggers

Many app nodes have their own triggers, for example a new Gmail message or a new row in Google Sheets. Some **poll**: they check the app every few minutes for something new. Others **receive events**: the app tells n8n straight away. Either way, they need a credential for the app and they start working after you publish.

A workflow can have more than one trigger. Each trigger is its own entry point, and each event starts its own execution.

## A note on localhost

If you self-host n8n on your own computer, its address is `localhost`, which only your computer can reach. Forms and webhooks work for tests in your own browser, but other apps on the internet cannot call your webhook until n8n has a public address. We cover this when we look at self-hosting properly. n8n Cloud gives you public addresses from the start.

## Worked example: picking triggers

- **The 9:00 sales summary**: Schedule Trigger, Days, at 9:00, with the right time zone.
- **The contact form**: n8n Form Trigger, published, with the production URL shared with customers.
- **The new order from the shop**: Webhook, with the production URL pasted into the shop's webhook settings.
- **Trying a new idea**: Manual Trigger.

## Try it

1. Create a new workflow named `Trigger test`.
2. Add a **Schedule Trigger**, choose **Days** and set the hour to 9. Do not publish.
3. Add an **n8n Form Trigger** to the same workflow, add one **Text** field called `name`, and select **Execute step**.
4. Open the test URL, submit your name, and look at the item in the output panel.
5. Clean up: delete the `Trigger test` workflow.

## Common mistakes

- **Using the test URL in real life.** It only works while you are testing in the editor. Share the production URL after you publish.
- **Forgetting to publish.** Schedules, production forms, production webhooks and app triggers do nothing until you publish.
- **Wrong time zone.** A 9:00 schedule can run at another hour if the workflow and instance time zones are not set.
- **Expecting outside apps to reach localhost.** They can't without a public address.

## Key terms

- **Trigger**: the node that starts a workflow.
- **Schedule Trigger**: starts a workflow at set times.
- **Cron expression**: a short code for a schedule.
- **n8n Form Trigger**: a web form hosted by n8n.
- **Webhook**: an address another app calls to send data.
- **Test URL / production URL**: the address for testing in the editor, and the address that works after publishing.
- **Polling**: checking an app regularly for something new.
