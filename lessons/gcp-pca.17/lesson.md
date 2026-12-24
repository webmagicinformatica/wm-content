# AI in business workflows: Gemini Enterprise agents, Gemini Notebook and models from Model Garden

A retailer wants two things from AI. Staff should find answers across policies, product data and tickets without hunting through ten systems. And the online store should write product descriptions and answer shoppers' questions. The first need is about people using AI at work; the second is about AI inside your own application. An architect designs both, and picks the right product and model for each.

## AI for staff: Gemini Enterprise

**Gemini Enterprise** brings search, assistants and agents to employees, grounded in company data.

- **Connectors** link company data (for example, Google Drive, Microsoft SharePoint, Jira, Salesforce, and data in Google Cloud) so answers respect each user's access rights.
- **Prebuilt agents** handle common work such as research and summarising; **custom agents** are built for your own processes, with no-code tools or with code on Agent Platform.
- **Governance:** admins control which data sources, agents and models are available, and activity can be audited.

## Research grounded in sources: Gemini Notebook

**Gemini Notebook** (the exam guide calls it NotebookLM, its earlier name) answers questions and writes summaries **grounded only in the sources you upload**, with citations back to them. It's ideal for a team that must work from a fixed set of documents: contracts, regulations, research papers or a case-study pack.

## AI in your own app: Model Garden

**Model Garden** is a catalogue of models on **Gemini Enterprise Agent Platform** (formerly Vertex AI):

- **First-party models:** Gemini for text, code and multimodal input, Imagen for images, Veo for video.
- **Partner models**, such as Anthropic's Claude, available as managed APIs.
- **Open models**, such as Gemma and Llama, that you can **deploy to your own endpoint** or, for some, call as a managed API.

## Choosing a model

| Factor | Ask |
|---|---|
| Quality | Is it good enough on our own test set? |
| Latency | Does a shopper wait? Use a smaller, faster model where you can. |
| Cost | Price per token or per hour of an endpoint, at expected volume |
| Context length | How much text or how many files per request? |
| Data residency | Is the model available in the regions we need? |
| Tuning | Do we need to tune it on our data, or is prompting and grounding enough? |

## Integrating a model

- Call it through the **Agent Platform APIs** with client libraries, using a service account.
- **Grounding** connects answers to trusted data: **Agent Search** (formerly Vertex AI Search) over your documents or catalogue, or Google Search.
- **Function calling** lets the model ask your code to run an action, such as checking stock or an order.
- **Human-in-the-loop review:** for content that customers see, such as product descriptions, route drafts to a person before publishing.
- **Explainability and audit:** log prompts, sources and outputs so you can explain a decision later.

## Prebuilt AI APIs or a foundation model

**Prebuilt APIs** do one task well with no prompting: **Vision** (labels, text, safe-search), **Speech-to-Text** and **Text-to-Speech**, **Translation**, **Natural Language**, **Video Intelligence**, and conversation products for contact centres. Choose them when the task is standard and you want predictable output. Choose a **foundation model** when the task needs reasoning, generation or flexible instructions.

## Worked example: a retailer

- Staff: Gemini Enterprise with connectors to the product catalogue and support tickets; a custom agent drafts replies to suppliers.
- Store: Gemini through Agent Platform writes product descriptions, grounded in catalogue data with Agent Search; a merchandiser approves each one before it goes live.
- Photos: the Vision API flags unsafe images on upload.

## Try it

1. Open **Model Garden** in the console and filter by **Google**, **partner** and **open** models.
2. Open a Gemini model card and note its regions, context length and pricing link.
3. Send one prompt from the model's **try it** panel, or run `gcloud services enable aiplatform.googleapis.com` first if the API is off. Nothing needs cleaning up.

## Exam tips

- Staff searching company data with access controls: Gemini Enterprise with connectors.
- Answers only from a set of uploaded documents: Gemini Notebook.
- A specific open model under your control: deploy it from Model Garden to an endpoint.
- Generated content that customers see: add human review.
- Standard tasks such as OCR or translation: a prebuilt API.

## Key terms

- **Grounding:** tying a model's answer to trusted sources.
- **Function calling:** a model asking your code to run an action.
- **Foundation model:** a large model that handles many tasks from instructions.
- **Connector:** a link from Gemini Enterprise to a data source.
