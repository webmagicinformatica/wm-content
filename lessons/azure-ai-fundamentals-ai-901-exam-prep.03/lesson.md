# Fairness and inclusiveness in AI solutions

A bank tests its new loan-approval model and finds it works well overall. Then someone splits the results by group. Applicants from one postcode area are declined far more often than similar applicants elsewhere, even with the same income and credit history. Separately, the bank's voice assistant struggles with customers who have strong regional accents. Both are responsible AI problems, but they are different ones: the first is about **fairness**, the second about **inclusiveness**.

## Fairness

Microsoft's principle is short: **AI systems should treat all people fairly.** In practice that means similar people should get similar outcomes. Fairness matters most where a decision affects someone's life: loans, hiring, insurance, medical triage, school admissions.

### Where unfairness comes from

A model learns patterns from data. If the data or the labels carry bias, the model learns the bias too. Common sources:

- **Unrepresentative training data:** one group is under-represented, so the model is less accurate for it.
- **Biased labels:** past decisions made by people, including their mistakes, become the "right answers".
- **Proxies:** the model doesn't see a protected attribute, such as ethnicity, but sees something closely linked to it, such as postcode.
- **Different error rates:** a system that is 95% accurate overall can be much less accurate for one group.

### What to do about it

- Use **diverse, representative data**, and check who is missing.
- **Measure results per group**, not only overall: approval rates, error rates, false positives and false negatives.
- Keep **human review** for high-impact decisions, with a way to appeal.
- Use **fairness tools** that compare a model's behaviour across groups, and fix problems before release.

## Inclusiveness

The principle: **AI systems should empower everyone and engage all people, regardless of their backgrounds.** Fairness asks whether outcomes are equal; inclusiveness asks whether everyone can *use* the system in the first place. It covers people with disabilities, people who speak other languages or have different accents, older users, and people with slow or unreliable connections.

### Inclusive design in practice

- **Captions and transcripts** for people who are deaf or hard of hearing.
- **Speech output and screen-reader support** for people with low vision.
- **Testing speech recognition across accents** and languages, not only the developer's own.
- **Plain-language outputs**, so answers are understandable to people with different reading levels.
- **Several ways to interact**: text, voice and touch, so one limitation doesn't lock someone out.
- **Involving diverse users** in design and testing from the start.

## Fairness vs inclusiveness

| | Fairness | Inclusiveness |
|---|---|---|
| The question | Does the system treat similar people the same way? | Can everyone use and benefit from the system? |
| Typical failure | Worse outcomes or more errors for one group | Some people can't use it at all |
| Typical fix | Representative data, per-group measurement, human review | Accessible design, captions, many languages and accents |
| Clue words | "performs worse for one group", "biased decisions" | "cannot be used by people who are deaf or have low vision" |

The two often meet. A speech system that misrecognises one accent more often has a fairness problem (unequal error rates) and an inclusiveness problem (those users struggle to use it). In exam questions, look at what the scenario stresses: unequal *outcomes* point to fairness, being *excluded from use* points to inclusiveness.

## Worked example: a hiring screener

A company uses AI to rank job applications. It wants to act responsibly:

1. **Fairness check:** it compares shortlisting rates for men and women with similar experience and finds a gap. Investigation shows the model learned from ten years of past hiring, which favoured one group. The team retrains with balanced data, removes features that act as proxies, and adds a human reviewer for every rejection.
2. **Inclusiveness check:** the application form is a timed online test. Candidates using screen readers can't finish it in time. The company adds accessible formats, extra time on request, and a phone option.

The first fix makes the outcomes fairer. The second makes sure everyone can take part.

## Try it

1. Pick an AI feature you use, such as voice dictation, photo tagging or a recommendation list.
2. Write one way it could be unfair (worse results for a group) and one way it could exclude someone (a person who can't use it).
3. For each, write one control from this page that would reduce the risk.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Performs worse for one group" or "biased outcomes" points to **fairness**.
- "Can't be used by people who are deaf, blind or have low vision", or "doesn't support other languages", points to **inclusiveness**.
- Measuring results **per group** is a fairness control; captions and accessible design are inclusiveness controls.
- Representative training data is the most common fix for unfair accuracy across groups.

## Key terms

- **Fairness:** AI systems should treat all people fairly.
- **Inclusiveness:** AI systems should empower everyone and engage all people.
- **Bias:** a systematic skew in data or results that favours or harms a group.
- **Proxy feature:** a feature closely linked to a protected attribute, such as postcode standing in for ethnicity.
- **Accessibility:** design that lets people with disabilities use a system.
