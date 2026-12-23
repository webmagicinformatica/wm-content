# n8n in one picture: workflows, nodes, triggers and executions

The first time you open n8n, you see a large empty grid, a plus button and a few menus. Within a few minutes you can have three boxes on that grid that read a form, tidy the answers and send an email. This page names every part you will use, so the editor makes sense before you build anything.

## What n8n is

**n8n** (say "n-eight-n") is a workflow automation tool with a visual editor. You build a workflow by placing boxes and connecting them. It comes with hundreds of built-in integrations, for apps such as Gmail, Google Sheets, Slack and Telegram, plus AI nodes that work with language models. You mostly fill in fields; code is optional.

## The editor: canvas, nodes and connections

| Part | What it is |
|---|---|
| **Canvas** | The grid where you lay out a workflow |
| **Node** | One box on the canvas; each node does one job |
| **Connection** | The line between two nodes; data flows along it from left to right |
| **Nodes panel** | The list you open with the plus button to search for and add nodes |

There are two main kinds of node:

- **Trigger nodes** start a workflow. Each workflow begins with one. Examples: Manual Trigger (you click a button), Schedule Trigger (a time of day), n8n Form Trigger (someone submits a form) and app triggers such as a new Gmail message.
- **Action nodes** do the work: change data, make a decision, save a row, send a message or call an AI model.

Open a node by double-clicking it. You see three panels: the **input** on the left (the data the node received), the node's **settings** in the middle, and the **output** on the right (the data it produced).

## Items: the data that flows between nodes

The data that travels along a connection is a list of **items**. One item is one record: one form reply, one email, one spreadsheet row. Each item holds named fields, such as `name`, `email` and `message`.

You can look at the same items in three views in the input and output panels:

- **Table**: one row per item, one column per field. Easiest to read.
- **JSON**: the raw data as field names and values. JSON is a common text format for data.
- **Schema**: the list of field names and their types, without all the values.

Most nodes run once for each item they receive. Items are covered in more detail when we look at how data moves between nodes.

## Executions: one run of a workflow

An **execution** is one run of a workflow, from the trigger to the last node. Each time the form is submitted, or the schedule fires, n8n creates a new execution.

The **Executions** tab of a workflow keeps the history. Each entry shows whether the run succeeded or failed, when it started and how long it took. Open one and you can click any node to see exactly what it received and what it produced in that run. This is how you find out what happened when something goes wrong.

## Testing while you build, running in production

There are two ways a workflow runs:

| | Manual runs | Production runs |
|---|---|---|
| Started by | You, in the editor | The trigger, on its own |
| How | **Execute workflow** runs the whole workflow; **Execute step** runs one node | Publish the workflow and its triggers start listening |
| Used for | Building and testing | Real work, day to day |

While you build, you run the workflow by hand and look at each node's output. When it works, you **publish** it. From then on its triggers start runs on their own, even when the editor is closed. Publishing is covered in detail later.

## Worked example: a three-node workflow

Picture a small workflow with three nodes:

1. **n8n Form Trigger**: a contact form with Name, Email and Message.
2. **Edit Fields (Set)**: tidies the answers, for example turning the email into lower case.
3. **Gmail**: sends a thank-you email to the person.

Someone submits the form. That is one execution with one item. The trigger outputs the item with three fields. Edit Fields receives it, changes the email field and passes it on. Gmail receives the tidied item and sends the email. Later, in the Executions tab, you open that run and click Edit Fields to see its input and output side by side.

## The licence in one line

n8n is **fair-code**: its source code is public, and the Sustainable Use License lets you self-host it for free for your own internal business use. If you want to resell it or offer it as a service to others, check the licence page and n8n's terms first.

## Try it

You can do this once you have your own n8n running.

1. Create a new workflow and click the plus button. Search the nodes panel for **Manual Trigger** and add it.
2. Click the plus on the right of the trigger and add an **Edit Fields (Set)** node. Add one field, `note`, with the value `testing`.
3. Click **Execute workflow**. Double-click Edit Fields and look at its output in Table, JSON and Schema views.
4. Open the **Executions** tab and find the run you just made.
5. Clean up: delete the workflow, or keep it to experiment with.

## Common mistakes

- **Looking for a Save button.** n8n saves your edits automatically as a draft.
- **Expecting a workflow to run on its own before it is published.** Manual runs only happen when you click. Publish when it is ready.
- **Reading only the last node.** When a result looks wrong, open each node's input and output, in order, to find where it changed.
- **Ignoring the Executions tab.** It is the first place to look when someone says "it didn't work".

## Key terms

- **Canvas**: the grid where you build a workflow.
- **Node**: one box on the canvas that does one job.
- **Trigger node**: the node that starts a workflow.
- **Action node**: a node that does work, such as saving or sending.
- **Connection**: the line that carries items from one node to the next.
- **Item**: one record of data, such as one form reply.
- **Execution**: one run of a workflow.
- **Publish**: put a workflow into production so its triggers run on their own.
