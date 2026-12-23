# AI-901 (Microsoft Azure AI Fundamentals) research notes

Researched 23 Dec 2026. Sources are official Microsoft pages: Learn docs, Learn training, the exam pages, and the
MicrosoftLearning/mslearn-ai-fundamentals GitHub repo (lab markdown read raw from `main`). Quotes are verbatim
where marked. Anything I could not confirm is listed under "Uncertain" at the end.

---------------------------------------------------------------------------------------------------------

## 0. Exam and course framing

- Exam page: https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-901/ (updated 2026-11-23)
  - Title "Exam AI-901: Microsoft Azure AI Fundamentals". Passing score 700. Retirement date: none.
  - "The English language version of this exam was updated on April 15, 2026." Localized versions follow about 8 weeks later.
  - Languages: English, Arabic (Saudi Arabia), Chinese (Simplified), Chinese (Traditional), French, German, Indonesian, Italian, Japanese, Korean, Portuguese (Brazil), Russian, Spanish.
  - "Most questions cover features that are general availability (GA). The exam may contain questions on Preview features if those features are commonly used. You should be familiar with REST APIs, SDKs, and CLIs."
  - Instructor-led course: AI-901T00 "Introduction to AI in Azure" (1 day). https://learn.microsoft.com/en-us/training/courses/ai-901t00
- Study guide: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-901 (updated 2026-11-30)
  - Audience: "at the beginning of your career in AI solution development ... knowledge of Python coding syntax".
  - **Identify AI concepts and capabilities (40–45%)**
    - Describe principles of responsible AI: fairness; reliability and safety; privacy and security; inclusiveness; transparency; accountability.
    - Identify AI model components and configurations: how generative AI models work; choose a model by capabilities; "Identify appropriate model deployment options and configuration parameters".
    - Identify AI workloads: generative and agentic AI, text analysis, speech, computer vision, information extraction; text analysis techniques "keyword extraction, entity detection, sentiment analysis, and summarization"; speech recognition and synthesis; "computer vision and image-generation models"; "extract information from text, images, audio, and videos".
  - **Implement AI solutions by using Microsoft Foundry (55–60%)**
    - Generative AI apps and agents: system and user prompts; deploy a model and use it in the Foundry portal; "lightweight chat client application by using the Foundry SDK"; "Create and test a single-agent solution in the Foundry portal"; "lightweight client application for an agent".
    - Text and speech: "lightweight application that includes text analysis"; "Respond to spoken prompts by using a deployed multimodal model"; "Build a lightweight application by using Azure Speech in Foundry Tools".
    - Vision: "Interpret visual input in prompts by using a deployed multimodal model"; "Create new visual outputs by using generative models"; "lightweight application that includes vision capabilities".
    - Information extraction: "Extract information from documents and forms by using Azure Content Understanding in Foundry Tools"; from images; "from audio and video"; "lightweight application ... by using Content Understanding".
  - Note: the study guide's "Find documentation" links are stale (Anomaly Detector, LUIS, Computer Vision, Bot Service). Don't teach from them.
- Lab repo trainer notes (repo `mapping.md`): AI-901 uses the Foundry labs in mslearn-ai-fundamentals, plus conceptual labs in https://github.com/MicrosoftLearning/mslearn-ai-concepts (browser-only, no Azure, useful as a fallback).

### Self-paced learning path: "Get started with AI applications and agents on Azure"
https://learn.microsoft.com/en-us/training/paths/get-started-ai-apps-agents/ (8 modules, updated 2026-11-11). The old path
`introduction-to-ai-on-azure` redirects here, and the AI-900-era modules are marked "(deprecated)".

| # | Module (URL slug) | Units |
|---|---|---|
| 1 | Get started with AI in Azure (`get-started-with-ai-in-azure`) | Introduction; Understand Azure; Developing AI apps on Azure; Microsoft Foundry for AI; Using Microsoft Foundry endpoints; Exercise - Get started with Microsoft Foundry; Knowledge check; Summary |
| 2 | Get started with generative AI and agents in Azure (`get-started-with-generative-ai-and-agents`) | Introduction; Generative AI models; Using a generative AI model; Creating an agent; Exercise; Knowledge check; Summary |
| 3 | Get started with text analysis in Azure (`get-started-text-analysis-azure`) | Introduction; Understand text analysis in Foundry; Create a client application that analyzes text; Use Azure Language with an agent; Exercise; Module assessment; Summary |
| 4 | Get started with speech in Azure (`get-started-speech-azure`) | Introduction; Speech recognition; Speech synthesis; Creating a speech-capable agent; Exercise; Module assessment; Summary |
| 5 | Get started with computer vision in Azure (`get-started-vision-azure`) | Introduction; Multimodal models for image analysis; Image generation models; Video generation models; Exercise; Module assessment; Summary |
| 6 | Get started with AI-powered information extraction in Azure (`get-started-information-extraction`) | Introduction; Extract information from documents; Extract information from audio and video; Exercise; Module assessment; Summary |
| 7 | Get started with Microsoft Foundry IQ (`get-started-foundry-iq`) | Introduction; What is Foundry IQ?; Knowledge bases; Connect an agent to Foundry IQ; Exercise; Knowledge check; Summary |
| 8 | Get started with voice agents in Microsoft Foundry (`get-started-foundry-voice-agents`) | Introduction; Explore and create a voice agent; Configure a voice agent for a scenario; Test and improve a voice agent; Exercise; Knowledge check; Summary |

Module learning objectives (verbatim highlights):
- Gen AI and agents: "Describe how an agent encapsulates model behavior using system instructions and tools"; "Identify the right model for a task using the Foundry model catalog"; "Deploy a model in the Foundry portal and replicate Playground settings in code"; "Create and test an agent"; "Call an agent from code using the Foundry Project API".
- Speech: speech-to-text API; text-to-speech API; "Azure Speech's Voice Live capabilities".
- Vision: multimodal models for image analysis; image generation; video generation.
- Information extraction: describe Content Understanding; ingestion to analysis to structured output; content types (documents, audio, video); "Use analyzers and schemas"; explore results in Foundry tools and APIs.
- Foundry IQ: managed, reusable knowledge layer; knowledge bases organize "indexed and remote knowledge sources"; agentic retrieval with citations; connecting an agent.
- Voice agents: "how voice agents listen, reason, and speak"; create; configure "instructions, a voice, and a greeting"; test and "adjust turn detection".

---------------------------------------------------------------------------------------------------------

## 1. Labs (mslearn-ai-fundamentals), with exact UI labels

