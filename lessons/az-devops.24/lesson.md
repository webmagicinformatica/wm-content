# Notifications, service hooks and Microsoft Teams integration

A production deployment fails at 2 a.m. The release engineer finds out the next morning from an angry message, even though Azure DevOps knew within seconds. Events only help when they reach the right person or system. Azure DevOps and GitHub give you three ways to send them out: notifications for people, service hooks and webhooks for systems, and chat apps for team awareness.

## Azure DevOps notifications

A notification is an email (or a message to team members) sent when something you subscribed to happens. Subscriptions exist at four levels:

- **Personal**: in **User settings > Notifications**. You choose what you want to hear about, and you can opt out of shared subscriptions.
- **Team**: in **Project settings > Notifications**, for one team. Delivery can go to all team members, members by role, or a team email address.
- **Project**: also in project settings, for everyone in the project.
- **Organization**: in **Organization settings > Global notifications**. These are the defaults, such as "a pull request you are a reviewer on is updated". Admins can turn defaults off for everyone.

Each subscription has a category (work item, code or pull request, build, release, and others) and filters. For example: "a build completes with status Failed in the pipeline `octo-app-ci`", or "a work item assigned to me changes state". Good filters are what keep notifications useful.

## Service hooks: Azure DevOps events to other systems

A **service hook** sends an Azure DevOps event to another service, with no person in the loop. You create one in **Project settings > Service hooks > Create subscription**: pick a service, an event and filters, then the action.

| Common events | Common targets |
|---|---|
| Work item created or updated | Web Hooks (any HTTPS endpoint) |
| Code pushed, pull request created or updated | Azure Service Bus |
| Build completed | Azure Storage queues |
| Release deployment completed | Slack, Jenkins and others |

A web hook target receives a JSON payload describing the event, such as the build result and the pipeline name. Azure Service Bus and Azure Storage queues are useful when the receiver may be offline: the message waits in the queue until something processes it.

## GitHub webhooks

In GitHub, you add a webhook to a repository or an organization under **Settings > Webhooks > Add webhook**. You set:

- **Payload URL**: the HTTPS endpoint that receives the events, for example `https://hooks.example.com/github`.
- **Content type**: `application/json` is the usual choice.
- **Secret**: a random string. GitHub uses it to sign each payload with HMAC SHA-256 and sends the result in the `X-Hub-Signature-256` header.
- **Events**: just the push event, everything, or individual events such as pull requests, issues or workflow runs.

GitHub Apps receive webhooks too. They are configured once on the app, and each installation sends events for the repositories it can access. The **Recent Deliveries** tab shows each request and response, and lets you redeliver one.

### Building a safe receiver

Your endpoint is on the internet, so anyone can send it a request. Check the signature before you trust the body:

```python
import hashlib
import hmac

def is_from_github(secret: bytes, body: bytes, signature: str) -> bool:
    expected = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
```

Use the raw request body, not a re-encoded copy, and a constant-time comparison such as `hmac.compare_digest`. Also:

- Use HTTPS only, and keep the secret in a secret store, not in code.
- Reply quickly with a success status and do the slow work later, from a queue.
- Make the receiver **retry-safe**. Deliveries can be repeated, so use the delivery ID (`X-GitHub-Delivery`) to skip events you have already handled.

## Microsoft Teams integration

Chat apps put events where the team already talks.

- The **Azure Boards**, **Azure Pipelines** and **Azure Repos** apps for Microsoft Teams subscribe a channel to work item, pipeline or repository events, for example `@azure pipelines subscribe` followed by the pipeline URL.
- The **GitHub** app for Teams subscribes a channel to a repository with `@github subscribe my-org/octo-app`, and you can narrow it to features such as pull requests or releases.

Keep noisy events out of busy channels. A channel that shows every commit and every successful build soon gets muted, and then nobody sees the failure that matters. Send successes to a quiet channel, or not at all, and failures and approvals to the team channel.

## Choosing

- **People** who need to act: notifications with tight filters.
- **Systems** that react: service hooks in Azure DevOps, webhooks in GitHub.
- **Team awareness**: the Teams apps, with only the events the team cares about.

## Try it

1. In an Azure DevOps project, open **User settings > Notifications > New subscription**, choose **Build > A build fails**, and save.
2. Open **Project settings > Service hooks > Create subscription > Web Hooks**, choose **Build completed**, and point it at a request-inspection endpoint you control. Use **Test** to send a sample payload.
3. In a GitHub repository, add a webhook with a secret, trigger a push, and open **Recent Deliveries** to see the headers.
4. Clean up: delete the service hook subscription, the GitHub webhook and the personal notification subscription.

## Exam tips

- Notifications are for people; service hooks (Azure DevOps) and webhooks (GitHub) are for systems.
- Organization-level default subscriptions are managed in Organization settings > Global notifications.
- Verify GitHub payloads with the secret and the `X-Hub-Signature-256` header.
- Use Azure Service Bus or Azure Storage queues as a service hook target when the receiver may be unavailable.
- Teams apps subscribe a channel; keep subscriptions filtered to avoid noise.

## Key terms

- **Subscription**: a rule that says which events produce a notification or service hook call, and for whom.
- **Service hook**: an Azure DevOps subscription that sends an event to an external service.
- **Webhook**: an HTTP POST that GitHub sends to your endpoint when an event happens.
- **Payload signature**: an HMAC of the request body that proves it came from the sender who holds the secret.
