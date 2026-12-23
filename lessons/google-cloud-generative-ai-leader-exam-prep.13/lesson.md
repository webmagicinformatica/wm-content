# Enterprise-ready AI: responsible, secure, private, reliable and in your control

An insurance company's legal team asks the questions every regulated business asks before adopting gen AI. Will our customer data be used to train someone else's model? Who can see our prompts? What happens if the service goes down during claims season? Can we prove the AI is used responsibly? "Enterprise-ready" means the platform has good answers to these questions built in, not added later.

The exam describes Google Cloud's AI platform as **responsible, secure, private, reliable and scalable**, and as giving you **control** over your data and models.

## Responsible

Google publishes its **AI Principles**, which guide how it builds and deploys AI. On the platform, this shows up as tools you can use:

- **Safety filters** that block harmful content, such as hate speech or dangerous instructions, with settings you can adjust. A children's learning app would set its filters more strictly than an internal research tool.
- **Evaluation tools** to test a model's answers for quality and safety before and after launch.

Responsibility is shared: Google provides the tools, and your organisation decides how strictly to use them. Safety settings are a starting point, not a guarantee, so people still review sensitive answers.

## Secure and private

- **Your data stays yours**: Google Cloud states that your prompts and data are not used to train Google's models without your permission.
- **Encryption**: data is encrypted when it is stored and when it moves across the network, so intercepted data can't be read without the keys.
- **Access control**: **Cloud IAM** (Identity and Access Management) decides who can use which models, data and tools.
- **Data residency**: you can choose the regions where data is stored and processed, to meet local rules.

These commitments are written in Google Cloud's service terms and AI documentation. Check the current terms for the exact wording, because they are what your legal team will rely on.

## Reliable and scalable

- **Global infrastructure**: Google's data centres and network run services in many regions.
- **Service level agreements (SLAs)**: written uptime commitments for many services.
- **Capacity for production**: the platform is built to move from a small pilot to heavy production traffic without being rebuilt, so a pilot that works doesn't need a second, more expensive project to go live.

## Control over your data and models

Enterprise-ready also means **you** stay in charge:

- **Governance**: you decide which data AI can reach, and access rights follow the user.
- **Choice of models**: Google's first-party models, such as Gemini, and open models, such as Gemma, in Model Garden.
- **Pre-built or customisable**: use ready-made solutions, or build your own.
- **Agents within limits**: agents act only within the permissions you set, for example "can look up an order, cannot issue refunds over a set amount".

## Democratised AI: a ladder from no-code to full code

**Democratised** AI means people who are not AI specialists can build with it. Google Cloud offers a ladder of tools:

| Rung | Tool | Who uses it |
|---|---|---|
| No-code | **Gemini Enterprise** (build simple agents by describing them), **AppSheet** (build apps without code) | Business users |
| Low-code | **Agent Studio** (design and test prompts in the browser) | Analysts, product teams |
| Pre-trained | **APIs** for vision, speech, translation and documents; pre-trained models | Developers adding AI quickly |
| Full code | **Agent Platform** with your own code and frameworks | Data scientists, engineers |

The benefit: more people can solve their own problems, while specialists focus on the hardest ones. All rungs sit on the same secure, governed platform.

## A worked example

The insurance company's legal team gets its answers:

1. **Training**: the service terms say prompts and claims data are not used to train Google's models without permission.
2. **Access**: IAM limits the claims assistant to the claims team; access rights follow each user.
3. **Residency**: data is kept in a region the regulator accepts.
4. **Reliability**: the service runs under an SLA, with capacity planned for claims season.
5. **Responsibility**: safety filters are on, and answers are evaluated before launch.

Then the business moves: a claims manager builds a simple FAQ agent in Gemini Enterprise with no code, while the data science team builds a fraud-review agent on Agent Platform.

## Try it

1. Search for "Google Cloud AI Principles" and read the short list of principles.
2. Search for Google Cloud's generative AI data governance page and find the statement on whether customer data is used for training.
3. Write down, in one sentence each, how the platform answers the five legal questions from the example.

## Exam tips

- Enterprise-ready: **responsible, secure, private, reliable, scalable**, with **control** over your data.
- Your prompts and data aren't used to train Google's models without permission; check the current terms.
- **IAM** controls access; data residency choices help meet local rules; SLAs cover reliability.
- **Democratised AI**: no-code and low-code tools (Gemini Enterprise, AppSheet, Agent Studio), pre-trained APIs and models.
- Agents act within the permissions you set.

## Key terms

- **AI Principles**: Google's published guidelines for building AI responsibly.
- **Data residency**: choosing where data is stored and processed.
- **SLA**: a written commitment on a service's uptime.
- **Democratised AI**: making AI usable by people who are not specialists.
- **IAM**: Identity and Access Management, which controls who can do what.
