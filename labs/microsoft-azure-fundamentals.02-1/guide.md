# Lab: Build a serverless workflow with Azure Logic Apps and see consumption-based billing

## Goal

See serverless and the consumption-based model in action: build a Logic App on the Consumption plan that answers an HTTP request, call it a few times, and read its run history and what each run is billed for. There's no server to choose, size or patch.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash).
- **Time:** about 20 minutes.
- **Cost:** a Consumption logic app is billed per action that runs, at a tiny price each, and nothing while it's idle. A few test runs cost a fraction of a cent. Delete it at the end.

## Before you start

You need `rg-az900-labs` and your region from the first lab. Watch the lessons on the consumption-based model and serverless in this section.

## Create the logic app

1. In the portal search bar, type `Logic apps`, select **Logic apps**, then **+ Add**.
2. Choose the **Consumption** plan (**Multi-tenant**) and select **Select**.
3. On the **Basics** tab, enter:
   - **Resource group:** `rg-az900-labs`
   - **Logic App name:** `la-az900-hello`
   - **Region:** `<your-region>`
4. Select **Review + create**, then **Create**. When the deployment completes, select **Go to resource**.

Notice what you didn't choose: no VM size, no operating system, no number of instances. The platform runs your workflow when it's triggered.

## Design the workflow

5. In the left menu, select **Development Tools > Logic app designer**.
6. Select **Add a trigger**, search for `Request` and choose **When an HTTP request is received**. Leave the settings as they are.
7. Select **+** under the trigger > **Add an action**, search for `Response` and choose **Response** (Request). Set:
   - **Status Code:** `200`
   - **Body:** `Hello from a serverless workflow`
8. Select **Save** on the designer toolbar. The trigger now shows an **HTTP URL**. Select the copy icon next to it.

The URL contains a signature that lets anyone who has it run the workflow: don't share it.

## Call it and read the runs

9. Open **Cloud Shell** (Bash) from the portal's top bar and run (paste your URL between the quotes):

   ```bash
   URL='<paste the HTTP URL here>'
   for i in 1 2 3; do curl -s -X POST "$URL"; echo; done
   ```

   Expected: `Hello from a serverless workflow` three times.
10. Back in the logic app, select **Overview** > **Run history** (or **Runs history**). Three runs with status **Succeeded** are listed. Open one: each step shows a green tick, its duration and its inputs and outputs.
11. Read what you pay for: on the Consumption plan, each trigger and action execution is metered. These runs used two executions each (the trigger and the Response action). When nobody calls the workflow, there's nothing to pay for compute.

## Compare

12. Write one line for each: when would you choose a serverless option (Logic Apps, Azure Functions) over a virtual machine for this "answer an HTTP request" job, and when would you not? Think about unpredictable traffic, idle time, long-running work and control over the operating system.

## Check your work

- `curl` printed the greeting three times.
- **Run history** shows three successful runs, each with a trigger and a Response step.

## Clean up

13. On the logic app's **Overview**, select **Delete** and confirm. Keep `rg-az900-labs` for the next labs.

## Troubleshooting

- **`curl` returns an error about the signature or `401`:** the URL was cut off when you pasted it. Copy it again from the trigger and keep the single quotes around it.
- **No HTTP URL appears on the trigger:** save the workflow first; the URL is generated on save.
- **Runs show `Failed`:** open the run and the red step to read the error. Check that the Response action is connected after the trigger.
