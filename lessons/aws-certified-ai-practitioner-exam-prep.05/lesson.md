# Data for AI: labeled and unlabeled, structured and unstructured, tabular, time-series, image and text

Picture a small online shop. It keeps a spreadsheet of orders, a chart of daily sales, a folder of product photos and an inbox full of customer emails. All four are data. Each one suits a different kind of model and needs different preparation. When you can name the type of data in a scenario, you can usually name the kind of model it fits. You can also tell whether someone has to label the data first.

## Two questions to ask about any dataset

Before you think about models, ask two questions:

1. **Is it labeled?** Does each example already carry the answer you want the model to learn?
2. **What shape is it?** Does it fit in a table, or is it free-form content such as text or images?

The answers point you to the type of learning, the kind of model and the work needed before training.

## Labeled and unlabeled data

**Labeled data** means each example comes with the answer, called the **label** or target. Some examples:

- past emails marked spam or not spam
- photos tagged cat or dog
- past customers marked as stayed or left

Supervised learning needs labeled data, because the model learns by comparing its guesses with the labels.

**Unlabeled data** is raw: emails, photos or clicks with no answer attached. Unsupervised learning can still find groups and patterns in it, for example customer segments.

Labels are expensive. Someone has to look at each example and decide the answer. When the labeler must be an expert, the cost rises. A doctor labeling X-rays or a lawyer labeling contracts is slow and costly.

**Amazon SageMaker Ground Truth** helps here. It is a managed service for labeling data at scale. The labelers can be people from your own team or an outside workforce. For some tasks it can also label part of the data automatically, which reduces cost. Check the current documentation for the supported task types and the pricing page for costs.

## Structured and unstructured data

| | Structured | Unstructured |
|---|---|---|
| Shape | Rows and columns | No fixed layout |
| Examples | Spreadsheets, sales records, CSV files, database tables | Text, images, audio, video |
| Working with it | Easy to sort, filter and query | You usually need a model to pull meaning out of it |

In structured data, each column has a meaning, such as price or date. Unstructured data is common in business: emails, scanned forms, call recordings. To use it, you often need computer vision or natural language processing.

## Four common data types

| Type | What it looks like | Examples |
|---|---|---|
| Tabular | Rows of records with named columns | Customers with age, plan and monthly spend |
| Time-series | Values ordered by time | Daily sales, a sensor reading every minute |
| Image | Pixels | Photos, scanned forms, X-rays, video frames |
| Text | Written language | Emails, product reviews, chat messages, documents |

Tabular and time-series data are usually structured. In time-series data the order matters, because earlier values help predict later ones. Images and text are unstructured. Audio is also unstructured, and it is often turned into text first using speech recognition.

## Data quality basics

A model learns only what the data shows it. Check four things before training:

- **Complete**: few missing values.
- **Accurate**: values and labels are correct. Wrong labels teach the model wrong answers.
- **Consistent**: dates, units and category names are written the same way everywhere. You don't want kilograms in one row and pounds in the next.
- **Enough examples of each case**: a fraud model trained on almost no fraud examples will struggle to find fraud.

## Matching data to tasks

| Data | Natural task | Example |
|---|---|---|
| Time-series | Forecasting | Next month's demand |
| Images | Computer vision | Detecting objects, reading text in a photo, spotting damage |
| Text | Natural language processing (NLP) | Sentiment, translation, summaries, routing emails |
| Labeled tables | Classification and regression | Predicting churn or a house price |

## Worked example: one shop, four datasets

Back to the online shop:

| Dataset | Type | Labeled? | Possible model |
|---|---|---|---|
| Order history | Tabular, structured | Yes: each past customer marked stayed or left | Churn classifier |
| Daily sales | Time-series, structured | No extra labels needed: the later values act as the answers | Demand forecast |
| Product photos | Image, unstructured | Not yet: someone must label a set by category first | Product tagging |
| Support emails | Text, unstructured | Unlabeled: group by topic. Labeled by team: train a router | Ticket routing |

The photos show the labeling cost in practice. To tag products by category, someone has to label a sample of photos first. That is where a labeling service such as SageMaker Ground Truth helps.

## Try it

This is a paper exercise. You need no AWS account.

1. Draw a table with four columns: Sample, Type, Structured or unstructured, Labeled or unlabeled.
2. Sort these six samples: a CSV of loan applications with an approved column; hourly electricity readings from a meter; a folder of untagged holiday photos; hotel reviews each with a star rating; recorded support calls; a list of customers with no outcome column.
3. For each sample, write one task it suits, for example forecasting or classification.
4. Check yourself. The loan CSV is tabular, structured and labeled (classification). The meter readings are time-series (forecasting). The photos are unlabeled images. The reviews are text labeled by star rating (sentiment). The calls are unstructured audio, often turned into text first. The customer list is unlabeled tabular data (clustering into segments).
5. Nothing to clean up: you created no resources.

## Exam tips

- "Labeled historical data" with a known answer points to supervised learning. Data with no labels points to unsupervised learning, such as clustering.
- A scenario about labeling a large dataset with human workers points to Amazon SageMaker Ground Truth.
- Clue words such as daily, hourly, over time or sensor readings mean time-series data, which suits forecasting.
- Photos and scanned documents point to computer vision. Emails, reviews and chat point to NLP.
- Text, images, audio and video are unstructured. Rows and columns are structured.

## Key terms

- **Label**: the answer attached to an example, which the model learns to predict.
- **Labeled data**: examples that each carry a label. **Unlabeled data**: examples without one.
- **Structured data**: data in rows and columns with a fixed meaning per column.
- **Unstructured data**: data with no fixed layout, such as text, images, audio and video.
- **Tabular data**: rows of records with named columns.
- **Time-series data**: values recorded in time order, where the order matters.
- **Amazon SageMaker Ground Truth**: a managed service for labeling data at scale with human labelers and, for some tasks, automatic labeling.
- **Data quality**: how complete, accurate and consistent a dataset is, and whether it has enough examples of each case.
