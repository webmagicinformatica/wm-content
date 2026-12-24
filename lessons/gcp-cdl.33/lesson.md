# Google's secure-by-design cloud, and securing every layer of the AI stack

A bank's board is deciding whether to run a new AI assistant for its customers in the cloud. One director asks how
anyone can trust hardware they've never seen, in buildings they can't visit, running AI models they didn't build. The
answer is not a single product. It is many layers of protection, designed in from the start, so that no single failure
exposes everything.

## Secure by design

Google builds security into its platform rather than adding it later:

- **Its own data centres**, with strict physical access controls and monitoring.
- **Purpose-built servers and networking equipment** that Google designs itself, with no unnecessary components.
- **Custom security chips**, such as **Titan**, that act as a hardware root of trust: they check that machines start
  with genuine, unmodified software.
- **Control of the hardware supply chain**, so components can be verified from manufacture to installation.

## Layers of defence

Google's infrastructure stacks protections on top of each other:

| Layer | Protection |
|---|---|
| Physical | Guarded data centres with layered access controls |
| Hardware | Custom servers and Titan chips as a hardware root of trust |
| Storage | Data encrypted at rest by default |
| Network | Data encrypted in transit, carried on Google's private global network |
| Operations | Continuous monitoring and detection by security teams |

## Defence in depth

**Defence in depth** means using many independent layers, so that if one fails, the others still protect you. A thief
who gets past the fence still meets locked doors, then a safe, then an alarm. In the cloud, an attacker who steals a
password still meets multi-factor authentication, narrow permissions, encrypted data and monitoring.

## The AI stack has layers too

AI systems add new things to protect. Think of an AI application as a stack of five layers:

| AI layer | What can go wrong | Example protection |
|---|---|---|
| **Infrastructure** | Data exposed while it is being processed | **Confidential Computing** keeps data encrypted in memory while in use |
| **Data** | Sensitive data used in training or grounding | **Sensitive Data Protection** finds and masks it |
| **Models** | Prompt injection, jailbreaks, harmful or leaking answers | **Model Armor** screens prompts and responses |
| **Platform** | Too much access to models, data and tools | **IAM** permissions and audit logs on the AI platform |
| **Agents** | An agent takes actions it shouldn't | Each agent gets its own identity with **least privilege** access |

## Making Google part of your security team

Using a provider that is secure by design raises your **baseline**. Google's scale means its threat researchers see
attacks across the world and harden the platform against them. Secure defaults, such as encryption you don't have to
switch on, protect customers who never touch a setting. Your own team can then focus on what only it can do: your data,
access and configuration.

## A worked example

The bank runs its customer assistant on Google Cloud. The infrastructure layer is protected by Google's data centres,
Titan chips and encryption by default, plus Confidential Computing for processing customer data. Sensitive Data
Protection masks account numbers before documents are used for grounding. Model Armor screens each customer prompt for
prompt injection and each answer for sensitive data. IAM limits which teams can change the model and its settings, and
the assistant's agent has its own identity that can read balances but cannot move money.

## Try it

1. Think of an AI assistant you have used at work or at home.
2. For each of the five AI layers, write one thing that could go wrong.
3. Choose which one worries you most, and which protection from the table would address it.

## Exam tips

- **Secure by design**: Google's own data centres, purpose-built hardware, **Titan** chips and a controlled supply chain.
- **Defence in depth**: many layers, so one failure doesn't expose everything.
- Match AI layers to protections: **Confidential Computing** (infrastructure), **Sensitive Data Protection** (data),
  **Model Armor** (prompts and responses), **IAM** and agent identities (platform and agents).
- Encryption **at rest and in transit is on by default**.

## Key terms

- **Secure by design**: security built in from the start, not added later.
- **Hardware root of trust**: a chip that verifies a machine starts with genuine software.
- **Titan**: Google's custom security chip.
- **Defence in depth**: multiple independent layers of protection.
- **AI stack**: infrastructure, data, models, platform and agents.
