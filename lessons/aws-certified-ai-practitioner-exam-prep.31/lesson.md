# Evaluating RAG apps, agents and workflows against business goals

You choose a foundation model that did well in every evaluation. You build an IT help-desk assistant on top of it. A week later, staff complain that it gives the wrong steps for resetting a password. The model is fine. The problem is elsewhere: the retriever never found the password-reset page. This is why you evaluate the **application**, not only the model.

## Why the application needs its own evaluation

A foundation model is only one part of an application. Around it sit:

- **retrieval**, which finds chunks of your documents (in a RAG app)
- **prompts and instructions**, which tell the model what to do
- **tools**, the APIs and functions an agent can call
- **the steps** that join everything into a workflow

Any of these parts can fail while the model itself works well. Model metrics such as ROUGE, BERTScore or LLM-as-a-judge score the text a model writes. They don't tell you whether the right document was found, whether the right tool was called, or whether the user's problem was solved. So a good model score doesn't promise a good application.

The approach is simple. You score each part on its own, so you know where to look when something goes wrong. Then you score the whole application against the business goal it was built for.

## How it works: score each part

### RAG apps: the retriever and the generator

RAG means retrieval-augmented generation. A RAG app has two halves: a **retriever** that finds chunks of your documents, and a **generator** (the model) that writes the answer from those chunks and the question.

| Half | The question to ask | What to measure |
|---|---|---|
| Retriever | Did it find the right chunks? | Whether the returned chunks are about the question, and whether they hold everything the answer needs |
| Generator | Is the answer good? | **Faithful**: every claim is supported by the retrieved chunks. **Relevant**: it answers what was asked. **Cited**: it points to the right sources |

Scoring the halves separately tells you what to fix:

- **Wrong chunks**: a retrieval problem. Look at your chunking, your embedding model or the documents themselves.
- **Right chunks, wrong answer**: look at the prompt or the generator model.
- **Right chunks, answer adds facts that aren't in them**: a faithfulness problem, which is a form of hallucination.

### Agents

An agent plans, calls tools and acts over several steps, so it needs different measures:

- **Task completion rate**: out of all the tasks you gave it, how many did it actually finish?
- **Correct tool use**: did it call the right tool, with the right inputs, at the right time? The agent's trace shows every call.
- **Number of steps**: an agent that takes, for example, twelve model calls to do a three-step job costs more and keeps the user waiting.

### Workflows

A workflow runs fixed steps in a set order. You measure:

- **End-to-end success**: did the whole chain finish correctly?
- **Latency**: the total time from request to result, and which step takes longest or fails most often.

## Business alignment metrics

Technical scores matter, but the business asks different questions. Three metrics connect the two:

| Metric | What it tells you | Where it comes from |
|---|---|---|
| Task completion rate | Did users get what they came for without escalating to a person? | Conversations that end without a ticket or hand-off |
| User satisfaction | Do people find it helpful? | Ratings, thumbs up or down, survey results |
| Cost per interaction | What does one conversation cost? | Tokens, retrieval and other charges for one conversation |

Measure these **before launch** to set a baseline, then compare after. That's how you show the application is worth what it costs.

## Tools on AWS

- **Amazon Bedrock Model Evaluation** runs automatic, LLM-as-a-judge and human evaluation jobs. It also offers evaluation for knowledge bases (RAG); check the current documentation for the metrics it supports.
- **Bedrock Agents traces** show an agent's reasoning, tool calls and knowledge base lookups step by step.
- **Model invocation logging** in Amazon Bedrock records prompts and responses to Amazon CloudWatch Logs or Amazon S3, so you can review real answers.

## Evaluating continuously after launch

Evaluation doesn't stop on launch day. Real users ask questions your test set never imagined. So you:

1. Collect **user feedback**, such as a thumbs down button with a comment box.
2. Review **logs** and a sample of real answers each week.
3. **Re-run your test set** whenever you change a prompt version, a model or your documents.
4. Add questions that failed in real use to the test set as new test cases.

## Worked example: the help-desk assistant

The numbers here are made up to show the method.

1. You write twenty test questions. Each has the document that should answer it and a reference answer.
2. The retriever brings back the right chunks for seventeen of them. That's your retrieval score: 17 of 20.
3. Of those seventeen answers, sixteen stay faithful to the chunks. One adds a step that isn't in any document, a small hallucination.
4. The three misses are a retrieval problem, so you look at chunking and the documents first, not at swapping the model.
5. You record the business metrics before and after the fix: the share of chats that end without a ticket, the average rating and the cost per conversation.

## Try it

1. In a spreadsheet, write five questions an employee might ask an IT help desk. Add columns: question, expected source document, right chunks (yes or no), faithful (yes or no), cited (yes or no), notes.
2. If you kept the knowledge base from the knowledge base lab, open **Bedrock > Knowledge Bases**, select it, and ask each question in its test panel with Amazon Nova Lite. If you no longer have it, use the worked example's numbers instead.
3. For each answer, open the source citations. Mark whether the cited chunk came from the expected document, whether every claim is in that chunk, and whether a source was cited.
4. Work out your retrieval score and your faithfulness score, and write one line on what you would fix first.
5. Clean up: this exercise creates nothing new. If you are not continuing with the help-desk labs, delete the knowledge base, its vector store and the S3 bucket. Never leave an OpenSearch Serverless collection running, because it bills by the hour.

## Exam tips

- "Did it find the right chunks?" is about **retrieval quality**. "Is the answer supported by the sources?" is about **faithfulness** (grounding).
- If the retrieved chunks are right but the answer is wrong, the fix is in the prompt or the generator model, not the retrieval.
- Agent questions point to **task completion rate**, **correct tool use** and **number of steps**. Workflow questions point to **end-to-end success** and **latency**.
- The business alignment metrics the exam names are **task completion rate**, **user satisfaction** and **cost per interaction**.
- Evaluation continues after launch: user feedback, log review and re-running the test set after each change.

## Key terms

- **Retriever**: the part of a RAG app that finds relevant chunks of your documents.
- **Generator**: the model that writes the answer from the retrieved chunks and the question.
- **Faithfulness**: every claim in an answer is supported by the retrieved sources.
- **Task completion rate**: the share of tasks or conversations that reach their goal.
- **Correct tool use**: an agent calls the right tool with the right inputs at the right time.
- **End-to-end success**: a whole workflow finishes correctly, not just one step.
- **Latency**: the time from request to result.
- **Cost per interaction**: the total charges for one conversation or request.
- **Baseline**: the measurements you take before launch, to compare against later.
