# Transparency and accountability in AI solutions

Priya applies for a small business loan online and is declined in seconds. She asks two questions. First: why? Second: who can I talk to, because I think the system got it wrong? If nobody can answer the first, the system lacks **transparency**. If nobody can answer the second, it lacks **accountability**. These are the last two of Microsoft's six responsible AI principles.

## Transparency

Microsoft's principle: **AI systems should be understandable.** People affected by an AI system should know that AI is involved, roughly how it reaches its results, and what its limits are. Developers and operators need to understand it too, so they can spot problems.

### Transparency in practice

- **Disclose AI interactions:** tell users when they are talking to a chatbot rather than a person.
- **Label AI-generated content:** mark images, text or audio that AI created. Generated images from some models carry content credentials that record their origin.
- **Explain decisions:** give the main factors behind an outcome, for example "declined because the requested amount is high compared with annual revenue".
- **Publish limitations and intended uses:** say what the system is designed for and where it performs poorly. Microsoft publishes **transparency notes** for its AI services, describing each service's intended uses, capabilities and limits.
- **Document the system:** data sources, how the model was evaluated, and known risks.

Transparency doesn't mean publishing the model's internal workings. It means giving each audience the understanding it needs: a simple reason for a customer, detailed documentation for an auditor.

## Accountability

The principle: **people should be accountable for AI systems.** An AI system can't take responsibility for its decisions; the people and organisations that design, deploy and operate it must. "The algorithm did it" is never an acceptable answer.

### Accountability in practice

- **Named owners:** a specific person or team owns each AI system and answers for its behaviour.
- **Governance:** a review board or process that approves high-impact uses and sets standards.
- **Review and sign-off** before release, especially for decisions about people.
- **Audit logs:** records of what the system did and why, so decisions can be checked later.
- **A way to appeal or correct decisions:** people affected can challenge an outcome and reach a human.
- **Compliance:** meeting laws and internal policies that apply to the use case.

## Transparency vs accountability

| | Transparency | Accountability |
|---|---|---|
| The question | Can people understand the system and its decisions? | Who is responsible when it is wrong? |
| Typical failure | No explanation; users don't know AI is involved | Nobody owns the system; no way to appeal |
| Typical controls | Disclosure, explanations, transparency notes | Named owners, governance, audit logs, appeals |
| Clue words | "explain why the loan was declined" | "who is responsible when the system is wrong" |

They support each other: accountability needs transparency (you can't review what you can't understand), and transparency is more useful when someone is accountable for acting on it.

## All six principles together

| Principle | One-line test |
|---|---|
| Fairness | Do similar people get similar outcomes? |
| Reliability and safety | Does it work correctly and safely, even in unexpected conditions? |
| Privacy and security | Is personal data protected and the system secure? |
| Inclusiveness | Can everyone use and benefit from it? |
| Transparency | Can people understand it and its decisions? |
| Accountability | Are people responsible for it? |

## Worked example: the loan decision

The lender fixes Priya's experience:

1. **Transparency:** the decision page now says that an automated system was used, lists the two main factors behind the outcome, and links to a plain-language page about how the system works and its limits.
2. **Accountability:** the credit risk team is named as the owner. Every decision is logged with its inputs. Declined applicants can request a human review, and a governance board reviews the model's results every quarter.

Priya now gets a reason she can act on and a person who can change the outcome if the system was wrong.

## Try it

1. Find the transparency note for one Microsoft AI service, such as Azure Speech or Azure Language, by searching Microsoft Learn for "transparency note".
2. Note one intended use and one limitation it lists.
3. Think of an AI decision that affects you, such as a content recommendation or a fraud alert, and ask: could I get an explanation, and could I appeal?

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Explain why", "users should know they are talking to AI" or "publish limitations" points to **transparency**.
- "Who is responsible", "oversight", "governance" or "audit" points to **accountability**.
- Transparency notes are a transparency practice; governance boards and named owners are accountability practices.
- Learn all six principles by name: fairness, reliability and safety, privacy and security, inclusiveness, transparency, accountability.

## Key terms

- **Transparency:** AI systems should be understandable.
- **Accountability:** people should be accountable for AI systems.
- **Transparency note:** Microsoft's document describing a service's intended uses, capabilities and limits.
- **Audit log:** a record of what a system did, used to review decisions.
- **Governance:** the people, processes and policies that oversee AI use.