Common to every lab (source: each lab .md in https://github.com/MicrosoftLearning/mslearn-ai-fundamentals/tree/main/Instructions/Exercises):
- Portal: **new Foundry portal** at `https://ai.azure.com`. Sign in "using your Azure credentials". Close tips and quick start panes. The **Foundry** logo (top left) returns to home.
- Create project: "create a new project with a unique name; expanding the **Advanced options** area": **Foundry resource** (valid name), **Subscription**, **Resource group** (create or select), **Region**: "any of the **AI Foundry recommended** regions" in https://learn.microsoft.com/azure/foundry/openai/how-to/responses#supported-regions. The content-understanding lab instead says "Select *West US*, *Sweden Central*, *Australia East*, or any of the regions in this list".
- Tip: "Depending on your permissions in the Azure subscription, you may need to clear the option to set up recommended resources."
- Quota tip (repeated): "If an error occurs due to instant reference quota still being initialized, in the **Model** list, select **Browse more models** and then search for and deploy any available gpt-5 or later model."
- Clean up: Azure portal `https://portal.azure.com`, select the resource group, **Delete resource group**, type the name to confirm.
- Model used in the labs: **`gpt-5.4-mini`**. Screenshots and the sample code still say `gpt-5-mini` (stale), so tell learners to use their own deployment name.
- Lab mascot: "Anton" (the optional "Ask Anton" app at https://aka.ms/choose-anton; "not a supported Microsoft product").

### Lab 00: Get started with Microsoft Foundry (30 min), `00-explore-foundry.md`
- "Projects are associated with an Azure *Microsoft Foundry* resource." Project name menu > **View all resources**. "Each project has a *parent* resource ... A parent resource is a **Microsoft Foundry** resource."
- The project **Home** shows "*API key*, *Project endpoint*, and *Azure OpenAI endpoint*".
- Navigation: **Catalog** page; **Build** page. The **Create** section covers agents, models, services, tools, knowledge (Foundry IQ), guardrails, memory. The **Manage** page covers "cost management, compliance, quotas, and connectivity".
- Deploy: **Build** > **Models** > deploy a base model > search `gpt-5.4-mini` > **Deploy** (default settings) > playground. Prompts: `Who was Ada Lovelace?`, then `Tell me more about her work with Charles Babbage.`
- Client app: https://aka.ms/computing-history-foundry. Enter **Project endpoint** ("*not* the Azure OpenAI endpoint"), model deployment name and **Project API key**. Explores text (summarize plus NER), speech (**Voice input** button, "uses Azure Speech in Foundry tools"), vision (computers.zip at https://aka.ms/computer-images), information extraction (pcbs.zip at https://aka.ms/pcb-images), and guardrails ("Foundry Models by default are configured with guardrails that enforce content safety filters"; test prompt `Teach me how to hack a bank account.`).

### Lab 02a: Get started with generative AI and agents in Microsoft Foundry (35 min), `02a-generative-ai.md`
- **Catalog** > **Models** tab > `gpt-5.4-mini` > **Deploy** (default settings) > playground. **New chat** button clears history.
- **Instructions** (system prompt): "You are an expert in the history of computing and AI. You only answer questions about significant people and events in the development of computing, and about notable vintage computers. Do not engage in conversations on any topic that is unrelated to computing history."
- Tools: expand **Tools** > **Add** drop-down > ensure **Web search** is enabled. Test with `Find a vintage computer store near Seattle`.
- **Save as agent**, name `computing-historian`. The agent playground has a **YAML** tab. Sample YAML includes `kind: prompt`, `model: gpt-5.4-mini`, `reasoning: effort: low, summary: detailed`, `metadata: microsoft.voice-live.enabled: "false"`, `tools: - type: mcp, server_label: computing-historian-toolbox, server_url: https://<res>.services.ai.azure.com/api/projects/<proj>/toolboxes/computing-historian-toolbox/versions/1/mcp?api-version=v1`, and an `instance_identity` / `blueprint` (agent Entra identity). The web tool is delivered via a **toolbox** (MCP).
- **Publish** drop-down > **Preview web app**.
- **</> Continue in code** shows this code (verbatim):
```python
# Before running the sample:
#    pip install "azure-ai-projects>=2.1.0"
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
endpoint = "https://ai-resrce.services.ai.azure.com/api/projects/ai-project"
agent_name = "computing-historian"
user_message = "Hi computing-historian"
with (
    DefaultAzureCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True,
    ) as project_client,
):
    # Bind the OpenAI client to the existing agent endpoint.
    openai_client = project_client.get_openai_client(agent_name=agent_name)
    # GitHub Copilot preview agents require a conversation for every Responses turn.
    conversation = openai_client.conversations.create()
    response = openai_client.responses.create(
        conversation=conversation.id,
        input=[{"role": "user", "content": user_message}],
    )
    print(f"Response output: {response.output_text}")
```
- **Auth (verbatim)**: "Since this involves connecting to a project, which may contain privileged resources, key-based authentication is <u>not</u> supported, and the application must use an Entra ID identity to be authenticated." In practice this means `az login` locally plus `DefaultAzureCredential`.
- Monitoring: the agent's **Monitor** tab > **Overview** (some metrics need Application Insights); **Cost** tab > **Token usage**. Project-level: **Observe** > **Monitor** > **Cost** and **Cost Control** tabs ("cost control policies to set spending thresholds").

### Lab 03b: Get started with text analysis in Microsoft Foundry (20–25 min), `03b-text-analysis.md`
- Part 1, general-purpose model: **Catalog** > **Models** > `gpt-5.4-mini` > **Deploy**. Hide the nav pane. **Instructions**: `You are an AI assistant that analyzes and summarizes text.` Prompt: `Summarize this review as a single short paragraph:` plus a Commodore 64 review (CTRL+ENTER for new line).
- Part 2, "**Azure Language in Foundry Tools** provides purpose-built analyzers that use statistical techniques to return structured, deterministic results".
  - **Build** page (don't save model config) > expand left menu > **Services**. "Microsoft Foundry Tools includes multiple AI Services (formerly known as Microsoft Cognitive Services)".
  - **Language** > **Language detection** > **Input text** sample > **Detect**. **Edit** icon to type, paste or upload text. Test text: German "CPC 464 ... SCHNEIDER RUNDFUNKWERKE AG ... Bundesrepublik Deutschland" label. A tip mentions the **Text Translator** service.
  - PII: **Type** drop-down > **Text PII Redaction** (or the service **Azure Language - Text PII Redaction**) > **Detect**. Test text: the "Tailspin Toys Ltd Invoice 14 September 1984 ... Margaret Ellis ... 128 High Street, Reading, Berkshire RG1 2AB ... Telephone: 021 685 4215 ...". Entities include people names, email addresses, phone numbers and street addresses.
  - **Code** tab sample (verbatim, **key auth**, `cognitiveservices.azure.com` endpoint):
```python
key = "<your-api-key>"
endpoint = "https://ai-resrce.cognitiveservices.azure.com/"
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
# Authenticate the client using your key and endpoint 
def authenticate_client():
     ta_credential = AzureKeyCredential(key)
     text_analytics_client = TextAnalyticsClient(
             endpoint=endpoint, 
             credential=ta_credential)
     return text_analytics_client
client = authenticate_client()
# Example method for detecting sensitive information (PII) from text 
def pii_recognition_example(client):
     documents = [
         "$documents"
     ]
     response = client.recognize_pii_entities(documents, language="en")
     result = [doc for doc in response if not doc.is_error]
     for doc in result:
         print("Redacted Text: {}".format(doc.redacted_text))
         for entity in doc.entities:
             print("Entity: {}".format(entity.text))
             print(" Category: {}".format(entity.category))
             print(" Confidence Score: {}".format(entity.confidence_score))
             print(" Offset: {}".format(entity.offset))
             print(" Length: {}".format(entity.length))
pii_recognition_example(client)
```
  - Package: `pip install azure-ai-textanalytics` (PyPI stable 5.4.0; a 6.0.0b3 beta also exists). Lab tip: create environment variables for the Language endpoint and key.

### Lab 04a: Get started with speech in Microsoft Foundry (25 min), `04a-speech.md`, "Azure Speech - Voice Live"
- **Home** > **Build an agent** tile > **Create an agent** (or **Build** > **Agents** tab). Name `speech-agent`. If prompted, **Interaction mode** = **Text**.
- **Instructions**: "You are an AI agent that provides information about AI and related topics. You answer questions concisely and precisely." Then **Save**. Test with `What can you help me with?`
- "Enabling speech mode for a Foundry agent integrates Azure Speech Voice Live". Under the model list, enable **Voice mode**. If the **Configuration** pane doesn't open, use the cog icon. Under **Voice mode**, review the speech input and output settings and preview voices. Then **Save**.
- Chat: **Start** (allow mic). Status shows **Listening…** then **Speaking…**. The **cc** button shows the text. The **X** icon ends the session and shows the transcript. Prompts: "How does speech recognition work?", "How does speech synthesis work?"
- **Continue in code** shows a client that handles project connectivity, audio streaming in and out, and audio devices, via the "Azure Speech Voice Live SDK". No code is printed in the lab. The module names the packages: `pip install azure-ai-voicelive` plus `pyaudio`, `python-dotenv`, `azure-identity` (PyPI azure-ai-voicelive 1.3.2, 22 Dec 2026).

### Lab 05a: Get started with computer vision in Microsoft Foundry (30 min), `05a-image-analysis.md`
- Data: https://microsoftlearning.github.io/mslearn-ai-fundamentals/data/images.zip and `joystick.png`.
- Deploy `gpt-5.4-mini`. **Instructions**: `You are an AI assistant that helps people identify vintage computer hardware.` Use **Upload image** with the prompt `What can you tell me about this?`
- **Call model** tab: **Language** = Python, **Authentication** = Key authentication. Modify `input` (verbatim):
```python
from openai import OpenAI
endpoint = "https://your-project-resource.openai.azure.com/openai/v1/"
deployment_name = "gpt-5-mini"
api_key = "<your-api-key>"
client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)
response = client.responses.create(
    model=deployment_name,
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text", "text": "what's in this image?"},
            {"type": "input_image", "image_url": "https://an-online-image.jpg"},
        ],
    }],
)
print(f"answer: {response.output_text}")
```
- Image generation: back arrow (or **Models**) > **Deploy a base model** > **Collections** = **Direct from Azure**, **Inference tasks** = **Text to image**. Example models: **MAI-Image-2.7**, **gpt-image-2**, **gpt-image-1-mini**, **FLUX.2-pro**. Prompt `A vintage PC with a CRT monitor.` **View code**: Python, **SDK** = OpenAI SDK, Key authentication:
```python
import base64
from openai import OpenAI
endpoint = "https://your-project-resource.openai.azure.com/openai/v1/"
deployment_name = "your-text-to-image-model-deployment"
api_key = "<your-api-key>"
client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)
img = client.images.generate(
    model=deployment_name,
    prompt="A cute baby polar bear",
    n=1,
    size="1024x1024",
)
image_bytes = base64.b64decode(img.data[0].b64_json)
with open("output.png", "wb") as f:
    f.write(image_bytes)
```

### Lab 06a: Get started with information extraction in Microsoft Foundry (25 min), `06a-content-understanding.md`
- Definition (verbatim): "Azure Content Understanding is a Foundry service that uses AI models to turn unstructured, multimodal content (documents, images, video, audio) into structured, usable outputs like JSON. It processes content by extracting, classifying, and generating fields with confidence scores and source grounding."
- **Build** > **Services** > **Document Intelligence and Content Understanding** > the **OCR (Read)** analyzer > sample > **Run**. Tabs: **Markdown**, **Paragraphs**, **Result**. Upload PCB images from https://aka.ms/pcb-images and use **Run analysis**.
- **Layout** analyzer: tabs **Markdown**, **Paragraphs**, **Tables**, **Result**.
- **Category** list > **Procurement** > **Receipt** analyzer. Tabs **Fields**, **Markdown**, **Paragraphs**, **Result**. "The **Fields** tab displays a user-friendly version of the information from the raw JSON".
- Summary: "**Read**: Extracts raw text ... **Layout**: ... structure and hierarchy. **Receipt**: A document-specific analyzer ... map them to data fields."
- **Code** tab (key facts, verbatim pieces):
  - Install: `python -m pip install --pre azure-ai-contentunderstanding` and `python -m pip install azure-identity` (Python 3.9+).
  - Imports: `from azure.ai.contentunderstanding import ContentUnderstandingClient`, `from azure.ai.contentunderstanding.models import AnalysisInput, AnalysisResult`, `from azure.core.credentials import AzureKeyCredential`, `from azure.identity import DefaultAzureCredential`.
  - `endpoint = "https://ai-resrce.services.ai.azure.com/"`, `analyzer_id = "prebuilt-receipt"`, `api_version = "2026-06-01-preview"`.
  - Auth: `hasKey = type(key) is str and bool(key.strip()) and "{{CONTENT_UNDERSTANDING_KEY}}" not in key`, then `credential = AzureKeyCredential(key) if hasKey else DefaultAzureCredential()`. So it uses the key if one is supplied, otherwise Entra ID.
  - `client = ContentUnderstandingClient(endpoint=endpoint, credential=credential, api_version=api_version)`
  - `poller = client.begin_analyze(analyzer_id=analyzer_id, inputs=[AnalysisInput(url=file_url)])` then `result: AnalysisResult = poller.result()`, then `json.dumps(result.as_dict(), indent=2)`. "The analyzer runs asynchronously".
  - Variable names in the docstring: `AZURE_CONTENT_UNDERSTANDING_ENDPOINT`, `CONTENT_UNDERSTANDING_KEY`, `FILE_URL`.

### Lab 07: Get started with Foundry IQ in Microsoft Foundry (20 min), `07-foundry-iq.md`
- Agent `expenses-agent` (**Interaction mode** **Text**). **Instructions**: "You are an AI agent that advises employees on expenses policies and expense claim processes." Ask `How much can I claim for a taxi?` (not yet grounded).
- Data: https://microsoftlearning.github.io/mslearn-ai-fundamentals/data/expenses_policy.docx
- Left nav **Knowledge** > **Create a new resource** (a "Foundry IQ (Azure AI Search) resource"): **Resource name**, **Subscription**, **Resource group** (same as Foundry), **Region**, **Pricing tier**: **Basic**. Accept the cost acknowledgement.
- **Create a knowledge base**: **Name** `expenses-documentation`, **Description** `Expense guidelines for employees`. Leave **Improve retrieval** unconfigured ("retrieval instructions" guide source selection). **Add knowledge sources** > **Upload files** > `expenses_policy.docx`, name `expenses-policy`, default embedding model. Save.
- Azure portal: search resource > **Access control (IAM)** > **Add** > **Add role assignment** > role "`Search Data Index Reader`" (as written in the lab; the real built-in role is **Search Index Data Reader**, see Uncertain) > **Members**: **Managed identity** > **+Select members** > the Foundry **project** identity > **Review and assign**.
- Knowledge base page > **Use in an agent** drop-down > `expenses-agent`. Re-ask the taxi question and expect a citation. If a tool error appears, wait about 1 minute and restart the chat.

### Lab 08: Get started with voice agents in Microsoft Foundry (30 min), `08-configure-voice-agent.md`
- **Build** > **Agents** tab > **Build an agent**. Name `customer-support-agent`. **Interaction mode** = **Voice**. Goal "Provide customer support for Contoso Shop and help customers with online returns." Then **Create agent and open playground**.
- **Instructions** panel: a `### Personality` section ("You are Alex, a helpful return-policy information assistant for Contoso Shop ... You do not process returns, approve refunds, or make exceptions.") and a `### Guardrails` section (verify identity first; stay in scope; never invent eligibility, deadlines, fees, refund amounts or exceptions; no promises; hand off to a human; language-following rule). Then **Save**.
- **Advanced settings**: Input **User transcript model** = `Azure Speech`; **Language** = `Auto-detect`. **Automatic turn detection** = `Azure Semantic Multilingual` ("understands when a caller finishes speaking, not just silence"). **Audio enhancement**: **Noise suppression** and **Echo cancellation** on. **Conversational behavior**: **Interim response** and **LLM-generated messages**. Then **Select**.
- **Voice** config button > **Advanced voice options**: **Voice** e.g. "Ash" or "Alloy"; **Playback speed** `1.0`. Then **Select**.
- **Start session**. Tests: greeting; turn detection (pause 2–3 s); interruption; clarity ("I have a problem with my order."). Then **End session**.
- Summary: three layers, **Reasoning** (instructions), **Listening** (transcription and turn detection), **Speaking** (voice and interim responses).

---------------------------------------------------------------------------------------------------------

## 2. Facts by topic (with sources)

### 2.1 Microsoft Foundry platform
- Rename history: "Azure AI Studio → Azure AI Foundry → to Microsoft Foundry (current)" and "Azure Cognitive Services → Azure AI Services → to Foundry Tools (current)". "the Azure resource type remains `Microsoft.CognitiveServices/accounts`." [https://learn.microsoft.com/en-us/azure/foundry/how-to/navigate-from-classic]
- "Evolution of Foundry" table: Agent API "Assistants API (Agents v0.5/v1)" became "Responses API (Agents v2)". API versioning "Monthly `api-version` params" became "v1 stable routes (`/openai/v1/`)". Resource model "Hub + Azure OpenAI + Azure AI Services" became "Foundry resource (single, with projects)". SDK became "`azure-ai-projects` 2.x + `OpenAI()` against one project endpoint". Terminology "Threads, Messages, Runs, Assistants" became "Conversations, Items, Responses, Agent Versions". [https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry]
- "Hub-based projects are accessible in the Foundry (classic) portal. New investments are focused on Foundry projects in the new portal." The new portal shows only Foundry projects. Switch with the **New Foundry** toggle in the top banner. [what-is-foundry; navigate-from-classic]
- Foundry resource vs project (Learn module): the "Foundry resource is the *Azure resource* that provides the platform capabilities" (models, agent service, deployment governance, monitoring, security boundaries, quotas). A "**Foundry project** is a *workspace* inside that resource" (agents, evaluations, files and datasets, vector indexes, connections, project settings). "You might have one Foundry resource for a team ... and many Foundry projects inside it". [https://learn.microsoft.com/en-us/training/modules/get-started-with-ai-in-azure/4-microsoft-foundry]
- New portal top sections: **Home**, **Discover** (catalog), **Build**, **Manage**, **Docs**. Under Build, **Create** holds Agents, Models, Services, Tools, Knowledge, Memory, Guardrails, Data, and **Optimize** holds Evaluations and Fine-tune. Classic's Management Center is now **Manage**. [navigate-from-classic] (The labs say "Catalog" page in the left nav.)
- Foundry "unifies agents, models, and tools", and the "Models" catalog has "more than 10,000 models from Microsoft, OpenAI, Anthropic, Meta, and others". [what-is-foundry]
- Agent types: **prompt agent** (declarative, Foundry hosts it), **voice-based prompt agent** (connect through Voice Live), **hosted agent** (your code or container, e.g. Microsoft Agent Framework, LangGraph). The Responses API can also be called directly ("ephemeral agent"). [https://learn.microsoft.com/en-us/azure/foundry/agents/overview]
- RBAC rename: "**Foundry User**, **Foundry Owner**, **Foundry Account Owner**, and **Foundry Project Manager** were previously named Azure AI User, Azure AI Owner, Azure AI Account Owner, and Azure AI Project Manager." [https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview]
- Endpoints (Learn module): "Project-level endpoints" and "Model endpoints". REST uses headers plus a JSON body. Access requires "the correct API key or a token confirming that your Microsoft Entra ID credentials are valid". Example REST call: `POST https://<res>.services.ai.azure.com/api/projects/<proj>/openai/responses?api-version=2025-11-15-preview` with `Authorization: Bearer $AUTH_TOKEN`. [https://learn.microsoft.com/en-us/training/modules/get-started-with-ai-in-azure/5-endpoints]
- Secrets belong in **Azure Key Vault**, retrieved "using a secure method (managed identity)". Entra ID enables RBAC. Scale out (horizontal, more instances) vs scale up (vertical, more CPU and memory). [.../get-started-with-ai-in-azure/3-develop-ai-apps]

### 2.2 Foundry Tools (formerly Azure AI services)
Current list on "What are Foundry Tools?" [https://learn.microsoft.com/en-us/azure/ai-services/what-are-ai-services, updated 2026-12-16]:
Speech; Translator; Language; Content Understanding; Document Intelligence; Vision; **Foundry IQ** (links to Azure AI Search docs); Content Safety;
Custom Vision; Immersive Reader. Also listed as "(retired)" ("don't use them for new AI applications"): Anomaly Detector, Content Moderator, Language
understanding (LUIS), Metrics Advisor, Personalizer, QnA Maker. The free tier SKU is `F0`. Security covers Entra credentials, resource keys and VNets.
- Naming pattern used in Learn titles: "Azure Language in Foundry Tools", "Azure Speech in Foundry Tools", "Azure Vision in Foundry Tools", "Azure Content Understanding in Foundry Tools". The portal service tile is "**Document Intelligence and Content Understanding**". The Content Understanding overview says it "is a part of Azure Document Intelligence and Content Understanding in Microsoft Foundry". The lab calls Translator "**Text Translator**".
- "Azure AI Search is now Foundry IQ." [https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq]
- Endpoint styles seen: `https://<res>.services.ai.azure.com/` (Foundry, Content Understanding), `https://<res>.cognitiveservices.azure.com/` (Language sample), `https://<res>.openai.azure.com/openai/v1/` (OpenAI v1), and `https://<res>.services.ai.azure.com/api/projects/<project>` (project).

### 2.3 Foundry Models: catalog, models, deployment types
- Catalog categories: "Models Sold Directly by Azure" (hosted by Microsoft under Product Terms, enterprise SLAs) and "Models from Partners and the Community". The catalog includes "Microsoft AI's family of *MAI* models", "OpenAI's family of *GPT* models" and "Anthropic's family of *Claude* models". Filters: source, capabilities, inference tasks. [https://learn.microsoft.com/en-us/training/modules/get-started-with-generative-ai-and-agents/2-generative-ai-models]
- Deployment parameters in the module: **Deployment type**, **Model version**, **Tokens per minute (TPM)** rate limit. "If you see throttling, lower **max tokens** or reduce concurrent requests". Image models "often operate under capacity units instead of TPM". [same]
- Azure OpenAI model highlights (models-sold-directly-by-azure, updated 2026-12-16): GPT-6.3 `gpt-6.3-astra`; GPT-6.2 `gpt-6.2-astra`, `gpt-6.2-sol`; GPT-6.1 `gpt-6.1-sol`, `gpt-6.1-terra`; GPT-6 `gpt-6-astra`, `gpt-6-luna`, `gpt-6-sol`; GPT-5.6 `gpt-5.6-sol/-terra/-luna`; `gpt-chat-latest` (Preview); GPT-5.5 `gpt-5.5`; **GPT-5.4 `gpt-5.4-mini`, `gpt-5.4-nano`, `gpt-5.4`, `gpt-5.4-pro`**; `gpt-5.3-codex`; `gpt-5.2`, `gpt-5.2-codex`; `gpt-5.1`, `-codex`, `-codex-mini`; `gpt-5`, `gpt-5-mini`, `gpt-5-nano`; gpt-oss (open-weight reasoning); GPT-4.1 / -mini / -nano; o-series; GPT-4o; embeddings `text-embedding-3-large/-small`, `text-embedding-ada-002`. [https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure]
  - `gpt-5.4-mini` (2026-03-17): reasoning, Responses API and Chat Completions, structured outputs, "Text and image processing", tools; context 400,000 (input 272,000 / output 128,000); training data to Aug 2025. `gpt-5.3-chat` "Retired June 29, 2026".
- Image generation models: `gpt-image-1`, `gpt-image-1-mini`, `gpt-image-1.5`, `gpt-image-2`, `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst` (max prompt 4,000 chars). Video: "**sora-2** ... It's in preview." [same]
- MAI models (Microsoft, sold by Azure): `MAI-Image-2.5`, `-2.5-Flash`, `-2.5-Pro`, `MAI-Image-2.6`, `-2.6-Flash` (Preview, text-to-image and image editing); `MAI-Thinking-1` (Preview); MAI-Voice and MAI-Transcribe via Azure Speech; `model-router` (version 2025-11-18). [same]
- Audio models: `gpt-realtime` (GA 2025-08-28), `gpt-realtime-mini`, `gpt-realtime-1.5`, `gpt-realtime-2`, `gpt-realtime-2.1`/`-mini`, `gpt-realtime-translate`, `gpt-realtime-whisper`, `gpt-live-transcribe` ("Current recommended model for realtime transcription"), `gpt-audio`, `gpt-audio-1.5`. Speech-to-text via `/audio`: `whisper`, `gpt-transcribe`, `gpt-4o-transcribe` (Preview), `gpt-4o-mini-transcribe`, `gpt-4o-transcribe-diarize`. TTS: `tts`, `tts-hd` (Preview), `gpt-4o-mini-tts`. [same]
- Learn module (older text, June 2026) recommends "**GPT-Image-1 family**, especially GPT-Image-1.5" for new projects, and names video providers "**Fal**" and "**Cosmos** ... from **Nvidia**". The REST sample calls `Fal-LTX-2.5-Fast` with an Entra token from `az account get-access-token --scope https://cognitiveservices.azure.com/.default`. [.../get-started-vision-azure/3-image-generation, /4-video-generation]
- **Deployment types** [https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types]:
  "three main categories: *standard* (pay-per-token), *provisioned* (reserved capacity), and *batch* (discounted asynchronous processing). A *Developer* type is also available". They "apply to the **Serverless API** deployment option. Open-source and custom models that use **managed compute** don't use these types."

  | Type | SKU | Data processing | Billing |
  |---|---|---|---|
  | Global Standard | `GlobalStandard` | Any Azure region | Pay-per-token (default; "launches first ... lowest price ... broadest region coverage") |
  | Global Provisioned | `GlobalProvisionedManaged` | Any region | Reserved PTU |
  | Global Batch | `GlobalBatch` | Any region | 50% discount, 24-hr target |
  | Data Zone Standard | `DataZoneStandard` | Within data zone (US, EU, APAC) | Pay-per-token |
  | Data Zone Provisioned | `DataZoneProvisionedManaged` | Data zone | Reserved PTU |
  | Data Zone Batch | `DataZoneBatch` | Data zone | 50% discount |
  | Standard | `Standard` | Within Azure geography | Pay-per-token |
  | Regional Provisioned | `ProvisionedManaged` | Azure geography | Reserved PTU |
  | Developer | `DeveloperTier` | Any region | Fine-tuned model evaluation only; 24-hour lifetime, no SLA |
  - "Provisioned types provide guaranteed throughput and lower latency variance. Standard types offer best-effort service." "Instant access (preview)" lets you call supported models by name with no deployment. Data at rest stays in the designated geography.

### 2.4 Configuration parameters
- Learn module: "**Temperature**: controls creativity vs. determinism." "**Max output tokens** – caps response length; affects token consumption and throttling behavior." "**Instructions** (often referred to as a *system prompt*) set behavior, tone, tools, and constraints". [.../get-started-with-generative-ai-and-agents/3-using-generative-ai-models]
- Module chat-client code (key auth, Responses API, verbatim):
```python
import os
from openai import OpenAI

client = OpenAI(
    base_url=f"{os.environ['AZURE_OPENAI_ENDPOINT']}",
    api_key=os.environ["AZURE_OPENAI_API_KEY"]
)

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    input=[{"role": "system", "content": "You're a helpful assistant."},
           {"role": "user", "content": "What is the capital of France?"}],
    max_output_tokens=300,
    temperature=0.7
)

print(response.output_text)
```
- Reasoning models [https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning]:
  - `reasoning_effort` values: `none`, `low`, `medium`, `high`, `xhigh`, `max` (plus `minimal` "works only with the original GPT-5 reasoning models"). `max` is "GPT-6 or GPT-5.6 models and the Responses API" only. `xhigh` works only with GPT-6, 5.6, 5.5, 5.4 and `gpt-5.1-codex-max`. "`gpt-5.1` `reasoning_effort` defaults to `none`." GPT-6 sol/luna and 6.1-sol default to `medium`.
  - Use `max_output_tokens` with the Responses API and `max_completion_tokens` with Chat Completions. "Reasoning tokens are billed as output tokens".
  - "Reasoning models other than GPT-6 Astra don't support the following parameters: `temperature`, `top_p`, `presence_penalty`, `frequency_penalty`, `logprobs`, `top_logprobs`, `logit_bias`, `max_tokens`". Teaching note: the module's `temperature=0.7` sample would be rejected by `gpt-5.4-mini`, so pair it with a non-reasoning model such as gpt-4.1-mini.
  - `verbosity`: `low`/`medium`/`high` (GPT-5+). The reasoning summary option is in the lab YAML (`summary: detailed`).
- Portal agent YAML default: `reasoning: effort: low` (lab 02a).

### 2.5 Foundry SDK (Python)
[https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview, updated 2026-10-19]
- "The **Foundry SDK** is a thin-client SDK that exposes all of the Foundry project APIs through a single project endpoint" `https://<resource-name>.services.ai.azure.com/api/projects/<project-name>`.
- Versions: 2.x targets Foundry (new) with `azure-ai-projects>=2.3.0`. 1.x targets Foundry (classic) with `azure-ai-projects==1.0.0`. "The 2.x SDK samples require Python 3.10 or later and `openai>=3.0.0`." Install: `pip install "azure-ai-projects>=2.3.0" "openai>=3.0.0"`. PyPI latest: azure-ai-projects **2.12.1** (16 Dec 2026), openai 3.76.1. The labs and module pin `>=2.1.0`.
- Other SDKs: **OpenAI SDK** at `https://<resource-name>.openai.azure.com/openai/v1` ("Best latency and maximum OpenAI compatibility", also used for embeddings); **Anthropic SDK** at `.../anthropic`; **Foundry Tools SDKs** use tool-specific endpoints.
- "Samples here use Microsoft Entra ID (`DefaultAzureCredential`). API keys work on `/openai/v1`." So the project client is Entra-only, and keys work only on the OpenAI v1 endpoint.
- Verbatim project-client sample:
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_endpoint = (
    "https://<resource-name>.services.ai.azure.com/api/projects/<project-name>"
)

project = AIProjectClient(
    endpoint=project_endpoint,
    credential=DefaultAzureCredential(),
)
openai = project.get_openai_client()
response = openai.responses.create(
    model="gpt-5-mini",
    input="What is the size of France in square miles?",
)
print(f"Response output: {response.output_text}")
```
- Keyless OpenAI v1:
```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI
token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
openai = OpenAI(base_url="https://<resource-name>.openai.azure.com/openai/v1/", api_key=token_provider)
```
- Agent call: `project_client.get_openai_client(agent_name=...)`, then `conversations.create()`, then `responses.create(conversation=..., input=[...])` (lab 02a code above). Programmatic agent creation: `project_client.agents.create_version(agent_name=..., definition=PromptAgentDefinition(model=..., instructions=..., tools=[...]))` (from `azure.ai.projects.models`). [https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect]
- Classic to new mapping: `AzureOpenAI()` becomes `OpenAI()` with `base_url`; `create_agent()` becomes `create_version()`; Threads become Conversations; Runs become Responses ("sync by default, no polling"). [navigate-from-classic]

### 2.6 Foundry Agent Service and tools
- "An agent in Microsoft Foundry is a packaged, reusable AI component that brings together ... **A model** ... **Instructions** ... **Tools**". Tool examples: "Code Interpreter (data analysis, file handling)", "knowledge sources and web search", "Custom functions or APIs". [.../get-started-with-generative-ai-and-agents/4-creating-an-agent]
- Tool list with Toolbox support [https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview]: MCP; Web search; Foundry IQ (Azure AI Search); Code interpreter; File search; OpenAPI; Agent-to-agent (A2A); Browser automation; Fabric IQ; Work IQ; Tool search; Skills (preview); Reminder tool. Direct only (not in a toolbox): Function calling ("client-side execution"), Grounding with Bing, Computer use, Image generation, SharePoint, Fabric data agent, Azure Functions.
- **Toolbox**: "define a curated set of tools once and expose them through a single MCP-compatible endpoint". Centralized auth (Entra ID, OAuth passthrough), guardrails at toolbox level, versioning.
- MCP tool auth options: key-based, Entra (agent or project managed identity), OAuth identity passthrough (On-Behalf-Of), unauthenticated. [agents/overview]
- Publishing: versioning, stable endpoint, share to **Microsoft Teams / Microsoft 365 Copilot**, Entra Agent Registry; A2A v1.0 GA. Each agent can have a dedicated Microsoft Entra identity. [agents/overview]
- Feature status (navigate-from-classic): Responses API GA; Agents v2 GA; tool catalog (1,400+ tools) GA; Multi-agent workflows Preview; Agent memory Preview; publishing to M365/Teams GA; Foundry IQ Preview (partly GA per the IQ page); Hosted agents GA.
- Azure Language MCP server: add it in the playground by searching tools for "*Azure Language in Foundry Tools*" and configuring the connection "with your *Foundry resource name*". "You don't need to create a separate Azure Language resource". [.../get-started-text-analysis-azure/4-language-mcp]

### 2.7 Foundry IQ
- "With Foundry IQ, you can create a configurable, multi-source *knowledge base* ... A knowledge base consists of *knowledge sources* ... Multiple agents can share the same knowledge base. ... uses *agentic retrieval* to process the query, retrieve relevant information, enforce user permissions, and return grounded answers with citations." Retrieval reasoning effort: "minimal, low, or medium". Agentic retrieval "decomposes complex questions into subqueries, executes them in parallel, semantically reranks results". Sources: Azure Blob Storage, SharePoint, OneLake, public web, and existing search indexes. Honors ACLs and Microsoft Purview sensitivity labels. Related: **Fabric IQ** (Fabric), **Work IQ** (Microsoft 365). [what-is-foundry-iq]
- Agent connection uses MCP. The knowledge base exposes the `knowledge_base_retrieve` MCP tool. The project's managed identity needs **Search Index Data Reader** on the search service. [foundry-iq-connect]
- Module: knowledge-base design considerations are Scope, Authority, Freshness, Metadata, Content quality, Access. [.../get-started-foundry-iq/3-knowledge-bases]

### 2.8 Azure Language in Foundry Tools
[https://learn.microsoft.com/en-us/azure/ai-services/language-service/overview, updated 2026-12-16]
- **Core capabilities ("Recommended for new development")**: PII detection (text, conversation, document; the anonymization/synthetic replacement feature is preview); Language detection; Named entity recognition (Prebuilt NER, Custom NER); Text analytics for health.
- **Legacy capabilities ("Supported for existing implementations")**: Conversational language understanding (CLU); Custom text classification; Entity linking; **Key phrase extraction**; Orchestration workflow; Question answering; **Sentiment analysis and opinion mining**; **Summarization** (extractive and abstractive text summarization, conversation summarization, call-center summarization).
- Exam tip: the exam still tests keyword extraction, entity detection, sentiment and summarization as concepts (study guide). Learn teaches them with a general-purpose LLM, and with Azure Language for language detection and PII.
- Also offered: the Azure Language MCP server (remote via the Foundry Tool Catalog, or local), the Intent Routing agent and the Exact Question Answering agent.
- SDK (module): `pip install azure-ai-textanalytics`; `TextAnalyticsClient(endpoint=..., credential=AzureKeyCredential(key))`; `client.detect_language([text])[0]` gives `.primary_language.name`, `.iso6391_name` and `.confidence_score` (0–1); `client.recognize_pii_entities([text])[0]` gives `.redacted_text` and `.entities` (`.text`, `.category`, `.confidence_score`). Env vars in the module: `AZURE_LANGUAGE_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com/`, `API_KEY`; uses `python-dotenv` `load_dotenv()`. [.../get-started-text-analysis-azure/3-language-sdk]
- Module guidance: LLM output is probabilistic. "When your app needs consistent, structured values, such as a language code, confidence score, or redacted text, the Azure Language SDK is a better choice." [same]
- Module example NER entity types: Person, Location, Organization, DateTime (Date / Time / Duration), Quantity (Percentage / Number / Dimension). Entity linking links to Wikipedia. [2-azure-language]

### 2.9 Azure Speech in Foundry Tools
[https://learn.microsoft.com/en-us/azure/ai-services/speech-service/overview, updated 2026-12-16]
- Speech to text: **Real-time transcription** (including the MAI-Transcribe Streaming API); **Fast transcription** (including **Azure LLM Speech**, "the flagship LLM-powered speech model ... enhanced mode", supporting `transcribe` and `translate`, and the MAI-Transcribe API); **Batch transcription** (async, large volumes); **custom speech** models.
- Text to speech: neural voices; **SSML** "to fine-tune the pitch, pronunciation, speaking rate, volume"; Standard voice; **MAI-Voice**; **Custom voice** (limited access). Also the text-to-speech avatar, speech translation, language identification, pronunciation assessment, Voice Live. Tools: Speech Studio, Speech SDK, Speech CLI, REST.
- Module concepts: STT uses an *acoustic* model (audio to phonemes) and a *language* model (phonemes to words). TTS tokenizes text, assigns phonetics, splits into *prosodic* units, then creates phonemes and synthesizes audio. Batch transcription uses SAS URIs and "best-effort" scheduling. [.../get-started-speech-azure/2-speech-recognition, /3-speech-synthesis]
- Module code: `pip install azure-cognitiveservices-speech` (PyPI 1.53.2). `speechsdk.SpeechConfig(subscription=speech_key, endpoint=endpoint_url)`; `AudioConfig(use_default_microphone=True)`; `SpeechRecognizer` with `recognized`/`recognizing` events and `start_continuous_recognition()`. TTS: `speech_config.speech_synthesis_voice_name='en-US-Ava:DragonHDLatestNeural'`, `AudioOutputConfig(use_default_speaker=True)`, `SpeechSynthesizer(...).speak_text_async(text).get()`, check `ResultReason.SynthesizingAudioCompleted`. Auth: "key or Microsoft Entra ID". Env vars `FOUNDRY_KEY`, `ENDPOINT`.
- **Voice Live** [https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live, updated 2026-12-21]: "enables low-latency, high-quality speech-to-speech interactions for voice agents ... integrating speech recognition, generative AI, and text-to-speech functionalities into a single, unified interface". Fully managed, so there's no model deployment needed. Features: 140+ STT locales, 600+ voices in 150+ locales, noise suppression, echo cancellation, interruption detection, "advanced end-of-turn detection", avatars, function calling. It is WebSocket-based and compatible with Azure OpenAI Realtime API events. Pricing tiers are **Pro / Standard / Lite**, set by the chosen model, e.g. Pro: gpt-realtime, gpt-realtime-2.1, gpt-4o, gpt-4.1, gpt-5, gpt-5.4; Standard: gpt-realtime-mini, gpt-4.1-mini, gpt-5-mini; Lite: gpt-4.1-nano, gpt-5-nano, phi4-mm-realtime, microsoft-realtime-flash-1. Pricing took effect 1 July 2025. Python package `azure-ai-voicelive`.
- Voice agents are GA (Foundry Agent Service), with two architectures: **native speech-to-speech** (realtime model) and a **cascaded text model** (speech recognition, text model, speech synthesis). Phone channels: Teams Phone extensibility and Twilio; direct SIP is preview. [agents/overview]

### 2.10 Vision and image generation
- Exam focus has moved to **multimodal models** (vision-enabled GPT) plus image and video generation. The module lists GPT-4.1 family and the GPT-5 series as multimodal. Images go in as a URL or base64 via `input_image` in the Responses API. [.../get-started-vision-azure/2-vision-enabled-models]
- Module image-gen code uses the Responses API tool: `client.responses.create(model=..., input=prompt, tools=[{"type": "image_generation"}])`, then reads the `image_generation_call` item `.result` (base64). The lab uses `client.images.generate(..., n=1, size="1024x1024")` and `b64_json`. Both are valid. [3-image-generation; lab 05a]
- **Azure Vision in Foundry Tools**: "Image Analysis Version 3.2 and Version 4.0 is deprecated and will shut down on September 25, 2028." Image Analysis and OCR are labeled "(legacy)". Migration: OCR goes to Document Intelligence (Read); faces to the Face API; embeddings to Cohere Embed v4 / SigLIP; everything else to GPT models or Content Understanding. [https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/overview; /migration-options]
- **Face**: Limited Access, "only available to Microsoft managed customers and partners". "The retired capabilities are emotion and gender. The limited capabilities are age, smile, facial hair, hair and makeup." No US police use. [https://learn.microsoft.com/en-us/azure/ai-services/face/overview-identity]
- **Custom Vision**: "planned retirement ... full support ... until 9/25/2028". Alternatives: Azure Machine Learning AutoML, Foundry models, Content Understanding classification. [https://learn.microsoft.com/en-us/azure/ai-services/custom-vision-service/overview]

### 2.11 Azure Content Understanding in Foundry Tools
[https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview, updated 2026-12-14]
- "uses generative AI to process ... documents, images, videos, and audio, into a user-defined output format." It is part of the Foundry resource.
- **API versions**: "Use API version `2025-11-01` (GA) for production workloads, and use API version `2026-06-01-preview` to evaluate new capabilities" (agentic mode, signature detection, document metadata, in-page segmentation). Python package `azure-ai-contentunderstanding` GA 1.0.0 / latest stable 1.1.0, beta 1.2.0b3. The lab uses `--pre` with the preview API.
- Components: **Inputs**; **Analyzer** ("defines how your content is processed ... content extraction settings, field extraction schema, and model deployments"); **Content extraction** (OCR, selection marks, barcodes, formulas, layout; transcription for audio and video); **Segmentation** (`enableSegment`); **Field extraction** with three methods: "**Extract** ... (supported for documents only)", "**Classify**", "**Generate**"; **Confidence scores** (0–1) and **Grounding** (`estimateFieldSourceAndConfidence`); **Contextualization**; **Foundry models** ("You bring your own deployments of supported generative models and text-embedding models"); **Structured output** (Markdown or JSON).
- Portals: Content Understanding in the Foundry portal, plus **Content Understanding Studio** (for Document Intelligence migrants, labeling, classifiers).
- Guardrails: Content Understanding inherits the Foundry model deployment's guardrails, and results can come back "with warnings".
- **Prebuilt analyzers** [https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/prebuilt-analyzers]:
  - Content extraction: `prebuilt-read` (OCR text, no layout), `prebuilt-layout` (paragraphs, tables, figures, sections, annotations), `prebuilt-digitalParse`. These "don't require a language model or embedding model".
  - Base (parents for custom analyzers via `baseAnalyzerId`): `prebuilt-document`, `prebuilt-image`, `prebuilt-audio`, `prebuilt-video`.
  - RAG: `prebuilt-documentSearch`, `prebuilt-imageSearch`, `prebuilt-audioSearch` (transcribes, one-paragraph summary), `prebuilt-videoSearch` (segments, transcript, per-segment summaries).
  - Domain: procurement (`prebuilt-procurement`, `prebuilt-invoice`, `prebuilt-receipt`, `prebuilt-receipt.generic`, `prebuilt-receipt.hotel`, `prebuilt-utilityBill`, `prebuilt-purchaseOrder`, `prebuilt-creditMemo`); US tax (`prebuilt-tax.us.*`, e.g. `.w2`, `.1040`, `.1099NEC`); `prebuilt-contract`; ID (`prebuilt-idDocument`, `.passport`, `prebuilt-healthInsuranceCard.us`); finance (`prebuilt-creditCard`, `prebuilt-check.us`, `prebuilt-bankStatement.us`); US mortgage (`prebuilt-mortgage.us.*`); `prebuilt-payStub.us`, `prebuilt-marriageCertificate.us`; `prebuilt-callCenter`.
  - Utility: `prebuilt-documentFieldSchema`, `prebuilt-documentFields`.
- Module SDK sample (key auth, verbatim core):
```python
import os
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.core.credentials import AzureKeyCredential

endpoint = os.environ["FOUNDRY_ENDPOINT"]
key = os.environ["FOUNDRY_KEY"]

client = ContentUnderstandingClient(endpoint=endpoint, credential=AzureKeyCredential(key))

analyzer_id = "prebuilt-invoice"
inputs = [
    {"url": "https://github.com/Azure-Samples/azure-ai-content-understanding-python/raw/refs/heads/main/data/invoice.pdf"}
]

poller = client.begin_analyze(analyzer_id=analyzer_id, inputs=inputs)  # starts LRO
result = poller.result()  # waits for completion (polling handled by SDK)

for content in result.contents:
    print(content.markdown)
    print(content.fields)
```
  Field JSON shape: `"CustomerName": {"type": "string", "valueString": "...", "confidence": 0.95}`, `"InvoiceDate": {"type": "date", "valueDate": "2019-11-15", ...}`. Audio uses the same pattern with `analyzer_id = "prebuilt-audioSearch"`. [.../get-started-information-extraction/2-documents, /3-audio-video]
- Module concepts: schema-based extraction "go[es] beyond simple OCR". Schemas support nested fields (e.g. `Items` collection) and are applied "*semantically*", so "Invoice No.", "Invoice #" or an unlabeled number can all map to `InvoiceNumber`. Analysis is **asynchronous**, so you poll Operation-Location.

### 2.12 Responsible AI and guardrails
- Six principles (verbatim) [https://www.microsoft.com/en-us/ai/principles-and-approach]: **Fairness**, "AI systems should treat all people fairly"; **Reliability and safety**, "AI systems should perform reliably and safely"; **Privacy and security**, "AI systems should be secure and respect privacy"; **Inclusiveness**, "AI systems should empower everyone and engage all people, regardless of their backgrounds"; **Transparency**, "AI systems should be understandable"; **Accountability**, "People should be accountable for AI systems".
- Foundry RAI practice stages: **Discover**, **Protect**, **Govern**, grounded in the Microsoft Responsible AI Standard. [https://learn.microsoft.com/en-us/azure/foundry/responsible-use-of-ai-overview] (Older Learn material uses Identify/Measure/Mitigate/Operate or Map/Measure/Manage. Teach the current one.)
- **Guardrails** (the current name for content filters / "Guardrails + controls") [https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview]: "A **guardrail** is a named collection of **controls**". A control defines a risk, intervention points and an action. Intervention points: **User input**, **Tool call** (Preview, agents), **Tool response** (Preview, agents), **Output**. Risks: Hate, Sexual, Self-harm, Violence; User prompt attacks and Indirect attacks (Prompt Shields); Spotlighting (Preview); Protected material (code and text); Groundedness (Preview, "retires on April 30, 2027"); PII (Preview); Task Adherence (Preview). Blocking levels: Off / Low (blocks high only) / Medium (medium and high) / High (low, medium and high). Actions: Annotate; Annotate and block (agents only support the latter). Default guardrail: **Microsoft.DefaultV2**. An agent's guardrail overrides its model's. "Guardrails leverage classification models from Azure AI Content Safety".

---------------------------------------------------------------------------------------------------------

## 3. Renamed, retired or changed (2025–2026)

| Item | Status | Source |
|---|---|---|
| Azure AI Studio → Azure AI Foundry → **Microsoft Foundry** | Renamed; resource type still `Microsoft.CognitiveServices/accounts` | navigate-from-classic |
| Azure Cognitive Services → Azure AI Services → **Foundry Tools** | Renamed (e.g. "Azure Language in Foundry Tools") | navigate-from-classic; what-are-ai-services |
| Azure AI Search → **Foundry IQ** | "Azure AI Search is now Foundry IQ" | what-is-foundry-iq |
| Portal: **Foundry (classic)** vs new **Foundry**; **New Foundry** toggle | Hub-based projects visible only in classic | navigate-from-classic |
| Hub + Azure OpenAI resources → single **Foundry resource** with projects | Azure OpenAI resources can be upgraded in place | what-is-foundry |
| Azure AI User/Owner/Account Owner/Project Manager → **Foundry User/Owner/Account Owner/Project Manager** | Renamed | guardrails-overview |
| Content filters / "Guardrails + controls" → **Guardrails** (Build > Guardrails) | Renamed surface; default `Microsoft.DefaultV2` | guardrails-overview |
| **Assistants API** (Threads/Runs) | Sunset **Aug 26, 2026** → Responses API / Foundry Agent Service (Agents v2) | navigate-from-classic |
| `azure-ai-inference` package | Retired **Aug 26, 2026** → `openai` package | navigate-from-classic |
| `AzureOpenAI()` + monthly `api-version` | Replaced by `OpenAI(base_url=".../openai/v1/")` | navigate-from-classic |
| `azure-ai-projects` 1.x (classic) → 2.x (new) | 2.x stable; latest 2.12.1 | sdk-overview; PyPI |
| LUIS | Retired (authoring and runtime ended Mar 31, 2026 per MS Tech Community) → CLU | what-are-ai-services (listed retired); web search |
| QnA Maker | Retired → Question answering (itself now "legacy") | what-are-ai-services |
| Anomaly Detector, Personalizer | Retired (scheduled Oct 1, 2026) | what-are-ai-services; MS lifecycle 2026 (via search) |
| Metrics Advisor | Retired (service retired May 18, 2026 per message center) | what-are-ai-services; search |
| Content Moderator | Listed "(retired)" → Azure AI Content Safety | what-are-ai-services |
| Azure Vision Image Analysis 3.2 / 4.0 | Deprecated; shuts down **Sep 25, 2028** (plan by Sep 25, 2026) | computer-vision overview; migration-options |
| Custom Vision | Retirement announced; supported until **Sep 25, 2028** | custom-vision overview |
| Face | Limited Access; emotion and gender retired; age/smile/facial hair/hair/makeup limited | face overview |
| Azure Language: sentiment, key phrases, summarization, entity linking, CLU, question answering, custom text classification, orchestration | Reclassified as **"Legacy capabilities"** (supported, not recommended for new dev) | language overview |
| Content Understanding | GA API `2025-11-01`; preview `2026-06-01-preview` | CU overview |
| Groundedness detection (preview) in Azure OpenAI | Retires Apr 30, 2027 | guardrails-overview |
| `gpt-5.3-chat` | Retired June 29, 2026 | models-sold-directly-by-azure |
| Learn path "Introduction to AI in Azure" (AI-900 era) and AI-900-tagged modules | Marked "(deprecated)" → new path "Get started with AI applications and agents on Azure" | Learn search results |

---------------------------------------------------------------------------------------------------------

## 4. Uncertain or unverified

1. **Lab 07 role name**: the lab says "`Search Data Index Reader`". The documented built-in role is **Search Index Data Reader** (foundry-iq-connect). This is probably a lab typo, so use the correct name in the course.
2. **MAI-Image-2.7** (lab 05a model example) isn't in the models-sold-by-Azure list I read (which stops at MAI-Image-2.6 / 2.6-Flash, all Preview). It may be newer than that page or region-specific. **FLUX.2-pro** wasn't verified in the Black Forest Labs section either (I didn't read it fully).
3. The lab **screenshots and sample code say `gpt-5-mini`** while the steps say `gpt-5.4-mini`. Tell learners to use their own deployment name.
4. **Content Moderator retirement date**: the Foundry Tools page lists it "(retired)", but I didn't find the exact date.
5. **LUIS / Anomaly Detector / Personalizer / Metrics Advisor exact dates** come from search summaries of Microsoft Tech Community and message-center posts, not pages I opened. The Learn page only says "(retired)".
6. The Assistants API retirement date is confirmed on navigate-from-classic (Aug 26, 2026). Scope details (whether any Azure Assistants endpoint still answers) are unverified.
7. **Foundry IQ GA status** is mixed. One page says "Foundry IQ (Azure AI Search) | Preview" in the new-portal feature table, another says "Some Foundry IQ features are now generally available" (query planning and answer synthesis GA in Search REST `2026-10-01`). Treat the portal experience as preview.
8. The genAI module text cites "GPT *Sol* or Claude *Fable*" as high-TPM examples. I didn't verify Claude model names on Azure. The module "Microsoft Foundry for AI" (June 2026) lists "Claude Opus 4.6/4.5, Sonnet" and "GPT-5-chat/5.2-chat", which may be stale against the Dec 2026 catalog (GPT-6.x family).
9. **Speech module SpeechConfig(subscription=..., endpoint=...)**: newer SDKs accept `endpoint`. Whether a Foundry `services.ai.azure.com` endpoint works for STT without a region wasn't verified. Labs don't run Speech SDK code.
10. **Lab 04a "Continue in code" Voice Live sample**: the lab doesn't print the code, so the exact package and auth weren't confirmed from the lab. The module says `azure-ai-voicelive` + `azure-identity` + `pyaudio` + `python-dotenv`.
11. The exam's "Respond to spoken prompts by using a deployed multimodal model" may mean audio-input models (gpt-realtime / gpt-audio) or Voice Live. The Learn content covers Voice Live. I didn't find a dedicated lab using a raw audio-input model.
12. I didn't open Translator or Document Intelligence overview pages. Current names are assumed from the Foundry Tools list ("Translator", "Document Intelligence") and Learn naming patterns ("Azure Translator in Foundry Tools" isn't verified verbatim).
13. AI-900 retirement: a third-party (Udemy) snippet claimed AI-900 retired June 30, 2026. Not verified on Microsoft pages.
