# Choosing the right gen AI solution: needs, constraints and resources

The chief executive of a parcel delivery company comes back from a conference and says, "We need our own AI model." Three months later, the team has a half-built model, a large bill and no clear result. Meanwhile, the contact centre is still overwhelmed by customers asking, "Where is my parcel?" The team started with the technology. Good gen AI decisions start with the **business problem**.

## Start with the problem and the metric

Before choosing any product, write down:

- **The business problem**: "Our contact centre can't keep up with 'where is my parcel' questions."
- **The metric that shows success**: "Share of those questions answered without a human agent", or "average wait time".

Only then ask which gen AI solution fits. The model is a means, not the goal.

## Types of gen AI solution

| Type | What it does | Example |
|---|---|---|
| **Text generation** | Writes, summarises, answers and translates | Replies to customer questions |
| **Image generation** | Creates or edits images from a description | Product images for a catalogue |
| **Code generation** | Writes, explains and reviews code | Helping developers build a tracking page faster |
| **Personalised experiences** | Tailors content to each user | Delivery updates in the customer's language and channel |

## The needs that shape the choice

These are the **business requirements and technical constraints** to weigh:

- **Scale**: how many users and requests? A tool for ten analysts differs from an assistant for a million customers.
- **Customisation**: how specialised is the task? General writing needs little; company-specific answers need grounding; a very specialised task may need tuning.
- **User interaction**: how will people use it? Chat, voice, or embedded inside an existing app or workflow.
- **Privacy**: how sensitive is the data? Customer addresses and health records need stronger controls than public product descriptions.
- **Latency**: how fast must it answer? A live voice call needs answers in moments; an overnight report does not.
- **Connectivity**: online, offline or at the **edge** (on a device)? A driver's handheld device in an area with poor signal may need a small model that runs on the device, such as Gemma or Gemini Nano.

## The resources you have

- **People**: what AI skills does the team have? No developers points to ready products.
- **Money**: what is the budget, for set-up and for running costs?
- **Time**: when must it deliver value? A deadline next quarter rules out a long custom build.

## Buy, configure or build

Most needs fall into one of three options, from fastest to most flexible:

| Option | What it means | Google examples | Fits when |
|---|---|---|---|
| **Buy** | Use a ready product as it is | The Gemini app, Gemini for Google Workspace, Gemini Enterprise | Everyday productivity; few technical skills; value now |
| **Configure** | Set up a managed service with your data and rules | Agent Search; conversational agents built in CX Agent Studio | Company-specific answers or customer service, with little code |
| **Build** | Create a custom solution on a platform | Agent Platform: Model Garden, Agent Studio, the RAG APIs, custom agents | Unique needs, deep integration, a team of developers |

The exam guide calls Google Cloud's customer service products the **Customer Engagement Suite**; the study guide groups them as Gemini Enterprise for Customer Experience. Conversational agents are part of it.

You can **blend** the options: buy for staff productivity, configure for customer service, and build only where nothing ready fits.

## A worked example

The delivery company starts again:

1. **Problem and metric**: "where is my parcel" questions; target: more of them answered without an agent, and shorter waits.
2. **Needs**: large scale; chat and voice; private customer data; fast answers; always online.
3. **Resources**: a small IT team, a modest budget and one quarter to deliver.
4. **Choice**: **configure** conversational agents in CX Agent Studio, connected to the parcel-tracking system, with hand-off to a human agent for complaints.
5. **Blend**: staff also get **Gemini for Google Workspace** (buy) to draft emails. A custom build on Agent Platform waits until a need appears that nothing ready can meet.

## Try it

1. Pick one problem in your own work.
2. Write the problem and one metric in a sentence each.
3. Rate each need (scale, customisation, user interaction, privacy, latency, connectivity) as low, medium or high.
4. List your people, money and time.
5. Decide: buy, configure or build, and name one Google product. Nothing to clean up.

## Exam tips

- Start with the **business problem and metric**, not the model.
- Needs: **scale, customisation, user interaction, privacy, latency, connectivity**; resources: **people, money, time**.
- Few skills and fast value point to **buy**; company data with little code points to **configure**; unique needs and developers point to **build** on Agent Platform.
- Offline or edge needs point to small on-device models such as Gemma or Gemini Nano.

## Key terms

- **Buy, configure, build**: use a ready product, set up a managed service, or create a custom solution.
- **Latency**: how long a system takes to respond.
- **Edge**: running AI on a device, close to where data is created, rather than in the cloud.
- **Customisation**: how far a solution is adapted to a specific task or organisation.
