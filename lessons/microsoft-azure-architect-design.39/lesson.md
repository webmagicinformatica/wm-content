# Serverless solutions: Azure Functions hosting plans, Durable Functions and Azure Logic Apps

An online shop wants three things: send a receipt when an order is placed, process a thousand supplier files every night and combine the results, and copy new rows from a SaaS CRM into a spreadsheet without anyone writing code. All three are serverless jobs, and they land on different services and plans.

## Azure Functions: triggers and bindings

**Azure Functions** runs small pieces of code when something happens. A **trigger** starts the function: HTTP, a timer, Azure Queue Storage, Azure Service Bus, Azure Event Hubs, Azure Event Grid, Azure Cosmos DB change feed or a new blob. **Bindings** connect inputs and outputs declaratively, so the code doesn't need client set-up for each service.

## Hosting plans

| Plan | Key features | When to choose it |
|---|---|---|
| **Flex Consumption** | Fast event-driven scaling, scale to zero, optional always-ready instances, VNet integration, per-execution billing; Linux | The recommended serverless plan for new apps |
| **Premium** | Pre-warmed instances (no cold start), longer runs, VNet, more powerful instances | Steady or latency-sensitive event processing |
| **Dedicated** (App Service plan) | Runs on an App Service plan you already pay for | Predictable load, existing plans, full App Service features |
| **Container Apps hosting** | Functions in an Azure Container Apps environment | Functions alongside containerised microservices |

The older **Consumption** plan is legacy. The **Linux Consumption** plan gets no new features and retires on **30 September 2028**, so new designs use Flex Consumption. Check the current documentation for regions and limits.

## Durable Functions

Plain functions are stateless and short. **Durable Functions** adds orchestrations written as code, with state kept for you:

- **Function chaining:** run steps in order, passing results along.
- **Fan-out and fan-in:** start many activities in parallel, wait for all, then aggregate.
- **Human interaction:** wait for an approval event with a timeout.
- **Durable timers** and long-running workflows that survive restarts.

## Azure Logic Apps

**Azure Logic Apps** builds workflows in a visual designer with more than 1,400 connectors to SaaS and enterprise systems.

- **Consumption:** multitenant, pay per action, quick to start.
- **Standard:** single-tenant, runs on its own plan, VNet integration, stateful and stateless workflows, several workflows in one app.

Choose Logic Apps when the work is mostly connecting systems; choose Functions when the work is mostly code.

## Azure App Service

For an always-on web app or API, **Azure App Service** is often simpler than Functions: deployment slots, custom domains, authentication and autoscale on a plan you size yourself.

## Worked example

- **Receipt on order placed:** an Azure Function on **Flex Consumption** with a Service Bus trigger, sending email through a binding or SDK. It scales with orders and costs almost nothing when idle.
- **Nightly supplier files:** a **Durable Functions** orchestration that fans out one activity per file, waits for all thousand, then fans in to write a summary.
- **CRM rows to a spreadsheet:** a **Logic Apps** Consumption workflow with the CRM and spreadsheet connectors, built without code.
- If the receipt function must reach a database through a private endpoint, Flex Consumption or Premium give VNet integration.

## Try it

1. In Cloud Shell, list the plans' regions: `az functionapp list-flexconsumption-locations --output table`.
2. Create a resource group and a Flex Consumption app: `az group create -n rg-az305-func -l <region>`, then `az storage account create -n <unique> -g rg-az305-func -l <region> --sku Standard_LRS` and `az functionapp create -n <unique-app> -g rg-az305-func --storage-account <unique> --flexconsumption-location <region> --runtime python --runtime-version 3.11`.
3. Clean up: `az group delete -n rg-az305-func --yes`.

## Exam tips

- "Connect SaaS apps with no code" points to Logic Apps.
- "Fan out to process many items, then aggregate" points to Durable Functions.
- "Serverless with private network access" points to Flex Consumption or Premium.
- "No cold start for an always-busy event processor" points to Premium (or always-ready instances on Flex Consumption).

## Key terms

- **Trigger:** the event that starts a function.
- **Binding:** a declarative connection to an input or output service.
- **Cold start:** the delay when a new instance starts for the first request.
- **Orchestration:** a Durable Functions workflow that calls activities and keeps state.
- **Connector:** a prebuilt Logic Apps integration with a service.
