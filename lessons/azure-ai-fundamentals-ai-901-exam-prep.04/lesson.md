# Reliability and safety, privacy and security in AI solutions

A delivery company's route-planning AI works perfectly in testing. Then the first heavy snowfall arrives, roads close, and the system keeps sending drivers down them. A week later, its customer chatbot repeats one customer's home address to another. Nobody was treated unfairly and nobody was excluded, but both failures are serious. The first is about **reliability and safety**; the second is about **privacy and security**.

## Reliability and safety

Microsoft's principle: **AI systems should perform reliably and safely.** A reliable system behaves as intended, consistently, including in conditions its designers didn't plan for. A safe system doesn't cause harm when something goes wrong.

AI makes this harder than with ordinary software because a model's behaviour comes from data, not from rules you wrote. It can fail in ways you didn't foresee when it meets inputs unlike its training data: unusual weather for a vision system, slang for a language model, a new product for a recommender.

### Controls for reliability and safety

- **Test with realistic and edge-case data:** night-time images, noisy audio, misspellings, rare cases, not just the happy path.
- **Set quality thresholds** before release and evaluate against them.
- **Monitor in production:** track errors, drift (inputs that change over time) and user feedback.
- **Plan fallbacks:** when confidence is low, hand over to a person or a simpler rule instead of guessing.
- **Use guardrails** that block harmful output, and keep a human able to override the system.

### Generative AI risks

Generative models add risks of their own:

- **Hallucinations:** fluent, confident answers that are wrong.
- **Harmful content:** hate, violence, sexual or self-harm content in inputs or outputs.
- **Prompt attacks:** users or documents trying to override the system's instructions.

Two practices reduce these. **Grounding** gives the model trusted data to answer from, such as your own documents, so it relies less on memory. **Evaluation** tests the model's answers systematically for accuracy and safety before and after release.

## Privacy and security

The principle: **AI systems should be secure and respect privacy.** AI systems often handle personal data in three places:

- **training data**, which may contain customer records;
- **prompts**, where users type names, account numbers or health details;
- **outputs**, which can repeat or reveal personal data.

Security protects the system itself, its data, models and endpoints, from people who shouldn't have access.

### Controls for privacy and security

- **Data minimisation:** collect and send only the data the task needs.
- **Consent:** tell people how their data is used and get permission where required.
- **Detect and redact personal data (PII):** mask names, phone numbers and addresses before storing or sending text.
- **Access control with Microsoft Entra ID:** give each person or app only the roles it needs, and avoid shared keys.
- **Know where your data goes:** Microsoft states that prompts and outputs sent to Azure OpenAI models in Microsoft Foundry are not used to train those models. Check the data, privacy and security documentation for the details.

## Telling them apart

| | Reliability and safety | Privacy and security |
|---|---|---|
| The question | Does it work correctly and safely, even in unexpected conditions? | Is personal data protected, and is the system secure? |
| Typical failure | Wrong or harmful behaviour in a new situation | Data leaked, exposed or misused |
| Typical controls | Testing, monitoring, fallbacks, guardrails | Minimisation, consent, PII redaction, Entra ID access control |
| Clue words | "unexpected weather breaks the self-driving system" | "leaks a customer's address" |

## Worked example: a health information chatbot

A clinic builds a chatbot that answers questions about appointments and general health information.

1. **Reliability and safety:** the team tests it with vague, misspelled and out-of-scope questions. They ground answers in the clinic's approved leaflets, add guardrails to block harmful content, and route anything that sounds like an emergency to a phone number and a human.
2. **Privacy and security:** the bot asks only for an appointment reference, not a full medical history. Chat logs pass through PII redaction before storage. Staff tools use Microsoft Entra ID roles, so a receptionist can see bookings but not the model's configuration.

## Try it

1. Choose a chatbot or assistant you use.
2. Write two inputs that might make it unreliable, such as an unusual question or a misspelling, and try them if you can.
3. List every piece of personal data you would type into it, and decide which ones it really needs.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Fails in unexpected conditions" or "behaves dangerously" points to **reliability and safety**.
- "Exposes personal data" or "unauthorised access" points to **privacy and security**.
- Testing with edge cases, monitoring and human fallbacks are reliability controls; PII redaction and access control are privacy and security controls.
- Grounding and evaluation reduce hallucinations; guardrails block harmful content.

## Key terms

- **Reliability and safety:** AI systems should perform reliably and safely.
- **Privacy and security:** AI systems should be secure and respect privacy.
- **Edge case:** an unusual input at the limits of what a system expects.
- **Hallucination:** a confident answer that is not true.
- **Grounding:** giving a model trusted data to answer from.
- **PII:** personally identifiable information, such as a name or phone number.
