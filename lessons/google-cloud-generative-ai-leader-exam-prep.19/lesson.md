# The Customer Engagement Suite: conversational agents, Agent Assist, insights and CCaaS

A telecom company's contact centre is struggling. Customers wait twenty minutes to ask simple questions, such as "What's my balance?" Human agents search five systems while the customer waits. Managers listen to a few calls each week and guess at what is really going wrong. Costs rise, and so do complaints.

Google Cloud's answer is a set of products that work together across the customer journey. The exam guide calls it the **Customer Engagement Suite**. The study guide groups the same products as **Gemini Enterprise for Customer Experience**. It has four parts.

## 1. Conversational Agents: the virtual agent

**Conversational Agents** are virtual agents for **chat and voice** that answer customers and complete tasks for them, **24 hours a day**. You build them in **CX Agent Studio** (Customer Experience Agent Studio).

They combine two styles:

- **Generative answers**: the agent uses a Gemini model to understand the question and answer naturally from approved content, such as the help centre.
- **Fixed steps**: for regulated or sensitive tasks, such as verifying identity or processing a refund, the agent follows defined steps every time.

A virtual agent can check a balance, track an order or reset a password, and hand over to a human when the request is complex or the customer asks for a person.

## 2. Agent Assist: help for human agents

**Agent Assist** helps **live human agents** during a conversation:

- **Suggested answers** based on what the customer just said.
- **Knowledge**: the right help article appears without a search.
- **Live transcripts** of the call, and **summaries** at the end, so the agent doesn't write notes by hand.

The human stays in charge; Agent Assist makes them faster and more accurate, and helps new agents get up to speed.

## 3. Conversational Insights: learning from every conversation

**Conversational Insights** (the study guide calls it **Customer Experience Insights**) analyses **all** customer conversations, not just a sample:

- **Topics**: what customers contact you about most.
- **Sentiment**: whether customers are calm, happy or frustrated.
- **Trends**: what is rising this week, such as a spike in billing complaints after a price change.

Listening to a few calls a week shows you a sample; analysing every conversation shows you the pattern.

Managers use it to fix root causes, improve the virtual agent and coach human agents.

## 4. Contact Center as a Service (CCaaS)

**Google Cloud Contact Center as a Service** is a **cloud-native contact centre** that ties the parts together across **channels**, such as voice, chat and messaging. It routes each customer to the virtual agent or the right human agent, and keeps the conversation's context when it moves between them. Because it runs in the cloud, there is no contact-centre hardware to buy and maintain.

## How the parts fit

| Part | Who it helps | What it does |
|---|---|---|
| Conversational Agents | Customers | Answer and complete tasks, around the clock |
| Agent Assist | Human agents | Suggestions, knowledge, transcripts, summaries |
| Conversational Insights | Managers | Topics, sentiment and trends across all conversations |
| CCaaS | The whole operation | Routing and channels in one cloud contact centre |

## Business value and how to measure it

- **Shorter waits**: simple questions are answered at once by the virtual agent.
- **Faster resolution**: human agents have the answer in front of them.
- **Lower cost per contact**: more contacts are handled without a person.
- **Better agent experience**: less searching and note-taking.

Measure with:

- **Containment rate**: the share of conversations the virtual agent resolves without a human.
- **Average handle time (AHT)**: how long a human agent takes per conversation.
- **Customer satisfaction (CSAT)**: what customers say in surveys after the contact.

Watch the measures together. A high containment rate is not good news if satisfaction falls because customers can't reach a person.

## A worked example

The telecom company rolls out the suite.

1. A customer opens chat and asks about a high bill. The **virtual agent** explains the charges from the billing data and the help centre.
2. The customer wants to dispute a charge, so the agent **hands over** to a human, with the conversation so far.
3. **Agent Assist** shows the dispute policy and a suggested reply, and writes the summary at the end.
4. **Conversational Insights** shows that billing questions rose sharply after a price change, so the company rewrites the bill explanation.
5. **CCaaS** handles routing across chat and voice throughout, so the customer doesn't have to repeat their story.

The company tracks containment rate, average handle time and CSAT before and after the rollout.

## Try it

1. Write down the five most common reasons customers contact a business you know.
2. For each one, decide: virtual agent, human agent with Agent Assist, or both.
3. Choose one measure from containment rate, AHT and CSAT that would show whether the change worked.

## Exam tips

- Customers served 24/7 by chat or voice: **Conversational Agents**, built in **CX Agent Studio**.
- Helping **human** agents during live conversations: **Agent Assist**.
- Analysing **all** conversations for topics, sentiment and trends: **Conversational Insights**.
- A cloud contact centre across channels: **Contact Center as a Service**.
- Measures: containment rate, average handle time and customer satisfaction.

## Key terms

- **Customer Engagement Suite**: the exam guide's name for Google Cloud's customer-service AI products.
- **Virtual agent**: an AI agent that talks with customers by chat or voice.
- **Containment rate**: the share of conversations resolved without a human.
- **Average handle time (AHT)**: the time a human agent spends per conversation.
- **CSAT**: customer satisfaction, usually from a short survey.
