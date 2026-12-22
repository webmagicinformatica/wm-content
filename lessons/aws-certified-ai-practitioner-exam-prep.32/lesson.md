# Datasets for responsible AI: inclusive, diverse, balanced and well labeled

Imagine a voice assistant in a bank's call centre. Most callers are understood well, but customers with some regional accents are misheard again and again. They repeat themselves, give up or get transferred. Nothing in the code is broken. The model learned from the recordings it was given, and those recordings did not represent everyone who calls.

This is why responsible AI starts with data. A model can only be as fair and as reliable as the examples it learns from.

## The features of responsible AI

Responsible AI is usually described through a small set of features. You will see these words in the AWS Certified AI Practitioner exam guide and in AWS documentation.

| Feature | What it means in practice |
|---|---|
| Fairness (avoiding unfair bias) | The system treats groups of people equitably. Its errors and outcomes do not unfairly favour or harm a group. |
| Inclusivity | The system works for everyone it is meant to serve, whatever their accent, language, age or ability. |
| Robustness | The system keeps working when inputs are noisy, unusual or different from the training data. |
| Safety | The system avoids harmful outputs and harmful actions. |
| Veracity | The system's outputs are truthful and accurate. |

The word *bias* has two meanings. Statistical bias describes a model too simple to capture the pattern (underfitting). Unfair bias describes a system that treats some people worse than others. This lesson is about the second meaning, and data is its most common cause.

## Four qualities of a responsible dataset

### Inclusive and diverse

An inclusive, diverse dataset represents all the people and situations the system will meet in real use. For a speech model, that means different accents, ages, speaking speeds and background noise. For an image model, it means different skin tones, lighting and cameras. The question to ask is: who or what is missing?

### Balanced

A balanced dataset gives each group and each important case enough examples for the model to learn it well. Balanced does not always mean exactly equal counts. It means no group is so thin that the model treats it as noise. Common ways to improve balance:

- collect more real examples from underrepresented groups
- resample: use extra copies of rare examples (oversampling) or fewer common ones (undersampling)
- add realistic variations of existing examples (data augmentation)

Collecting more real data is usually the strongest fix, because resampling cannot add information that was never collected.

### Curated, trustworthy sources

Curated data has been chosen and checked on purpose, not collected and used as-is. Curation includes:

- knowing where each source came from, and that you have permission to use it
- removing duplicates, corrupt files and harmful or toxic content
- documenting what the dataset contains and what it leaves out

Trustworthy sources support veracity and robustness. Documenting data origins comes back when we look at data lineage and model cards.

### Well labeled

In supervised learning, every example carries a label: the correct answer the model should learn, for example the true transcript of a recording or the category of a support ticket. Labels must be accurate and consistent.

## How bad labels teach bad behaviour

A model learns whatever its labels say. If labelers are rushed or careless, the model learns their mistakes. If labelers bring their own assumptions, for example marking accented recordings as unclear more often, the model learns that bias and repeats it on every prediction, at scale.

Ways to protect label quality:

- write clear labeling guidelines, with examples of hard cases
- have more than one person label the same items
- review the items where labelers disagree, and check samples of finished work
- use diverse labelers when the task involves judgement about people

Amazon SageMaker Ground Truth helps you manage labeling work at scale, including human labelers and review steps.

## Worked example: a speech model that struggles with some accents

A team trains a speech-to-text model for the call centre. Most recordings come from speakers with one accent. When they measure errors for each accent group, the picture looks like this (illustrative values):

| Accent group | Share of training recordings | Transcription errors |
|---|---|---|
| Group A | Large | Low |
| Group B | Small | High |
| Group C | Very small | Very high |

The overall average looks acceptable, and that hides the problem. The fix starts with the data:

1. Collect more recordings from groups B and C, with consent, from trusted sources.
2. Transcribe them with clear guidelines, and review transcripts where labelers disagree.
3. Retrain, then measure the error rate for each group separately, not only the average.

The goal is a smaller gap between groups, not just a better average. Measuring each group separately is called subgroup analysis; tools that automate it come up when we look at SageMaker Clarify.

## Diverse vs balanced

| Diverse | Balanced |
|---|---|
| Many kinds of people and cases | Enough examples of each kind |
| Asks: who is missing? | Asks: who is there but too thin? |
| Fix: widen your sources | Fix: collect more or resample |

## Try it

Practise spotting an unbalanced dataset in a spreadsheet. The numbers are made up.

1. Open a new spreadsheet in Excel or Google Sheets.
2. In row 1, type the headings `Group`, `Examples`, `Errors`, `Share`, `Error rate`.
3. In rows 2 to 4, enter `A`, `800`, `40`; then `B`, `150`, `30`; then `C`, `50`, `20`.
4. In D2 and E2, enter these formulas, then copy them down to row 4:

```
=B2/SUM($B$2:$B$4)
=C2/B2
```

5. Format columns D and E as percentages. Group A should show 80% of the examples and a 5% error rate; Group C should show 5% of the examples and a 40% error rate.
6. Write two sentences: which group is underrepresented, and what data you would collect and how you would label it.
7. Clean up: nothing was created in AWS. Delete the spreadsheet if you don't want to keep it.

## Exam tips

- Learn the features of responsible AI named in the exam guide: bias, fairness, inclusivity, robustness, safety and veracity. Expect a scenario that describes a behaviour and asks which feature it shows.
- When a model performs worse for one group, look for the answer about more representative or balanced training data. Training longer on the same data or changing inference settings does not fix it.
- The guide's dataset characteristics are inclusivity, diversity, curated data sources and balanced datasets. Match missing groups to diversity, and too few examples of a group to balance.
- Poor label quality is a source of unfair bias. Clear guidelines, several labelers and review of disagreements are the usual answers.
- Read the scenario to see which bias is meant: underfitting, or unfair treatment of people.

## Key terms

- **Fairness**: equitable treatment of groups, without unfair bias.
- **Inclusivity**: the system works for everyone it is meant to serve.
- **Robustness**: reliable behaviour on noisy or unexpected inputs.
- **Veracity**: truthful, accurate outputs.
- **Balanced dataset**: enough examples of every group and important case.
- **Curated data source**: data chosen, checked and documented on purpose.
- **Label**: the correct answer attached to a training example.
- **Subgroup analysis**: measuring model performance separately for each group.
