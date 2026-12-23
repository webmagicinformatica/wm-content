# Save, publish and executions: from draft to running in production

Your request desk works perfectly when you test it. You share the form link with the team, go home, and the next morning there is nothing in the history. The workflow was never switched on. In n8n, building a workflow and running it for real are two separate states: a **draft** that you edit, and a **published** version that runs in **production**, meaning for real, on its own, without you in the editor. This topic shows how to move between the two and how to read what happened in every run.

## Drafts save themselves

n8n saves your edits automatically, within a few seconds. There is no Save button to remember. Everything you change is part of the **draft** until you publish it.

## Publish: switching the triggers on

The **Publish** button sits in the canvas header. You can also press **Shift+P**. A dialog lets you give the version a name and a description, then publishes it. Publishing turns on the workflow's triggers:

- the **production URLs** of forms and webhooks start accepting submissions;
- **schedules** start running at their set times;
- **app triggers** start polling or receiving events.

The button shows the state: disabled when there is nothing new to publish, published and up to date, or published with changes not yet live. If some triggers fail to start, n8n tells you, so read the message after you publish.

## Editing a published workflow

Production always runs the **published version**. When you edit a published workflow, your changes go into a new draft. The running version **does not change** until you publish again. So you can fix and test calmly while the live version keeps working, and your half-finished edits never reach customers.

To stop a workflow, **unpublish** it from the menu next to the Publish button (or press **Ctrl+U**, **Cmd+U** on a Mac). Its triggers stop.

## Manual runs and production runs

| | Manual (test) run | Production run |
|---|---|---|
| Started by | You, with **Execute workflow** or **Execute step** | A trigger, after publishing |
| Uses | The draft, and any pinned data | The published version and real data |
| Data shows | On the canvas, in each node | In the **Executions** list |

Which runs are kept is set in the workflow settings (the three-dot menu > **Settings**): **Save failed production executions**, **Save successful production executions**, **Save manual executions** and **Save execution progress**. Keep failed runs saved; they are the ones you will want to look at.

## The Executions list

Open the workflow's **Executions** tab to see its runs: each with a **status** (such as success or error), the start time and the **duration**. Select one to open it. You see the workflow as it ran, and you can open each node to read the exact items it received and produced. This is where you find out what data a failed run had and which node stopped it.

To fix a run, open it and select **Debug in editor** (for a failed run) or **Copy to editor** (for a successful one). n8n copies that run's data into the editor and pins it to the first node, so you can repeat the run with the same data while you fix the workflow. This is available on all n8n Cloud plans and on a self-hosted n8n with the free registered Community licence or a paid edition.

## Version history

The **history** icon in the header opens the **version history**. From there you can:

- **restore** an earlier version to work on it, without changing what runs in production;
- **publish** another version, for example to go back to the last one that worked;
- **unpublish** the workflow;
- **name** a version, such as `v1 routing`, so it is easy to find later. Named versions are kept when older history is cleared. Naming versions and how far back the history goes depend on your plan (on the free self-hosted edition, about the last 24 hours); check the current documentation.

## Keeping workflows findable

As the number of workflows grows, give each a clear **name** that says what it does (`Request desk`, not `My workflow 3`). Add **tags** such as `support` or `finance`, and group workflows in **folders**. On a self-hosted n8n, folders need the free registered Community licence.

## Worked example

You publish `Request desk`. Three requests arrive overnight through the production form URL. In the morning the Executions list shows two successes and one error. You open the error, see that the Switch node failed on a topic it didn't expect, select **Debug in editor**, fix the rule, test with the same data, and publish again. The two good runs were never affected, and the fix applies from the next request.

## Try it

1. Open `Hello n8n`. Find the **Publish** button in the header and open the menu next to it to see the options. Close the menu without choosing anything.
2. Open the **Executions** tab and open your earlier manual run. Select the Edit Fields node and read its output.
3. Open the workflow **Settings** from the three-dot menu and read the four "Save ... executions" options. Close without changing them.
4. Select the **history** icon and look at the versions n8n has saved while you edited.
5. Clean up: nothing to clean up, because you didn't change anything.

## Common mistakes

- **Sharing a form and forgetting to publish.** Nothing runs until you do.
- **Thinking an edit changes the live workflow.** It doesn't, until you publish again.
- **Not saving failed executions.** Then there is nothing to debug.
- **Fixing blind.** Open the failed execution first and read the data each node had.

## Key terms

- **Draft**: your saved but unpublished edits.
- **Publish**: puts a version into production and turns its triggers on.
- **Production**: the workflow running for real, on its own.
- **Execution**: one run of a workflow, with each node's data.
- **Debug in editor / Copy to editor**: load a past run's data into the editor.
- **Version history**: earlier versions you can restore, publish or name.
