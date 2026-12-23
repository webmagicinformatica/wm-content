# The five layers of gen AI: infrastructure, models, platforms, agents and applications

In one week, a leadership team hears about a new AI chip, a new Gemini model, an agent platform, a customer service agent and an AI feature in their email. It is easy to feel that everything is changing at once. It helps to know that each of these sits on a different **layer** of the gen AI landscape, and each layer means a different kind of business decision.

The exam names five layers, from the bottom up: **infrastructure, models, platforms, agents and applications**.

## 1. Infrastructure

The **infrastructure** layer is the compute, storage and networking that train and run models. It includes:

- **GPUs** (graphics processing units) and **TPUs** (Tensor Processing Units, Google's own AI chips), which do the heavy maths.
- **Data centres** and the networks between them.
- **Cloud** services that let you rent all of this instead of buying it.

Few organisations work directly at this layer for gen AI. Those that do are training or serving models at very large scale.

## 2. Models

The **models** layer holds the foundation models themselves. Google's include **Gemini** (multimodal), **Gemma** (lightweight open models), **Imagen** (images) and **Veo** (video). Third-party and open models sit here too.

The decision here is which model fits the task, the budget and the data types.

## 3. Platforms

The **platform** layer sits between the models and what you build. It provides APIs to call models, data management, deployment, evaluation and governance tools. On Google Cloud, this is **Gemini Enterprise Agent Platform**: one place to choose models, ground them in your data, test them, deploy them and control who can use them.

A platform saves each team from solving the same problems (security, monitoring, cost tracking) again and again. It is also where a leader's rules are applied: who may use which model, and how that use is logged.

## 4. Agents

An **agent** is software that pursues a goal by reasoning, using tools and taking actions. A refund agent might read a customer's message, look up the order, check the refund policy and issue the refund within set limits.

Unlike a chatbot that only answers, an agent can take actions in other systems, within the limits you set.

Agents can be **built** with Agent Platform, or used **ready-made** in **Gemini Enterprise**, Google's front door to AI and agents for employees.

## 5. Applications

The **application** layer is what people actually use: the **Gemini app**, Gemini in Google Workspace (in Gmail, Docs and Sheets), or a customer chat on your own website. Users often don't know or care which model or platform sits below. Gemini in Workspace means people meet AI in the tools they already use.

## Speed versus control

The layers come with a trade-off.

| | Higher layers (applications, agents) | Lower layers (platforms, models, infrastructure) |
|---|---|---|
| Time to value | Fast | Slower |
| Control | Less | More |
| Skills and cost to run | Lower | Higher |
| Example | Turn on Gemini in Workspace | Build and tune your own solution |

The higher the layer, the faster you get value and the less control you have. The lower the layer, the more control you have, and the more skills and cost it takes. **Most companies buy at the top and build in the middle**: they use ready-made applications for everyday productivity, and build their own agents and solutions on a platform when they need something specific to their business.

## A worked example

A bank sorts its gen AI plans by layer:

1. **Applications**: staff get Gemini in Workspace to draft emails and summarise meetings. Bought, switched on, done in weeks.
2. **Agents**: a mortgage-support agent that answers customer questions from the bank's own policy documents. Built on Agent Platform.
3. **Platform**: Agent Platform provides the security, logging and access control the bank's regulators expect.
4. **Models**: the team chooses a Gemini model in Model Garden for the agent.
5. **Infrastructure**: managed by Google Cloud. The bank never buys a chip.

The bank buys at the top, builds in the middle and rents the bottom.

## Try it

1. List five AI tools or projects you have heard of at work or in the news.
2. Place each on one of the five layers.
3. For each one, write whether your organisation would buy it or build with it.
4. Check your list against the rule "buy at the top, build in the middle".

## Exam tips

- Learn the five layers in order from the bottom: infrastructure, models, platforms, agents, applications.
- GPUs, TPUs and data centres: **infrastructure**. Gemini, Gemma, Imagen and Veo: **models**. Agent Platform: **platform**.
- Software that reasons, uses tools and acts toward a goal: **agent**.
- Higher layers are faster to value with less control; lower layers give more control but need more skills and cost.

## Key terms

- **Infrastructure layer**: compute, storage and networking for AI.
- **Model layer**: the foundation models.
- **Platform layer**: tools to build, deploy and govern AI solutions.
- **Agent**: software that pursues a goal by reasoning, using tools and acting.
- **Application layer**: the AI products people use directly.
