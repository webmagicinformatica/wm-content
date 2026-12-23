# Data quality and accessibility: the six things to check

A support team wants an AI assistant that suggests answers to customer tickets, based on five years of past tickets. The idea sounds simple. Then someone looks at the data: one year is missing, two regions use different category names, and the old tickets are stored in a system nobody can export from. The model has not even been chosen yet, and the project is already stuck.

Data for AI is like ingredients for a restaurant. A great chef can't fix spoiled or missing ingredients. A great model can't fix poor or unreachable data.

## Data quality

Good-quality data is **accurate** (it's correct) and **current** (it's up to date). The exam guide names three more qualities to check:

- **Completeness**: no big gaps. A year of missing tickets, or half the records without a product name, means the model learns from a partial picture.
- **Consistency**: the same formats and definitions across sources. If one region calls it "billing" and another calls it "payments", the model sees two different things.
- **Relevance**: the data is about the task. Marketing emails won't help an assistant answer technical support questions.

## Data accessibility

Quality is not enough. The data also has to be reachable and usable:

- **Availability**: the data is there when the AI needs it, not locked in an old system or someone's laptop.
- **Cost**: storing, moving and processing the data has to be affordable. Copying large archives between systems costs money and time.
- **Format**: the data is in a form the tools can use. Scanned images of paper forms need extra work before a model can search them.

Accessibility also includes **permission**: you must be allowed to use the data for this purpose, and the right people must be able to see it.

## Garbage in, garbage out

This old computing phrase still applies. A model trained on poor data, or grounded on poor data (given it to answer from), gives poor answers. The same is true for **bias**. If past tickets from one customer group were always handled more slowly, a model learning from them may repeat that pattern. Bias in the data becomes bias in the output.

## Practical checks

Before an AI project starts, ask five questions about each data source:

1. **Who owns it?** Someone must be able to approve its use and fix problems.
2. **Where does it live?** One system, many systems, or files on shared drives.
3. **How often does it change?** A price list that changes daily needs a fresh feed, not a copy from last year.
4. **Does it contain personal data?** Names, phone numbers and account details need privacy controls.
5. **Do access rights follow the user?** An assistant should only show a document to someone who could already open it. Otherwise it could pass private details to people who shouldn't see them.

## Why it takes so long

Data readiness is often the longest part of an AI project. Finding sources, agreeing definitions, cleaning records and sorting out permissions is slow, careful work. Leaders help most by funding it early and treating it as part of the project, not as a delay before the "real" work. A useful habit is to score every data source with the six checks before you compare models or vendors.

## A worked example

The support team scores its ticket data with a simple traffic-light checklist:

| Check | Light | Finding |
|---|---|---|
| Completeness | Amber | One year of tickets missing |
| Consistency | Red | Regions use different category names |
| Relevance | Green | Tickets match the support task |
| Availability | Amber | Old tickets in a system that's hard to export |
| Cost | Green | Data volume is modest |
| Format | Green | Text tickets, easy to process |

The red light comes first: the team agrees one list of categories and maps the old names to it. Then it recovers the missing year and plans the export. Only after that does it choose a model. The checklist turned a vague worry into three clear tasks.

## Try it

1. Pick any small public or made-up dataset you know, such as a list of your own book collection or a sample table from a public website.
2. Score it against the six checks: completeness, consistency, relevance, availability, cost and format.
3. Give each a green, amber or red light and write one sentence of evidence for each.
4. Note which red or amber item you would fix first and why.

## Exam tips

- Quality: complete, consistent, relevant (and accurate and current). Accessibility: available, affordable, in a usable format.
- "Garbage in, garbage out": poor or biased data gives poor or biased output, however good the model.
- Access rights should follow the user when AI searches company data.
- Data readiness is often the longest step; leaders should fund it early.

## Key terms

- **Data quality**: how accurate, complete, consistent, relevant and current data is.
- **Data accessibility**: whether data is available, affordable and in a usable format, with permission to use it.
- **Completeness**: no big gaps in the data.
- **Consistency**: the same formats and definitions across sources.
- **Garbage in, garbage out**: poor input data leads to poor output.
