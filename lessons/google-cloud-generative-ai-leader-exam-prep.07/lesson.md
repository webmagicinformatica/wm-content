# Data for AI: structured and unstructured, labeled and unlabeled

An insurance company wants AI to speed up claims. It has a sales table of policies, thousands of PDF contracts, recordings of customer calls and photos of damaged cars. All of it is "data", but each kind behaves very differently in an AI project. Two simple questions sort it out: is it structured or unstructured, and is it labeled or unlabeled?

## Structured data

**Structured data** is organised in rows and columns with a fixed meaning for each column. Every row of a sales table has a date, a product, a quantity and a price. Because the format is predictable, structured data is easy to search, filter, add up and chart.

Common examples:

- Sales and finance tables
- Customer records in a CRM (customer relationship management) system
- Spreadsheets of stock levels or prices

On Google Cloud, structured data often lives in databases such as **BigQuery** (a data warehouse for analysis at large scale) or **Cloud SQL** (a managed relational database for applications).

## Unstructured data

**Unstructured data** has no predefined format. There are no columns telling you what each part means. Examples:

- Emails and chat logs
- PDF contracts, reports and manuals
- Call recordings
- Product photos and video

Most company data is unstructured. For years, it sat unused because traditional software could not read a contract or listen to a call. This is where generative AI is strong: foundation models can read text, look at images and listen to audio, so they can summarise a contract or pull the key facts out of a call.

## Semi-structured data

Between the two sits **semi-structured data**: it has some labels or structure but also free content. A JSON file (a text format of named fields) or a web form with a free-text "describe the problem" box are good examples.

## Labeled and unlabeled data

The second question is about answers.

- **Labeled data** has a tag or answer attached to each example. A photo marked "damaged", a support ticket marked "billing", an email marked "spam".
- **Unlabeled data** is raw: just the photo, ticket or email, with no tag.

Labels matter because many traditional machine learning models learn from examples with the right answer attached. But labeling takes time and money: someone, often an expert, has to look at each example and decide. Foundation models were trained mostly on unlabeled data, which is one reason they are so broad. When you tune a model for a specific task, though, you usually need a smaller set of good labeled examples.

| | Structured | Unstructured |
|---|---|---|
| Shape | Rows and columns | No fixed format |
| Examples | Sales table, CRM records | Emails, PDFs, calls, images |
| Easy to search | Yes | Harder without AI |
| Where on Google Cloud | BigQuery, Cloud SQL | Often files in Cloud Storage |

Structured and labeled are separate questions. A photo is unstructured, and it can still be labeled "damaged".

## What it means for an AI project

Unstructured data used to be hard to use. Foundation models change that, because they can read it directly. That opens up a large store of value: years of emails, contracts and call notes that no one could analyse before.

It does not make the data ready by itself. Unstructured data still needs to be:

- **Found**: you need to know where the contracts and recordings live.
- **Cleaned**: duplicates, old versions and broken files removed.
- **Permissioned**: only people and systems allowed to see a document should be able to reach it through AI.

## A worked example

Back to the insurance company. It sorts its data:

1. **Policy sales table**: structured, kept in BigQuery. Useful for reporting and for checking which policy a claim belongs to.
2. **PDF contracts**: unstructured. A Gemini model can read them to answer "Is flood damage covered for this policy?"
3. **Call recordings**: unstructured. They can be transcribed and summarised for the claims handler.
4. **Car photos**: unstructured. Some were labeled "minor damage" or "major damage" by assessors. That labeled set could help tune or test a model that suggests a damage level, with a person making the final decision.

The team now knows which data needs labeling, which needs permissions checked, and which is ready to use.

## Try it

1. Open the Gemini app with your personal Google account.
2. Paste a short made-up table of five sales (date, product, amount) and ask: "Which product sold most?"
3. Paste a short made-up customer email complaining about a late delivery and ask: "What is the customer's main problem, in one sentence?"
4. Notice that the model handled both structured and unstructured data.
5. Clean up: delete the chat from your Gemini activity if you don't want to keep it.

## Exam tips

- Rows and columns, easy to query: **structured**. Emails, PDFs, images, audio and video: **unstructured**.
- Most enterprise data is unstructured, and gen AI is well suited to it.
- **Labeled** means an answer or tag is attached; labeling costs time and money.
- Structured or unstructured is a different question from labeled or unlabeled.
- Data still has to be found, cleaned and permissioned before AI can use it safely.

## Key terms

- **Structured data**: data in a fixed format of rows and columns.
- **Unstructured data**: data with no predefined format, such as text, images, audio and video.
- **Semi-structured data**: data with some structure and some free content, such as JSON or forms.
- **Labeled data**: examples with a tag or correct answer attached.
- **Unlabeled data**: raw examples with no tag.
