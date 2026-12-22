# State-based conversations in CX Agent Studio: pages, routes and event handlers

A customer contacts your support line and asks for a refund. Company policy says the agent must do three things, in order, every time: confirm the order, record a reason, and get a clear yes before anything is submitted. A free-form agent chooses its own next step, so it might skip one of them. A state-based conversation cannot skip a step.

CX Agent Studio (Customer Experience Agent Studio) is the Gemini Enterprise tool for building customer-facing conversational agents. In it, you can design a conversation as a **state machine**: a set of known states and the only paths allowed between them. Console layouts and some feature names change often, so check the current CX Agent Studio documentation for exact menu paths.

## When a state machine beats a free-form agent

A free-form agent reads the conversation and decides what to do next. That is flexible, but you cannot always predict or explain its choices. A state machine trades some flexibility for control.

Choose a state-based design when:

- **Order matters**: a step must not run before another one has finished.
- **The journey is regulated**: refunds, payments, identity checks, bookings, consent.
- **You must test and explain every path**: an auditor may ask why the agent did something.

For open, unpredictable questions, a generative approach is often better. Most real agents mix the two, as you will see below.

## Flows, pages and parameters

- A **flow** is one topic of conversation, such as refunds or order tracking. An agent can have several flows.
- A **page** is one state inside a flow. The conversation is always on exactly one page. A page can say something when the customer arrives, and it defines what it is waiting for.
- **Parameters** are the pieces of data a page collects, such as an order number or a refund reason. You mark some as required. The page keeps prompting until the required parameters are filled.

A useful picture: pages are rooms, and the customer is always standing in one of them.

## Transition routes and route groups

If pages are rooms, **transition routes** are the doors, and each door has a condition on it. A route has:

- a **requirement**: an **intent** (what the customer means, such as "I want a refund", trained with example phrases), a **condition** (an expression on parameters, such as "all required parameters are filled"), or both;
- a **target**: the page or flow to move to;
- optionally, a **fulfillment**: a response to say and parameter values to set on the way through.

Routes can live on a page or on the whole flow. Page-level routes and handlers are more specific than flow-level ones; check the current documentation for the exact order in which they are evaluated.

When many pages need the same doors, such as "talk to a person" or "start over", put those routes in a **route group** and attach the group to each page that needs it. You define the routes once instead of copying them.

## Event handlers

Customers do not always follow the path. **Event handlers** are the staff who step in when someone gets lost. They react to events rather than to a matching intent.

| Event | When it happens | Typical handling |
|---|---|---|
| No-match | The input matches no route on the page | Rephrase the question, give an example, then hand over after a few tries |
| No-input | The customer gives no answer (mostly on voice calls) | Repeat the question, then offer a callback or a person |
| Other events | For example, a failed call to a backend service | Apologise and offer another channel |

The exact built-in event names are listed in the current documentation. A good no-match handler never loops forever: it escalates.

## Mixing deterministic and generative steps

You do not have to choose one style for the whole agent. Keep the steps that move money, check identity or record consent **deterministic**, so they run the same way every time. Let a **generative** step handle open questions, for example a policy question answered from your own documents, and then return the customer to the right page. Check the current documentation for what the generative features are called and how they connect to pages.

## Worked example: a refund journey

| Page | Collects | Leaves by | Event handling |
|---|---|---|---|
| Start | nothing | Intent "request refund" to Order number | No-match: offer the main options |
| Order number | `order_number` | Condition: filled, to Refund reason | No-match: rephrase; after three tries, to Human agent |
| Refund reason | `reason` | Condition: filled, to Confirm refund | No-match: list example reasons |
| Confirm refund | a yes or no | Intent "yes" to End; intent "no" ends with no refund | No-input: repeat the summary |
| End | nothing | The refund request is submitted | none |

A route group with "talk to a person" is attached to every page, so the customer can ask for help anywhere. The three-try limit is a design choice for this example, not a product default.

## Testing in the simulator

CX Agent Studio includes a simulator where you chat with the agent and see which page is active, which route fired and which parameters are filled after each turn. Test at least three paths: the happy path, a wrong or unclear answer, and a silent turn.

## Try it

CX Agent Studio may need a paid edition or a trial, depending on how your organisation buys it, so this exercise is a design you can do anywhere. Check the current pricing page before you start any trial.

1. On paper or in a text file, list the pages of a refund journey: Start, Order number, Refund reason, Confirm refund, End.
2. For each page, write the parameters it collects and mark which are required.
3. For each route, write its source page, its target page and whether it uses an intent or a condition.
4. Add a no-match and a no-input handler to each page, with an escalation to a person after a few tries.
5. Create one route group for "talk to a person" and note which pages use it.
6. Mark one step where a generative answer would help, such as a policy question.
7. If you already have CX Agent Studio access, build the flow and test the happy path, an unclear answer and a silent turn in the simulator.
8. Clean up: if you created an agent, delete it. If you only worked on paper, there is nothing to clean up.

## Exam tips

- Regulated, step-by-step customer journeys point to a state-based design in CX Agent Studio; open questions point to a generative step.
- A page is a state, a transition route moves between states, and an event handler reacts to the unexpected. Match the scenario to the right one.
- Input that matches no route is handled by a no-match event handler, not by a new intent route.
- If the same routes are needed on many pages, the answer is a route group, not copying routes.
- Use condition routes to move on when parameters are filled, and intent routes for what the customer says.

## Key terms

- **State machine**: a design with known states and fixed paths between them.
- **Flow**: one topic of conversation in an agent.
- **Page**: one state inside a flow.
- **Parameter**: a piece of data a page collects.
- **Transition route**: a path to another page, triggered by an intent or a condition.
- **Intent**: what the customer means, recognised from example phrases.
- **Route group**: a reusable set of routes attached to several pages.
- **Event handler**: a response to an event such as no-match or no-input.
- **Simulator**: the built-in test chat that shows the active page and route per turn.
