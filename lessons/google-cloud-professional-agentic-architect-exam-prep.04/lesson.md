# Workflow Builder in Gemini Enterprise: agents without code

Every Monday, a support lead opens the ticket system, finds last week's escalations, summarises them and drafts an update for the managers. The work is the same each week, it uses company data, and it follows clear steps. This is the kind of job Workflow Builder in Gemini Enterprise is made for. A business user can turn the routine into an agent on a canvas, without writing code.

## What Gemini Enterprise is for

Gemini Enterprise is where employees use AI agents at work. It gives people a chat interface, plus agents that colleagues build and share.

- **For employees.** The users are people inside your organisation, not your customers. Customer-facing, step-by-step conversations belong in CX Agent Studio.
- **Over company data.** Connectors bring in sources such as documents, tickets and other business systems, so agents can search them.
- **With each user's permissions.** Results respect the user's own access. If you can't open a document yourself, the agent shouldn't show it to you either.

**Licensing note:** Gemini Enterprise is a paid edition. Editions, features and trials change, so check the current editions and the official pricing page before you plan a project around it. If you don't have access, you can practise the same ideas with prompts in Agent Platform Studio and grounding in Agent Search.

## How Workflow Builder works

Workflow Builder was formerly called Agent Designer. It gives you a canvas where you lay out an agent's work as a sequence of steps. Each step does one task with its own short instruction, and the output of one step becomes the input of the next. You can read the whole workflow from left to right.

| Building block | What it does | Example |
|---|---|---|
| Step | One task with its own instruction; its output feeds the next step | "Group these tickets by product" |
| Tool | An action a step can take | Searching, sending a message, creating a draft |
| Data source | A connected company system the step is allowed to search | The ticket system, a shared document store |
| Trigger | What starts the workflow | A person asking in chat or, where supported, a schedule or an event |

The tools you can add depend on what your admins have enabled. Trigger types, menu names and console paths are still changing for this product, so check the current Gemini Enterprise documentation for what is available to you.

## Worked example: the weekly escalation brief

Here is the Monday routine as a trigger and three steps:

1. **Trigger.** The support lead asks in chat, or a weekly schedule starts it.
2. **Find.** Search the ticket data source for escalations from the last seven days.
3. **Summarise.** Group those tickets by product and pick out the top issues.
4. **Draft.** Write an update email in a fixed format. The step only creates a draft. A person reads it and decides whether to send it.

Before you share the agent, open the **test panel**. Run a sample request and check the output of each step. Because every step has its own output, you can see exactly where a weak answer came from: a search that found the wrong tickets, a summary that missed a product, or a draft in the wrong format. Fix that one step's instruction and test again.

## Sharing and governing agents built by business users

Because business users build these agents, governance matters.

- **Who can build and share.** Admins decide who can create agents and who can share them, and with which groups.
- **What agents can reach.** Admins choose which tools and data connectors are available, so a builder can only reach what the organisation has approved.
- **Whose permissions apply.** A shared agent searches with the permissions of the person running it, not the builder's. Sharing an agent does not share access to the data.
- **Review before sharing widely.** Test with a few colleagues first, then share more widely once the outputs are reliable.

The exact admin settings are in the Gemini Enterprise admin documentation. Governance across many agents and teams comes up again when we look at Agent Registry and governance at scale.

## Limits of low-code and the hand-off to ADK

Low-code has limits, and knowing them is part of the architect's job.

| Workflow Builder | Agent Development Kit (ADK) |
|---|---|
| Business users on a canvas | Developers in code |
| Approved tools and connectors | Custom tools for any API |
| Tested in the test panel | Evalsets and tests in CI |
| Runs in Gemini Enterprise | Deploy to Cloud Run or Agent Runtime |

Move to code when:

- a step needs a **custom tool**, for example a call to an internal API that no connector covers;
- you need **version control** and **automated evaluation** that runs on every change;
- you need **your own runtime**, such as Cloud Run or Agent Runtime;
- you need **several agents working together** in patterns the canvas does not offer.

A useful approach: prove the workflow on the canvas with real users, then rebuild it in ADK when it outgrows the canvas. The steps you designed become the structure of the coded agent.

## Try it

This needs a Gemini Enterprise licence or trial. Don't start a paid edition just for this exercise.

1. Sign in to Gemini Enterprise with an account that is allowed to build agents.
2. Open the agent-building area and start a new workflow in Workflow Builder (check the current documentation for the exact menu path).
3. Add three steps named Find, Summarise and Draft, and give each a one-sentence instruction.
4. Connect one data source you are allowed to use, or use a small set of sample text with no personal data.
5. In the test panel, run a sample request and read the output of each step.
6. Change the Summarise instruction, run the same request again and compare.
7. Clean up: delete the test agent, and remove any data source you added only for this exercise.

## Exam tips

- Gemini Enterprise with Workflow Builder is for **employee-facing** agents over company data, built by business users. CX Agent Studio is for state-based **customer** conversations.
- Workflow Builder was **formerly Agent Designer**. Expect either name in older material.
- A shared agent uses the **running user's** permissions; sharing an agent does not share data access.
- Signals to move to ADK: custom API tools, automated evaluation on every change, your own runtime, and multi-agent designs.
- If a question mentions licensing, remember Gemini Enterprise is a paid edition; details are on the official pricing page.

## Key terms

- **Gemini Enterprise:** Google Cloud's paid edition where employees use and share AI agents over company data.
- **Workflow Builder:** the low-code canvas in Gemini Enterprise for building multi-step agents; formerly Agent Designer.
- **Step:** one task in a workflow, with its own instruction and output.
- **Trigger:** what starts a workflow, such as a chat request or, where supported, a schedule or event.
- **Test panel:** where you run sample requests and inspect each step's output before sharing.
- **Agent Development Kit (ADK):** the open-source framework for building agents in code.
