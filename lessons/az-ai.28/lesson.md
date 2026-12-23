# Translation in Foundry: Azure Translator and LLM translation flows

An online outdoor shop wants its product pages in German, Japanese and Spanish. There are four thousand pages, a set of product names that must never change, and a brand voice that is friendly and short. You have two ways to translate in Microsoft Foundry: **Azure Translator**, a dedicated translation service in Foundry Tools, and a **language model** with translation instructions. Each is better at different things, and many teams use both.

## Azure Translator

Azure Translator is part of Foundry Tools and runs on your Foundry resource. It offers:

- **Text translation** across more than 100 languages, to several target languages in one request.
- **Language detection**: leave out the source language and the response tells you what it detected.
- **Transliteration**: converting text from one script to another, such as Japanese characters into Latin letters, without translating the meaning.
- **Document translation**: whole files, such as Word documents and PDFs, translated with their **layout and formatting kept**.
- **Custom Translator**: train a custom model with your own translated sentences so it uses your domain's terminology.

A text translation call is a REST request with the target languages in the query string:

```python
import os, requests
from azure.identity import DefaultAzureCredential

token = DefaultAzureCredential().get_token("https://cognitiveservices.azure.com/.default").token
url = os.environ["AI_ENDPOINT"].rstrip("/") + "/translator/text/v3.0/translate"
r = requests.post(url, params={"api-version": "3.0", "to": ["de", "ja"]},
                  headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                  json=[{"text": "Waterproof daypack with a padded laptop sleeve."}])
for t in r.json()[0]["translations"]:
    print(t["to"], t["text"])
```

`AI_ENDPOINT` is your resource's custom-domain endpoint, `https://<resource>.cognitiveservices.azure.com/`, and the call uses a Microsoft Entra token. There is also a global endpoint, `api.cognitive.microsofttranslator.com`, which takes a key and region in headers. Keep any key in Azure Key Vault or an environment variable, never in code. Check the Translator documentation for which authentication your resource supports.

## LLM translation flows

A chat model translates well too, and it follows instructions while it does:

- **Tone and style**: "friendly and short", "formal, for a legal notice", "British English".
- **Glossary terms** in the prompt: "waterproof = wasserdicht; daypack = Tagesrucksack".
- A **do-not-translate list**: product names, brand names, codes, placeholders such as `{customer_name}`.
- **Combined tasks**: translate and summarise, translate and reformat into bullet points, or translate and fill a JSON schema, in one call.

```python
instructions = ("Translate the product description into German. Friendly, short sentences. "
                "Glossary: waterproof = wasserdicht; daypack = Tagesrucksack. "
                "Do not translate: TrailPack 30, {sku}. Output only the translation.")
response = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"], instructions=instructions, input=text)
```

## Choosing between them

| You need | Better fit |
|---|---|
| Thousands of pages, predictable cost and output | Azure Translator |
| Word or PDF files translated with their layout kept | Azure Translator document translation |
| A long list of languages, including less common ones | Azure Translator (check language support) |
| A specific tone or brand voice | LLM flow |
| Translate and summarise or reformat in one step | LLM flow |
| Terminology that must be exact | Either: Custom Translator or dictionaries, or an LLM glossary |

Language support and quality vary by language pair for both options, so test the languages you actually need before you choose.

## Controlling terminology

- **Translator**: a **Custom Translator** model trained on your own parallel sentences learns your terms in context. A dictionary forces specific translations of specific words or phrases. To keep a term untranslated, send the text as HTML (`textType=html`) and wrap the term in `<span class="notranslate">`. Check the current documentation for the dictionary options.
- **LLM**: a **glossary** and a **do-not-translate list** in the instructions. Check the output in code: every protected term should appear unchanged in the translation.

## Quality checks

- **Back-translation spot checks**: translate the output back into the source language and compare meaning. It catches big errors cheaply, though it can miss subtle ones.
- **Human review** for regulated or high-risk content: legal text, medical instructions, safety warnings.
- **Evaluation with a reference set**: a few hundred sentences with trusted human translations. Compare each option against them, and run the set again whenever you change a prompt, a glossary or a custom model.

## Worked example

The description "Waterproof daypack with a padded laptop sleeve. The TrailPack 30 fits under most airline seats." goes through both paths into German. Translator returns an accurate, neutral translation, with "TrailPack 30" wrapped in notranslate markup so it stays unchanged. The LLM flow returns a slightly shorter, friendlier version that uses "Tagesrucksack" from the glossary every time. For the four thousand pages, the shop picks Translator with a custom model for cost and consistency, and uses the LLM flow for the fifty highest-traffic pages, where the brand voice matters most. Both paths are checked against the same reference set.

The same choices come up when you translate speech: a dedicated service for scale and speed, or a model when style and combined tasks matter.

## Try it

1. With your Foundry resource's endpoint in `AI_ENDPOINT` and the Cognitive Services User role on the resource, run the Translator call above on one sentence into two languages.
2. Run the same sentence through a chat deployment with a glossary and a do-not-translate list.
3. Back-translate both results into the source language and compare.
4. Nothing new was created in Azure; delete your scripts if you don't need them.

## Exam tips

- "Translate Word or PDF files and keep the formatting" points to **document translation** in Azure Translator.
- "Show a name in another script without translating it" points to **transliteration**.
- "Use our industry's terms consistently at scale" points to **Custom Translator** or dictionaries; in an LLM flow, a **glossary**.
- "Translate and match a brand voice" or "translate and summarise" points to an **LLM translation flow**.
- "Check translation quality" points to **back-translation**, a **reference set** and **human review** for regulated content.

## Key terms

- **Azure Translator**: the Foundry Tool for text and document translation.
- **Transliteration**: converting text between scripts without changing its meaning.
- **Document translation**: translating whole files while keeping their format.
- **Custom Translator**: training a translation model on your own translated sentences.
- **Back-translation**: translating output back to the source language to check meaning.
