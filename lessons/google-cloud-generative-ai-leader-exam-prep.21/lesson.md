# How agents work: the reasoning loop, tools and the three types of agent

A customer writes to an airline: "My flight was cancelled. Can you put me on the next one and refund the seat upgrade I paid for?" A chatbot can only reply with text, perhaps a link to the rebooking page. An **agent** can check the booking, find the next flight with seats, rebook the customer, start the refund and send a confirmation. The difference is that an agent can **act**, not just answer.

## What an agent is

An **agent** is an application that tries to achieve a **goal** by **observing**, **reasoning** and **acting** with the **tools** it has. You give it a goal, not a script for every step, and it works out the steps.

An agent has three components:

| Component | Role | Airline example |
|---|---|---|
| **Model** | The brain: understands the request and decides what to do | A Gemini model reads the customer's message |
| **Reasoning loop** | The process that repeats until the goal is met | Check booking, find flight, rebook, refund, confirm |
| **Tools** | How the agent reaches the outside world | Booking system, flight search, payments system, email |

## The reasoning loop

The reasoning loop (also called the orchestration layer) repeats five steps:

1. **Observe**: take in the request and any new information, such as a tool's result.
2. **Interpret**: work out what it means. "Cancelled flight plus refund request."
3. **Plan**: decide the next step. "First, look up the booking."
4. **Act**: use a tool, such as the booking system.
5. **Repeat**: observe the result and continue until the goal is met or a person must step in.

This loop is the idea behind **ReAct** prompting (reason, then act), which you may meet with other prompting techniques.

## Tools: how agents reach the world

A model on its own only produces text. **Tools** let it read live data and take actions. The exam names four types:

- **Extensions**: connect the agent to **external APIs** in a standard way, so it can call a service directly. Example: a flight-search service.
- **Functions**: actions you **define**, such as `rebook_passenger`. The model decides when a function is needed and with which values, and **your code runs it**. This keeps control in your hands: your code can check the request before anything happens.
- **Data stores**: give the agent **information for grounding**, such as policies and help articles, so answers are based on your content.
- **Plugins**: add **new skills and integrations** to an agent, such as a calendar or a payments service.

## Google Cloud services agents use as tools

- **Cloud Storage**: files such as documents and images.
- **Databases**, such as **Cloud SQL** or **BigQuery**: customer and order records.
- **Cloud Run** and **Cloud Run functions**: run your own code as an action the agent can call.
- **Agent Platform**: models, Agent Search for grounding, and agent hosting.
- **Pre-built AI APIs**: speech, translation, documents, vision and language, as ready-made skills.

## Three types of agent

| Type | How it is defined | Strength | Example |
|---|---|---|---|
| **Deterministic** | Predefined paths and rules | Predictable, easy to audit | Identity check before any account change |
| **Generative** | Natural-language instructions and an LLM | Flexible, handles open questions | Answering varied questions about baggage rules |
| **Hybrid** | Both, in one agent | Control where needed, flexibility elsewhere | Free conversation, then fixed steps for refunds |

Most business agents end up **hybrid**: fixed paths where rules and regulators demand them, and generative conversation elsewhere.

## A business view

Agents can automate multi-step work that used to need a person to switch between systems. They also bring new risks, because they act. Good practice:

- **Clear goals**: define what the agent is for and what it must not do.
- **Limited permissions**: give it only the tools and access it needs. An agent that can rebook should not be able to change prices.
- **Human checks for risky actions**: for example, a person approves refunds above a set amount. This is **human in the loop**.
- **Logs**: record what the agent did and why, so you can review it.

## A worked example

The airline's hybrid agent handles the cancelled flight:

1. **Observe**: it reads the message.
2. **Deterministic step**: it verifies the customer's identity using fixed rules.
3. **Plan and act**: it calls the booking database, then a flight-search extension, and finds a seat.
4. **Function**: it asks the airline's code to run `rebook_passenger`; the code checks and completes it.
5. **Human in the loop**: the refund is above the agent's limit, so it goes to a staff member to approve.
6. **Grounding**: it explains the refund policy from the data store, and sends a confirmation.

## Try it

1. Choose a multi-step task in your work, such as handling a change of address.
2. Write the goal, the steps, the tools each step needs, and the one step that should need a human.
3. Decide whether a deterministic, generative or hybrid agent fits best, and why.

## Exam tips

- An agent = **model + reasoning loop + tools**; it observes, reasons and acts toward a goal.
- **Extensions** call external APIs; **functions** are run by your code; **data stores** ground answers; **plugins** add skills.
- **Deterministic** agents follow fixed paths; **generative** agents use natural language and an LLM; **hybrid** combines both.
- Safe agents need clear goals, limited permissions and human checks for risky actions.

## Key terms

- **Agent**: an application that pursues a goal by observing, reasoning and acting with tools.
- **Reasoning loop**: the repeating cycle of observe, interpret, plan and act.
- **Function calling**: the model asks your code to run a defined action.
- **Data store**: a source of information that grounds the agent's answers.
- **Human in the loop**: a person reviews or approves certain actions.
