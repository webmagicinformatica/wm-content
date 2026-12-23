# Azure Language in Foundry Tools: language detection, entities and PII

A support team stores every customer email in a database for later analysis. The privacy officer has one rule: no names, phone numbers or addresses may be stored. You could ask a chat model to "remove personal data", but its output wording can change from one run to the next, and you need a result you can check field by field. For jobs like this, Microsoft Foundry offers **Azure Language in Foundry Tools**.

## What Azure Language is

Azure Language is one of the **Foundry Tools** (the services formerly called Azure AI services, and before that Cognitive Services). It provides **purpose-built text analysis**: you send text, and you get back **structured, deterministic results**, such as a language code, a list of entities with categories, the redacted text and a **confidence score** between 0 and 1 for each result. The same input gives the same kind of output every time, which suits automated pipelines and compliance work.

It runs on your **Foundry resource**, so you don't need a separate Language resource to try it in the portal.

## Core capabilities

Microsoft recommends these **core capabilities** for new development:

| Capability | What it returns |
|---|---|
| **Language detection** | the language name, its ISO code (for example `en`) and a confidence score |
| **Named entity recognition (NER)** | entities such as Person, Location, Organization, DateTime and Quantity; prebuilt, or custom NER trained on your own categories |
| **PII detection and redaction** | personal data found in **text**, **conversations** and **documents**, with categories and the redacted text |
| **Text Analytics for health** | medical entities such as conditions, medications and dosages, and the relations between them |

## Legacy capabilities

Several well-known features are now **legacy**: still supported for existing apps, but not recommended for new work:

- sentiment analysis and opinion mining;
- key phrase extraction;
- summarisation (extractive and abstractive);
- entity linking;
- conversational language understanding (CLU) and question answering;
- custom text classification and orchestration workflow.

For these tasks, new apps often use a **generative model** with a good prompt instead. The concepts still matter: sentiment, key phrases and summaries are common text analysis techniques whichever tool performs them.

## Using it in the Foundry portal

1. In your project, open **Build** and select **Services** in the left menu (the name and position can change as the portal evolves).
2. Select **Language**, then a capability such as **Language detection**.
3. Choose a sample in **Input text**, or select the **Edit** icon to type, paste or upload your own text.
4. Select **Detect** and read the results, including the JSON.
5. To switch capability, use the **Type** list, for example **Text PII Redaction**.
6. The **Code** tab shows a Python sample with the endpoint (`https://<resource>.cognitiveservices.azure.com/`) and where the key goes.

## A worked example: PII redaction

Input text:

```text
Customer: Asha Rao Phone: 555-0100
```

Simplified result (scores are illustrative):

```json
{
  "redactedText": "Customer: ******** Phone: ********",
  "entities": [
    {"text": "Asha Rao", "category": "Person", "confidenceScore": 0.99},
    {"text": "555-0100", "category": "PhoneNumber", "confidenceScore": 0.8}
  ]
}
```

Each personal value is replaced with asterisks of the same length, and every entity lists its **text**, **category** and **confidence score** (the full result also gives its offset and length). Your app stores `redactedText` and can send low-confidence entities to a person to check.

Language detection on the same text would return something like `English`, `en` and a confidence near 1.

## Related tools

- **Translator** is a separate Foundry Tool for translating text between languages. Language detection tells you the language; Translator changes it. A common flow detects the language first, translates the text if needed, and then redacts it.
- The **Azure Language MCP server** lets an agent use these capabilities as a tool. In an agent's tools, search for Azure Language in Foundry Tools and connect it with your Foundry resource name.

## Common mistakes

- Expecting a generative model to return the same structured format every time. When you need a consistent language code, confidence score or redacted text, use Azure Language.
- Starting new work on a legacy capability without checking whether a core capability or a model is the better choice.
- Pasting the key into code you share. Keep it in an environment variable or Azure Key Vault, or use Microsoft Entra ID.

## Try it

1. In the Foundry portal, open **Build** > **Services** > **Language** > **Language detection**.
2. Type a sentence in another language, for example `Bonjour, je voudrais réserver une table.`, and select **Detect**. Expect French, `fr`, and a high confidence.
3. Switch the **Type** to **Text PII Redaction**, enter `Customer: Asha Rao Phone: 555-0100` and select **Detect**.
4. Read the redacted text and the categories, then open the **Code** tab.
5. Clean up: nothing to delete; the playground runs on your existing Foundry resource.

## Exam tips

- Azure Language returns **structured, consistent** results with **confidence scores**.
- **Core**: language detection, NER, PII detection and redaction, Text Analytics for health.
- **Legacy**: sentiment and opinion mining, key phrases, summarisation, entity linking, CLU, question answering.
- In the portal it sits under **Build > Services > Language**; the **Code** tab gives a sample.
- **Translator** is a separate Foundry Tool.

## Key terms

- **Azure Language in Foundry Tools**: Microsoft Foundry's purpose-built text analysis service.
- **Core capability**: recommended for new development.
- **Legacy capability**: supported for existing apps, not recommended for new ones.
- **Redacted text**: the input with personal data masked.
- **Confidence score**: a number from 0 to 1 showing how sure the service is.
