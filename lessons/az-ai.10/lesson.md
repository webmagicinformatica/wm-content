# Foundry IQ: grounding an agent in your own knowledge

An employee asks the company's expenses agent, "How much can I claim for a taxi?" The agent gives a confident, sensible-sounding number. The trouble is that it made the number up: the model has never seen your expenses policy. To answer correctly, the agent has to look in your documents and show where the answer came from. In Microsoft Foundry, that is the job of **Foundry IQ**.

## What Foundry IQ is

**Foundry IQ** is the knowledge layer of Microsoft Foundry. It is built on Azure AI Search (Microsoft now presents Azure AI Search as Foundry IQ), and it applies the retrieval-augmented generation (RAG) idea for you: find the relevant passages, give them to the model, and return an answer with **citations**.

The main building block is a **knowledge base**: a reusable, configurable collection of **knowledge sources**, such as:

- files you upload (for example a Word or PDF policy);
- Azure Blob Storage containers;
- SharePoint sites;
- OneLake (Microsoft Fabric) data;
- the public web;
- existing search indexes.

You create the knowledge base once. **Several agents can share it**, and when the documents change, every agent that uses it sees the new content.

## Agentic retrieval

A simple search sends the user's question to an index as it is. Foundry IQ uses **agentic retrieval**, which works harder on the question:

1. **Plan**: a model breaks a complex question into **subqueries**. "Can I claim a taxi and a hotel breakfast on the same trip?" becomes one query about taxis and one about meals.
2. **Search in parallel**: the subqueries run at the same time across the knowledge sources.
3. **Rerank**: the results are semantically reranked, so the most relevant passages come first.
4. **Return**: the best passages go back with references, and the agent writes an answer with **citations**.

You can choose how much reasoning retrieval uses (for example minimal, low or medium effort): more effort can find better passages but takes longer and costs more.

Foundry IQ also **honours document permissions**: when a source has access controls, users only get answers from documents they are allowed to read.

## Connecting it to an agent

In the Foundry portal, knowledge lives under **Knowledge** in the Build area. The steps, at a high level:

1. **Create a search resource** for Foundry IQ (an Azure AI Search resource), in the same resource group as your Foundry resource. Pick a pricing tier; the portal asks you to acknowledge the cost.
2. **Create a knowledge base** with a name and a description, for example `expenses-documentation`.
3. **Add knowledge sources**, for example **Upload files** with your policy document, and keep the default embedding model.
4. **Give the project access**: in the Azure portal, on the search resource, assign the **Search Index Data Reader** role to the **Foundry project's managed identity** (Access control (IAM) > Add role assignment > Managed identity).
5. **Use it in an agent**: from the knowledge base page, choose the agent that should use it.

Behind the scenes, the knowledge base is exposed to the agent as an **MCP tool** (a retrieval tool the model can call). On each turn, the model decides whether to call it, just like any other tool.

If the agent reports a tool error straight after you connect it, the role assignment may still be taking effect. Wait a minute and start a new chat.

## A worked example

| Step | What happens |
|---|---|
| Before | The expenses agent answers "How much can I claim for a taxi?" from general knowledge, with no source |
| Knowledge base | `expenses-documentation` with the uploaded `expenses_policy.docx` |
| Permission | The project's managed identity gets **Search Index Data Reader** on the search resource |
| After | The agent calls the knowledge tool, finds the taxi rule in the policy and answers with a citation to the document |

The difference is not that the second answer sounds better. It is that you can check it.

## Limits and cost

- The **search service bills for as long as it exists**, even when no one asks a question. Delete it when you finish experimenting.
- Retrieval quality depends on the content: outdated, duplicated or badly structured documents give poor answers. Keep sources current and scoped to the agent's job.
- Parts of the Foundry IQ portal experience are in preview, so labels and options can change. Check the current documentation.

## Try it

1. In your Foundry project, create an agent with instructions such as "You advise employees on expenses policies."
2. Ask it a policy question and note that it has no source.
3. Under **Knowledge**, create a search resource, then a knowledge base, and upload a short policy document you wrote yourself.
4. In the Azure portal, assign **Search Index Data Reader** on the search resource to your project's managed identity.
5. Connect the knowledge base to the agent and ask the same question. Look for the citation.
6. Clean up: delete the search resource (it bills while it exists), and the agent if you no longer need it.

## Exam tips

- Foundry IQ adds **grounded answers with citations** from your own sources to an agent.
- A **knowledge base** groups **knowledge sources** and can serve **several agents**.
- **Agentic retrieval** splits a question into **subqueries**, runs them in parallel and reranks the results.
- The project's managed identity needs **Search Index Data Reader** on the search service.
- The knowledge base reaches the agent as an **MCP tool**.

## Key terms

- **Foundry IQ**: Microsoft Foundry's knowledge layer, built on Azure AI Search.
- **Knowledge base**: a reusable collection of knowledge sources that agents can query.
- **Knowledge source**: a place the content comes from, such as uploaded files or SharePoint.
- **Agentic retrieval**: retrieval that plans subqueries, searches in parallel and reranks.
- **Citation**: a reference to the source passage behind an answer.
- **Managed identity**: an Entra ID identity Azure manages for a resource, here the Foundry project.
