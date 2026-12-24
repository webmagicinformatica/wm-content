# Scenario review: messaging, Functions, security and monitoring

Questions on messaging, serverless code, secrets and telemetry are full of near-misses. The way through is the same each time: find the **clue words**, map them to **one feature**, check the constraints, and name the **trap** before you choose. Here are eight worked scenarios from the connect-and-consume and secure-and-monitor skill areas.

## Messaging

**1. Reliable, ordered work.** *"Every order must be processed, in order for each customer, and a message sent twice by a retrying client must be processed once."*
- Clue words: *every order processed*, *in order per customer*, *sent twice*.
- Answer: an **Azure Service Bus queue** with **sessions** (`session_id` set to the customer) and **duplicate detection** (based on `message_id`). Receive in **peek-lock** mode and call `complete_message` after the work succeeds; renew long locks with `AutoLockRenewer`.
- Trap: **Event Grid**, which pushes notifications that something happened, not work items; or **receive-and-delete** mode, which loses a message if the worker crashes.

**2. Fan-out with filters.** *"Billing gets every order, shipping only gets orders where `region = 'EU'`, and messages that keep failing must be kept for inspection."*
- Clue words: *every consumer gets a copy*, *only where*, *kept for inspection*.
- Answer: a **topic** with one **subscription** per consumer (Standard or Premium tier). An equality match on a property is a **correlation filter**; ranges or expressions need a **SQL filter**. Failing messages move to the **dead-letter queue** after the max delivery count (10 by default); read it with `sub_queue=ServiceBusSubQueue.DEAD_LETTER` and check `dead_letter_reason`.
- Trap: the **Basic** tier, which has queues only.

**3. Reacting to events.** *"When a file lands in a storage account's `images` folder, notify a handler. Events that can't be delivered must not be lost."*
- Clue words: *when something happens*, *only this folder*, *must not be lost*.
- Answer: an **Event Grid system topic** with an event subscription that filters on **subject begins with** and **subject ends with**, and **dead-lettering** to a Blob Storage container. Event Grid retries with exponential back-off for up to 24 hours or 30 attempts by default. Your own app publishes to a **custom topic**, and **CloudEvents** need `id`, `source`, `type` and `specversion`.
- Trap: assuming failed events are kept; without dead-lettering they are **dropped**. Webhook handlers must also pass **validation**, which the Functions Event Grid trigger does for you.

## Azure Functions

**4. A serverless Python API with no connection strings.** *"A Python HTTP API should scale per use, reach a virtual network, and read from Service Bus without a connection string."*
- Clue words: *scale per use*, *virtual network*, *without a connection string*.
- Answer: **Flex Consumption** hosting, the **v2 programming model** (decorators in `function_app.py`), and an **identity-based connection**: an app setting such as `ServiceBusConnection__fullyQualifiedNamespace` plus a data role for the managed identity.
- Trap: the **Linux Consumption** plan, which retires on 30 September 2028; or treating a **function key** as user sign-in. Authorization levels control keys; users sign in through App Service authentication with Microsoft Entra ID.

## Secrets and configuration

**5. Rotating a password.** *"A database password rotates every 60 days, and the app must keep working through the change."*
- Clue words: *rotates*, *keep working*.
- Answer: the app reads the **latest version** with `get_secret(name)` and the **Key Vault Secrets User** role. Rotation code needs **Key Vault Secrets Officer**, often run by a function on the `SecretNearExpiry` event from Event Grid, with **two credentials** so one is always valid.
- Trap: pinning a secret version in code, or giving the app Secrets Officer. Unversioned Key Vault references refresh within 24 hours or on restart.

**6. Settings per environment, changed live.** *"The same setting needs a different value in test and production, a change must apply without a restart, and one value is a secret."*
- Clue words: *per environment*, *without a restart*, *a secret*.
- Answer: **Azure App Configuration** with **labels** selected by `label_filter`, dynamic **refresh** with a sentinel key (`refresh_on=[WatchKey(...)]` and `refresh()`), and a **Key Vault reference** for the secret, read with `keyvault_credential`.
- Trap: storing the secret as a plain App Configuration value.

## Monitoring

**7. Tracing across services.** *"Follow one request from the API into the worker, show each as its own node on the application map, and time a custom step."*
- Clue words: *across services*, *own node*, *custom step*.
- Answer: the **Azure Monitor OpenTelemetry Distro** with `configure_azure_monitor()` and `APPLICATIONINSIGHTS_CONNECTION_STRING`; set `OTEL_SERVICE_NAME` per service; wrap the step in `tracer.start_as_current_span(...)`. Context travels in the W3C `traceparent` header.
- Trap: the classic Application Insights SDKs, which are legacy.

**8. Tail latency and alerts.** *"Show 95th percentile latency every five minutes, alert when failures rise, and follow a failed request into its dependencies."*
- Clue words: *95th percentile*, *alert*, *follow into dependencies*.
- Answer: `percentiles(duration, 95) by bin(timestamp, 5m)`, a failure rate from `countif(success == false)`, a `join` on `operation_Id`, and a **log search alert rule** with an action group.
- Trap: `avg(duration)`, which hides slow requests.

## Try it

1. Cover the answers and write the clue words for two scenarios.
2. Name the feature, role or setting each clue points to.
3. Check yourself against the matching lesson notes.
4. Nothing to clean up.

## Exam tips

- Work that must be processed reliably: Service Bus. Reacting to something that happened: Event Grid.
- "In order per customer" means sessions; "sent twice" means duplicate detection.
- Event Grid drops undeliverable events unless dead-lettering is configured.
- Identity-based connections use suffixes such as `__fullyQualifiedNamespace` plus a role.
- Tail latency needs percentiles, not averages.

## Key terms

- **Peek-lock**: a receive mode that locks a message until you settle it.
- **Dead-letter queue**: a sub-queue for messages that can't be processed.
- **Sentinel key**: a key whose change tells the app to reload its settings.
