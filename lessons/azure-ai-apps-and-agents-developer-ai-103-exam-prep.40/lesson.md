# Custom analyzers for agents and RAG: Markdown and structured outputs

The bike shop signs service contracts with corporate customers: twenty pages of terms, a price table and a signature page. Two things need to happen with each contract. The support assistant should be able to answer "what's the response time for a fleet repair under the Northwind contract?", and the billing system needs the customer name, the monthly fee and the renewal date. Both come from the same file, but they need different shapes. A Content Understanding analyzer gives you both from one call.

## Two outputs, two jobs

| Output | Looks like | Use it for |
|---|---|---|
| **Markdown** | Headings, paragraphs, tables (HTML by default; Markdown if you set the table format), figure descriptions, page markers | Reasoning and retrieval: RAG chunks, context for a model |
| **JSON fields** | `customer_name`, `monthly_fee`, `renewal_date` with values and confidence | Automation: databases, workflows, agent tool results |

Markdown keeps the document's structure in a form models read well, so a chunk about response times still sits under its heading and next to its table. Fields are what your code acts on: no parsing, just values with types.

## Defining the analyzer

You can define an analyzer in the Foundry portal (or Content Understanding Studio), or as JSON with the REST API or SDK. The parts are the same:

- **Base analyzer**: `prebuilt-document` for documents (`prebuilt-image`, `prebuilt-audio` and `prebuilt-video` for other media).
- **Config**: content extraction options such as OCR and layout, **figure description** so diagrams become text, **segmentation** for mixed files, and `estimateFieldSourceAndConfidence` for confidence and grounding.
- **Field schema**: the fields, each with a type, a method (extract, classify or generate) and a description.
- **Models**: which of your model deployments it uses, or the resource's defaults.

Analyzer IDs are up to 64 letters, digits, dots, underscores and hyphens, such as `contractTerms` or `contractTerms.v2`.

## Calling it from Python

The `azure-ai-contentunderstanding` package wraps the asynchronous REST operation in a poller:

```python
import os
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.identity import DefaultAzureCredential

client = ContentUnderstandingClient(endpoint=os.environ["AI_ENDPOINT"], credential=DefaultAzureCredential())

poller = client.begin_analyze(analyzer_id="contractTerms",
                              inputs=[AnalysisInput(url="https://example.com/contracts/northwind.pdf")])
result = poller.result()                      # waits until the analysis succeeds

content = result.contents[0]
markdown = content.markdown                   # for RAG and reasoning
fields = {name: f.value for name, f in content.fields.items()}   # for automation
print(fields)
```

Install it with `pip install azure-ai-contentunderstanding azure-identity`. The identity needs **Cognitive Services User** on the Foundry resource. Behind the poller is the same REST pattern you can call directly: `POST .../contentunderstanding/analyzers/{id}:analyze?api-version=2025-11-01`, a `202` with an `Operation-Location` header, and polling until the status is `Succeeded`.

## Markdown into RAG

Chunk the Markdown by headings, keep tables whole, and store each chunk with the contract name, section and page so the assistant can cite "Northwind contract, Response times, page 6". Figure descriptions mean a chart of service levels is searchable as text. Push the chunks into your index, or point a knowledge base at the stored Markdown.

## Fields as agent tool output

An agent shouldn't parse a PDF itself. Give it a **function tool** that calls the analyzer and returns only the fields:

```python
import json
# client and AnalysisInput as in the script above

def get_invoice_fields(invoice_url: str) -> str:
    """Return vendor, total and due date from a supplier invoice."""
    content = client.begin_analyze(analyzer_id="bikeInvoice",
                                   inputs=[AnalysisInput(url=invoice_url)]).result().contents[0]
    keep = ("vendor_name", "invoice_total", "due_date")
    return json.dumps({k: str(content.fields[k].value) for k in keep if k in content.fields})
```

The agent sees a small, typed result instead of pages of text, so its answer is cheaper, faster and grounded in extracted values. You can also give an agent Content Understanding directly, so it can analyse a file the user provides: check the current Foundry agent tools documentation for the options available to your agent type.

## Test, improve and version

- **Test** the analyzer on a set of real sample files, including bad scans and unusual layouts, and compare the fields with values you checked by hand.
- **Improve** it: sharpen field descriptions first; then add **labelled examples** (sample files with correct values marked) so the analyzer learns your layouts.
- **Version** it: create a new analyzer, such as `contractTerms.v2`, test it side by side, then switch your code to the new ID. Keep the old one until you're sure.

## Worked example

The Northwind contract goes to `contractTerms`. The Markdown becomes 14 chunks in the support index, each with section and page. The fields `customer_name: "Northwind Traders"`, `monthly_fee: 1200` and `renewal_date: 2027-03-31` go to billing, with confidence above the threshold. Later, a supplier invoice arrives in a chat; the support agent calls `get_invoice_fields` and replies with the vendor, total and due date.

## Try it

1. Do this during the Content Understanding lab, after you build `bikeInvoice` and before its clean-up step: with `AI_ENDPOINT` set as in that lab, install `azure-ai-contentunderstanding`.
2. Run the first script above with `analyzer_id="bikeInvoice"` and the lab's sample invoice URL; print the Markdown and the fields.
3. Wrap the call in `get_invoice_fields` and test it on its own.
4. Nothing new was created in Azure; the lab's clean-up step then removes the analyzer with the resource group.

## Exam tips

- "Clean, structured text for an agent or RAG index" points to the analyzer's **Markdown** output.
- "Values for a database or workflow" points to **fields** in the JSON result.
- "Call an analyzer from Python" means `ContentUnderstandingClient.begin_analyze` and **polling** for the result.
- "Agent needs invoice values from a file" points to a tool that returns **fields**, not the whole document.
- "Improve accuracy on your own layouts" points to better descriptions and **labelled examples**.

## Key terms

- **Analyzer**: a Content Understanding configuration: base analyzer, config, field schema and models.
- **Markdown output**: the document's content with structure kept, for models and retrieval.
- **Field**: a typed value extracted, classified or generated from the content.
- **Poller**: an SDK object that waits for a long-running operation to finish.
- **Labelled example**: a sample file with correct field values marked, used to improve an analyzer.
