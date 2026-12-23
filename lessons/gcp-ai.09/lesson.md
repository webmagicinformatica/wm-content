# Google's Secure AI Framework (SAIF) and security across the ML lifecycle

A retailer launches a chat assistant for customers. Its network is protected, its staff use strong sign-in, and its databases are encrypted. A week later, a customer types a carefully worded message and the assistant reveals internal discount rules it was never meant to share. Nothing in the old security checklist covered that. AI systems bring new kinds of attack, so they need their own security thinking.

## What secure AI means

**Secure AI** means protecting AI systems, and the data they use, from attacks and misuse at every stage of the machine learning (ML) lifecycle:

- **Data**: collecting and preparing the data a model learns from or looks up.
- **Training**: building or tuning the model.
- **Deployment**: putting the model into an application and connecting it to other systems.
- **Use**: people and other systems sending it requests and receiving outputs.

Security has to cover all four. Protecting only the deployed application leaves the training data, the model itself and the outputs exposed.

## AI-specific threats

| Threat | What happens | Stage |
|---|---|---|
| **Data poisoning** | An attacker slips misleading or harmful examples into training or reference data, so the model learns wrong behaviour | Data, training |
| **Model theft** | Someone copies a model, or its weights, without permission | Training, deployment |
| **Prompt injection** | Hidden or crafted instructions in an input make the model ignore its rules | Use |
| **Sensitive data disclosure** | The model reveals personal or confidential data from its training data, its documents or the conversation | Use |
| **Misuse of outputs** | Outputs are used to cause harm, or trusted without checking, for example code or actions that run automatically | Use |

Traditional controls still matter, but they were not designed for these. A firewall does not stop a cleverly worded prompt.

## SAIF: Google's Secure AI Framework

**SAIF** is Google's conceptual framework for securing AI systems. It describes what good AI security looks like, based on how Google secures its own AI, and Google shares it with the industry so that other organisations can use it. It is a way of thinking and a set of practices, not a product you install. Google publishes SAIF resources at saif.google.

### The six core elements

1. **Expand strong security foundations to the AI ecosystem.** Apply the protections you already trust, such as access control, encryption and software supply chain checks, to models, training data and AI pipelines, and adapt them to AI threats.
2. **Extend detection and response to bring AI into an organisation's threat universe.** Watch AI inputs and outputs for unusual behaviour, use threat intelligence about AI attacks, and include AI systems in incident response plans.
3. **Automate defences to keep pace with existing and new threats.** Attackers can use AI to move faster; defenders can use AI and automation to respond at the same speed and scale.
4. **Harmonise platform-level controls to ensure consistent security across the organisation.** Use the same controls across teams and tools, instead of each project inventing its own; gaps between teams are where attackers get in.
5. **Adapt controls to adjust mitigations and create faster feedback loops for AI deployment.** Test continuously, including **red teaming** (experts attacking your own system on purpose), and update protections as you learn.
6. **Contextualise AI system risks in surrounding business processes.** Judge risk by how the AI is used: an assistant that drafts internal notes carries less risk than one that approves refunds automatically.

## Why it matters to the business

- **A common language**: security, risk, legal and AI teams can discuss the same six elements, instead of talking past each other.
- **A checklist** for reviewing AI projects: for each new use case, ask how each element is covered.
- **Trust**: customers and regulators increasingly expect evidence that AI systems are protected.

## A worked example

The retailer reviews its chat assistant with SAIF:

1. **Foundations**: only the assistant's service account can read the product catalogue; the model and data are access-controlled.
2. **Detection and response**: prompts and responses are logged and watched for injection attempts; AI incidents join the incident plan.
3. **Automation**: screening of prompts and responses runs automatically on every request.
4. **Harmonised controls**: the same rules apply to every AI app in the company.
5. **Adapt**: the team red-teams the assistant before each release and fixes what it finds.
6. **Context**: the assistant can quote prices but cannot issue refunds; a person approves those.

## Try it

1. Pick an AI system you use or know of, at work or in public.
2. Write which lifecycle stages it involves: data, training, deployment, use.
3. Name one threat at each stage.
4. For each of the six SAIF elements, write one question you would ask its owner.
5. Nothing to clean up.

## Exam tips

- Secure AI covers the **whole ML lifecycle**: data, training, deployment and use.
- Know the threats: **data poisoning**, **model theft**, **prompt injection**, **sensitive data disclosure**, misuse of outputs.
- **SAIF** is Google's **conceptual framework** for securing AI, not a product.
- Recognise the six elements in a scenario: foundations, detection and response, automation, harmonised controls, adaptive controls, business context.

## Key terms

- **Secure AI**: protecting AI systems and their data from attacks and misuse.
- **Data poisoning**: tampering with data so a model learns wrong behaviour.
- **Prompt injection**: crafted input that makes a model ignore its instructions.
- **SAIF**: Google's Secure AI Framework.
- **Red teaming**: testing a system by attacking it on purpose to find weaknesses.
