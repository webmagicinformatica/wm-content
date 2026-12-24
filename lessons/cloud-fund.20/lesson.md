# Analytics and AI on three clouds: data warehouses, Amazon Bedrock, Microsoft Foundry and Gemini Enterprise Agent Platform

A retail chain collects sales from hundreds of shops every day. The managers want a dashboard of yesterday's sales by region, the support team wants scanned invoices read automatically, and someone asks whether staff could simply type a question like "which products sold best last week?" and get an answer. All three requests use the same foundation: store data, analyse it, then add AI. Each cloud has services for every step.

## Data warehouses

A **data warehouse** stores large amounts of structured data for analysis with SQL. It is built to scan and summarise millions or billions of rows quickly, rather than to handle many small updates like an application database.

- **Amazon Redshift** on AWS.
- **Microsoft Fabric** on Microsoft's cloud, an analytics platform that includes a data warehouse and a lakehouse, which combines a data lake with warehouse-style queries.
- **BigQuery** on Google Cloud, a serverless warehouse where you don't manage servers or clusters.

## Getting data in: streaming and pipelines

Data has to reach the warehouse first, either as a constant **stream** of events or in **batches** through pipelines that copy and clean it:

- **AWS**: **Amazon Kinesis** for streaming data, **AWS Glue** for preparing and moving data.
- **Azure**: **Azure Event Hubs** for streaming events, **Fabric pipelines** (Data Factory in Fabric) for moving and transforming data.
- **Google Cloud**: **Pub/Sub** for messages and events, **Dataflow** for stream and batch processing.

Streams suit events that happen all day, such as sales or clicks; batches suit nightly copies from other systems.

## Ready-made AI APIs

You don't need to build a model to use AI. Each cloud offers **pre-trained AI services** that you call through an API:

| Task | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Images and video | Amazon Rekognition | Azure Vision | Vision AI |
| Documents and forms | Amazon Textract | Azure Document Intelligence | Document AI |
| Speech to text | Amazon Transcribe | Azure Speech | Speech-to-Text |
| Translation | Amazon Translate | Azure Translator | Cloud Translation |

On Azure these are part of **Foundry Tools** (formerly Azure AI services). These are the quickest way to add a capability such as reading invoices or captioning audio. You send a file or audio and get back structured results, such as the text, the fields of a form or the objects in a photo.

## Generative AI platforms

**Generative AI** models create text, images or code from instructions. Each cloud has a platform that gives access to **foundation models**, large pre-trained models, plus tools to build applications on them:

- **Amazon Bedrock**: many foundation models from several companies, with tools for building **agents** (AI that can take steps and call tools) and **guardrails** that filter harmful or off-topic content.
- **Microsoft Foundry** (formerly Azure AI Foundry): models including OpenAI's, plus tools for agents and for evaluating model answers.
- **Gemini Enterprise Agent Platform** on Google Cloud (formerly Vertex AI): Gemini and other models, with agents and evaluation tools.

A common pattern is **retrieval-augmented generation**: the application looks up relevant company data and gives it to the model with the question, so answers are based on your data rather than only on what the model learned in training.

## Building your own models

When ready-made services aren't enough, **machine learning platforms** help you prepare data, train, evaluate and deploy your own models:

- **Amazon SageMaker AI**
- **Azure Machine Learning**
- **Gemini Enterprise Agent Platform**, which also covers custom model training on Google Cloud

## The shared pattern

1. **Store** data reliably, in object storage and databases.
2. **Analyse** it in a warehouse, with dashboards and reports.
3. **Add AI**: ready-made APIs first, generative AI where it helps, custom models only when needed.

Throughout, keep **responsible AI** and **data protection** in mind: check what data you send to a model, who can see the answers, how outputs are reviewed, and what the provider's terms say about using your data.

## A worked example

The retail chain:

1. Streams sales events from shops into the cloud and lands them in a warehouse (Redshift, Fabric or BigQuery).
2. Builds a dashboard of daily sales by region on top of the warehouse.
3. Uses a document AI service to read scanned supplier invoices.
4. Builds a question-answering assistant on a generative AI platform that looks up warehouse figures before answering, with guardrails and access limited to staff.

## Try it

1. Open the product page of Amazon Bedrock, Microsoft Foundry or Gemini Enterprise Agent Platform.
2. Find the list of available models and note two from different companies.
3. Open the page of one ready-made AI API, such as a document or speech service, and read what inputs it accepts.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Starting with a custom model when a ready-made API already does the job.
- Sending personal or confidential data to an AI service without checking the rules.
- Using an application database for heavy analysis and slowing down the application.
- Trusting generative AI answers without checking them against real data.

## Key terms

- **Data warehouse**: a store built for analysing large amounts of structured data with SQL.
- **Lakehouse**: a data lake with warehouse-style queries on top.
- **Streaming**: moving data continuously as events happen.
- **Foundation model**: a large pre-trained model that can be adapted to many tasks.
- **Agent**: an AI application that can plan steps and call tools.
- **Guardrails**: controls that filter what a model accepts and returns.
- **Retrieval-augmented generation**: giving a model relevant data with each question.
