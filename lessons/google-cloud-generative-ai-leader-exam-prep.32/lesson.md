# Google Cloud security tools for AI: IAM, Security Command Center, Model Armor and monitoring

A bank is about to launch an assistant that answers customers' questions about their accounts. The security lead asks four questions: Who and what can reach the model and the data? How will we know if something is wrong? What stops a customer from tricking the assistant? And what stops account numbers from reaching the model at all? Each question maps to a Google Cloud tool. Think of them as layers around the AI application.

## The foundation: secure-by-design infrastructure

Every layer sits on Google's **secure-by-design infrastructure**: security built in from the start, not added later.

- **Custom hardware**: Google designs its own servers and security chips, so it controls what runs from the hardware up.
- **Encryption by default**: data is encrypted when stored and when it moves across Google's network, without extra set-up.
- **A hardened global network**: Google's private network carries traffic between its data centres, with protections against attacks.

You get this layer automatically. The other layers you configure.

## Identity and Access Management (IAM): the door

**Cloud IAM** decides **who and what can use which resources**. "Who" means people. "What" means services, which use **service accounts**, and AI agents, which on Agent Platform can get their own **Agent Identity**, a per-agent identity managed in IAM.

- Grant **least privilege**: each person, service or agent gets only the access its job needs. An assistant that answers product questions has no reason to read payroll data.
- Control which models, data stores and tools each identity can use.

Example: the bank's assistant runs under its own identity in IAM. It can read the product FAQ and call one account-lookup tool. It cannot read the HR database or change accounts.

## Model Armor: at the prompt

**Model Armor** screens **prompts** going into a model and **responses** coming out. It looks for:

- **Prompt injection** and **jailbreaks**: inputs that try to make the model ignore its rules.
- **Sensitive data**, such as card numbers, in prompts or responses.
- **Harmful content**, such as hate or dangerous instructions.

You set policies for what to flag or block. Because it sits outside the model, it can protect different models and applications in the same way.

## Sensitive Data Protection: before data reaches a model

**Sensitive Data Protection** (formerly Cloud DLP) **finds** sensitive data, such as names, phone numbers and identity numbers, in text, files and tables, and **de-identifies** it, for example by **masking** it (hiding part of it) or replacing it with a **token**. Use it to clean documents before they are used for grounding or tuning, and to keep sensitive data out of prompts and logs.

## Security Command Center: watching everything

**Security Command Center** gives a **central view of security posture** across your Google Cloud resources, including AI workloads:

- **Posture**: settings that are risky, such as data open to the public.
- **Vulnerabilities**: weaknesses that need fixing.
- **Threats**: signs of attack in progress.

It helps the security team see problems across many projects in one place and decide what to fix first.

## Workload monitoring: recording what happens

- **Cloud Logging** collects logs: records of what applications and services did.
- **Cloud Monitoring** tracks metrics and sends alerts, such as a sudden jump in requests or errors.
- **Audit logs** record who did what, where and when: for example, who changed a model's access settings.

Logs are how you investigate an incident and prove to auditors what happened. Treat logs as sensitive too, because prompts can contain personal data.

## A worked example

The bank's assistant, layer by layer:

| Question | Tool |
|---|---|
| Who and what can reach it? | **Cloud IAM**: its own identity, least privilege |
| What stops tricks and leaks in conversation? | **Model Armor** screens every prompt and response |
| What keeps account numbers out? | **Sensitive Data Protection** masks them in documents and logs |
| How do we see risks across projects? | **Security Command Center** |
| What happened, and who changed what? | **Cloud Logging**, **Cloud Monitoring**, audit logs |

All of it runs on secure-by-design infrastructure. No single tool is enough on its own.

## Try it

1. Pick an AI assistant you know of, or imagine one.
2. Write one line for each layer: IAM, Model Armor, Sensitive Data Protection, Security Command Center, logging and monitoring.
3. For IAM, list what the assistant needs to read, and remove anything it doesn't.
4. Nothing to clean up.

## Exam tips

- **IAM** = who and what can access which resources; think **least privilege**.
- **Security Command Center** = central view of posture, vulnerabilities and threats.
- **Model Armor** = screens prompts and responses for injection, jailbreaks, sensitive data and harmful content.
- **Sensitive Data Protection** = find and de-identify sensitive data before it reaches a model.
- **Cloud Logging**, **Cloud Monitoring** and audit logs = see and prove what AI systems do.

## Key terms

- **Least privilege**: giving only the access a job needs.
- **Service account**: an identity for an application or service.
- **Jailbreak**: an input designed to get around a model's safety rules.
- **Security posture**: how well protected your resources are overall.
- **Audit log**: a record of who did what, where and when.
