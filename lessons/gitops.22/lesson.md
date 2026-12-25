# Argo CD notifications: triggers, templates and services

A production application turned Degraded at 2 p.m. and nobody noticed until a customer complained at 4 p.m. The Argo CD UI showed it clearly in red the whole time, but nobody was looking. Argo CD's notifications send that information to where people and systems already are: a Slack channel, an email inbox, a paging tool or a GitHub commit.

Think of a fire alarm system: **triggers** are the smoke detectors, **templates** are the message on the alarm panel, and **services** are the phone numbers it calls.

## How it works

The **notifications controller** ships with Argo CD and runs in the `argocd` namespace. It watches Applications, and it reads two objects:

- `argocd-notifications-cm`: services, templates, triggers and default subscriptions.
- `argocd-notifications-secret`: tokens and passwords that the services need, referenced from the ConfigMap with `$name`.

When an Application changes, the controller checks each **trigger**. If a trigger's condition is true and someone is **subscribed** to it, the controller renders the trigger's **template** and sends it through the chosen **service**.

## Services

A service is a destination type and its connection settings. Built-in services include Slack, Microsoft Teams, email, GitHub (commit statuses and deployments), generic webhooks, PagerDuty, Opsgenie and Grafana annotations, among others.

```yaml
data:
  service.slack: |
    token: $slack-token
  service.webhook.deploy-log: |
    url: https://hooks.example.com/argocd
    headers:
      - name: Content-Type
        value: application/json
```

`$slack-token` is a key in `argocd-notifications-secret`, so the token itself never sits in the ConfigMap.

## Triggers

A trigger is a condition on the Application, written as an expression, plus the templates to send:

```yaml
  trigger.on-sync-failed: |
    - when: app.status.operationState != nil and app.status.operationState.phase in ['Error', 'Failed']
      oncePer: app.status.operationState?.syncResult?.revision
      send: [app-sync-failed]
  trigger.on-deployed: |
    - when: app.status.operationState != nil and app.status.operationState.phase in ['Succeeded'] and app.status.health.status == 'Healthy'
      oncePer: app.status.sync.revision
      send: [app-deployed]
```

`oncePer` stops repeats: here, the message is sent once per Git revision, not every time the app is reconciled.

You rarely write triggers from scratch. Argo CD publishes a **catalog** of ready-made triggers and templates, including `on-sync-succeeded`, `on-sync-failed`, `on-sync-running`, `on-health-degraded` and `on-deployed`. Apply it from the `notifications_catalog` folder of the Argo CD repository, or copy the parts you need into your own ConfigMap in Git.

## Templates

A template is the message, written with Go templates over the Application. It can have a different body per service:

```yaml
  context: |
    argocdUrl: https://argocd.example.com
  template.app-sync-failed: |
    message: |
      {{.app.metadata.name}} failed to sync revision {{.app.status.operationState.syncResult.revision}}.
      {{.context.argocdUrl}}/applications/{{.app.metadata.name}}
    github:
      status:
        state: failure
        label: argocd/{{.app.metadata.name}}
        targetURL: "{{.context.argocdUrl}}/applications/{{.app.metadata.name}}"
```

The `context` block holds shared values such as the UI address, so every message can link straight to the application.

## Subscriptions

Nothing is sent until something subscribes. Add an annotation to an Application, or to an AppProject to cover all its applications:

```yaml
metadata:
  annotations:
    notifications.argoproj.io/subscribe.on-sync-failed.slack: deploys
    notifications.argoproj.io/subscribe.on-health-degraded.slack: shop-oncall
```

The pattern is `notifications.argoproj.io/subscribe.<trigger>.<service>: <recipient>`, where the recipient is a channel, address or name the service understands; separate several with `;`. For rules that apply everywhere, use **default subscriptions** in the `subscriptions` key of `argocd-notifications-cm`, optionally limited to apps with certain labels.

## Testing without a real event

You don't need to break production to test a message:

```bash
argocd admin notifications trigger get
argocd admin notifications template get
argocd admin notifications template notify app-sync-failed shop --recipient slack:deploys
```

`trigger get` and `template get` list what is configured. `template notify` renders a template for a real application and sends it to the recipient you name. There is also `trigger run`, which evaluates a trigger's condition against an application and shows the result.

## Notifications as part of the GitOps record

A **GitHub commit status** template marks each commit with the result of its deployment, so anyone looking at a commit in GitHub can see whether it reached the cluster and whether it is healthy. That turns notifications into part of the record of which commit is running where, not just alerts.

## Worked example

The platform team commits `argocd-notifications-cm` with the Slack and GitHub services, the catalog triggers they use, and a default subscription that sends `on-sync-failed` for every production app to the `deploys` channel. The shop team adds `on-health-degraded` for their app to their own on-call channel. When `shop-prod` turns Degraded, the controller matches the trigger, renders the template, posts in Slack with a link to the UI, and sets a failed status on the GitHub commit.

## Try it

1. Apply the notifications catalog to a test Argo CD, or add one trigger and one template yourself.
2. Configure a `webhook` service that posts to a request-inspection service you control.
3. Annotate a test application with `notifications.argoproj.io/subscribe.on-sync-succeeded.<webhook-name>: ""` (a webhook needs no recipient).
4. Run `argocd admin notifications trigger run on-sync-succeeded <app>` to see whether the condition is currently true.
5. Sync the application and watch the real notification arrive.
6. Clean up: remove the annotation and the test service.

## Common mistakes

- Putting tokens in the ConfigMap instead of the Secret.
- Writing triggers without `oncePer`, so a message is sent on every reconcile.
- Configuring triggers and templates but no subscriptions, so nothing is sent.
- Sending everything to one busy channel until people mute it.

## Key terms

- **Trigger:** a condition on an Application that decides when to notify.
- **Template:** the message to send, per service.
- **Service:** a destination type such as Slack, email, a webhook or GitHub.
- **Subscription:** an annotation or default rule linking a trigger, a service and a recipient.
