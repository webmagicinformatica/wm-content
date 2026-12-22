# Agent Search: connecting enterprise data to agents

An employee asks an internal assistant how many unused leave days carry over to next year. The model answers confidently, but it has never seen your leave policy. Its answer is a guess. To answer from your own policy, the agent needs a way to search your company's documents and data. It also needs to show where each answer came from, and it must not reveal documents the person asking is not allowed to read.

Agent Search is Google Cloud's managed enterprise search service. It does those three things. You may know it by its earlier name, **Vertex AI Search**.

## What Agent Search is

Agent Search has three building blocks:

- **Data store**: holds your content after it has been ingested and indexed, so it can be searched by meaning and not only by exact words.
- **App**: sits on top of one or more data stores. It gives you a search endpoint and a preview page for testing.
- **Grounding**: when an agent or a Gemini model answers, it uses passages retrieved from the app and points to the documents it used.

You can use Agent Search from Gemini Enterprise, from the console preview, or from your own agents as a search tool. Check the current documentation for the integration that fits your agent.

## Where the content comes from

A data store gets its content from a source.

| Source | What it brings in | Typical use |
|---|---|---|
| Cloud Storage | Documents such as PDF, HTML or plain text files | Policies, manuals, contracts |
| BigQuery | Table rows as structured records that can be searched and filtered | Product catalogues, records |
| Website | Pages from sites you name | Public help centres, product documentation |
| Third-party connectors | Content from other business systems | Ticketing tools, document libraries |

With connectors, you don't write the code that keeps content in sync. Check the current documentation for the list of supported connectors.

## How a grounded answer is built

1. Documents in Cloud Storage are ingested into a data store, where they are split into passages and indexed.
2. Rows from a BigQuery table can go into a data store as well. One app can search several data stores together.
3. The search app takes a query and returns the most relevant passages, each linked to its source document.
4. Your agent sends the user's question to the app as a tool call and receives those passages back.
5. The model writes its answer from the passages and attaches citations, so the user can open the source and check it.

## Results that respect the user's permissions

Enterprise data is rarely open to everyone. A salary document or a board paper has its own access rules. Agent Search can respect those rules: when a query carries the **end user's identity**, the results only include documents that this person is allowed to read.

The common mistake is letting the agent search with **one broad identity** that can read everything. Then any user can ask the agent for content they could never open directly. The agent becomes a way around your access rules.

You set up access control with your identity provider and the data store, so plan it before you ingest content. Check the current documentation for the exact steps for your identity provider and source.

## Why grounding reduces hallucinations

| Ungrounded | Grounded |
|---|---|
| Answers from training memory | Answers from your documents |
| No sources to check | Citations to each source |
| May invent a likely answer | Can say the documents don't cover it |

An ungrounded model answers from what it learned in training, and that never included your private documents. A grounded answer is built from retrieved passages, and the citations let a person check every claim against the source. When retrieval finds nothing relevant, a well-configured app can say so instead of guessing. Grounding lowers the risk of made-up answers. It does not remove it, so you still test the answers.

## Indexing time and cost

- **Indexing is not instant.** It takes time, and larger sets of content take longer. New documents can't be found until they are indexed, so wait until the data store shows them as ready.
- **Costs depend on how much data you index and how many queries you run.** Check the current pricing page before you load a large collection, and delete test apps and data stores when you are done.

## Worked example

An imagined company keeps its policies as plain text files. In Cloud Shell, a browser terminal with `gcloud` already installed, you create a bucket with a unique name and copy the files into it:

```bash
BUCKET="policy-docs-$(date +%s)"
gcloud storage buckets create "gs://$BUCKET" --location=us-central1

gcloud storage cp ./policies/*.txt "gs://$BUCKET/"
```

Next, in the console, you open Agent Search, create a search app, and add a Cloud Storage data store that points at the bucket. After indexing, you ask a few questions in the preview. Each answer should cite the right file. A question your files don't cover should not get an invented answer.

## Try it

Agent Search has its own charges. Check the current pricing page first, and do the clean-up step when you finish.

1. Open Cloud Shell in a test project and create three short policy files:

```bash
mkdir -p policies
printf 'Example Corp leave policy. Employees may carry over up to five unused leave days into the next calendar year.\n' > policies/leave.txt
printf 'Example Corp travel policy. Book flights at least two weeks before travel and keep all receipts.\n' > policies/travel.txt
printf 'Example Corp equipment policy. Laptops are replaced every three years. Report lost devices to the IT desk on the same day.\n' > policies/equipment.txt
```

2. Run the two bucket commands from the worked example. The second command reports that it copied three files.
3. In the console, search for **Agent Search** in the top search bar and open it. Enable the API if you are asked to.
4. Create a search app, then create a data store with **Cloud Storage** as the source, pointing at your bucket. Menu and field names change, so check the current documentation if yours differ.
5. Wait until the data store shows your documents as indexed.
6. In the app's preview, ask about leave carry-over, receipts and laptop replacement. Check that each answer cites the right file.
7. Ask something the files don't cover, such as the dress code, and note how the app responds.
8. Clean up: delete the app and the data store in Agent Search, then delete the bucket with `gcloud storage rm --recursive "gs://$BUCKET"`.

## Exam tips

- Recognise both names: Agent Search was formerly Vertex AI Search.
- When a scenario needs answers from company documents, with citations and little custom code, an Agent Search app over a data store is the low-code fit.
- If users see content they should not, look for an agent querying with one broad identity. Queries should carry the end user's identity.
- Grounding reduces hallucinations and adds citations. It does not guarantee correct answers, so keep testing.
- New content is only searchable after indexing, and costs depend on data and queries: check current pricing.

## Key terms

- **Agent Search**: Google Cloud's managed enterprise search service, formerly Vertex AI Search.
- **Data store**: the indexed copy of your content from one source.
- **App**: the search layer over one or more data stores, with an endpoint and a preview.
- **Grounding**: building an answer from retrieved passages and citing them.
- **Connector**: a built-in link that brings content in from another business system.
- **Indexing**: processing content into passages that can be searched by meaning.
