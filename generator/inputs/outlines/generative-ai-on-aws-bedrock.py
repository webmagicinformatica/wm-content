"""The planned outline of Generative AI on AWS: Amazon Bedrock in Practice (wm-lms BLUEPRINT, CB16-02).

Planned in a Claude session from the current AWS documentation (read 23 Dec 2026); the lessons, scripts, quizzes and
labs are written in the session too (owner, 22 Dec: no API key), in the generator's formats. Run once to write
courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/generative-ai-on-aws-bedrock.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "generative-ai-on-aws-bedrock"

CONSOLE = "your own AWS account, in the AWS console in your browser (Region us-east-1)"
SHELL = "your own AWS account: the AWS console and AWS CloudShell in your browser (Region us-east-1)"


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers,
            "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def R(ref, title):
    """A shared library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video, whose renderer job names no course (checked 23 Dec: course_title is "")."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=SHELL, ui="60%", env="console"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: Amazon Bedrock today",
    "lessons": [
        L("Amazon Bedrock in 2026: what it is, what changed and how this course works", 6,
          "Describe what Amazon Bedrock offers today, name the big changes of 2025 and 2026, and know how the course and its labs are organised.",
          ["Amazon Bedrock is AWS's managed service for building generative AI applications and agents: many foundation models behind one set of APIs, plus managed building blocks (Knowledge Bases, Guardrails, evaluations, model customisation) and Amazon Bedrock AgentCore for running agents",
           "what changed recently, so older tutorials don't mislead you: serverless models are enabled by default (the old Model access page was retired in late 2025; Anthropic models still ask for a one-time use-case form); a redesigned console with a Workbench (December 2026); OpenAI-compatible and Anthropic Messages APIs alongside Converse; Bedrock API keys; Managed Knowledge Bases; and Amazon Bedrock Agents became 'Bedrock Agents Classic', closed to new accounts since 30 July 2026, with AgentCore as the place for new agents",
           "the course project: a help-desk assistant for a fictional outdoor-gear shop, Ridgeway Gear, built step by step: prompts, code, a knowledge base, an agent, guardrails, evaluation and production controls",
           "how the labs work: your own AWS account, Region us-east-1, the console and AWS CloudShell; low-cost Amazon Nova models; every lab states its cost and ends with clean-up",
           "features, model line-ups and prices change every month: the course teaches patterns and points to the current documentation and pricing pages"],
          "a map of Bedrock with models in the middle, building blocks around it and AgentCore beside it, then a timeline strip of the 2025-2026 changes and the Ridgeway Gear assistant growing section by section.",
          analogy="Bedrock is a well-stocked workshop: the tools (models) are on the wall, the workbenches (Knowledge Bases, Guardrails, AgentCore) are set up, and you bring the project."),
        R("aws-ai.04", "Amazon Bedrock: foundation models as a managed service"),
        R("aws-ai.05", "The AWS generative AI stack: SageMaker JumpStart, Amazon Quick, Kiro, Strands Agents and AgentCore"),
        L("Your AWS account for Bedrock labs: Region, budget, IAM and model access", 6,
          "Prepare an AWS account for the Bedrock labs safely: protected root user, a budget alert, an admin identity for daily work, one Region and working model access.",
          ["protect the root user with MFA and do daily work as an IAM Identity Center user or IAM user with admin rights for the labs (never with root access keys)",
           "AWS Budgets: a small monthly cost budget with email alerts at 50%, 80% and 100%; an alert is a warning, not a spending cap",
           "one Region for every lab: US East (N. Virginia), us-east-1, which has the widest model choice; some models are reached there through cross-Region inference profiles (us. or global. IDs)",
           "model access today: Amazon Nova models work straight away; Anthropic Claude models need a one-time first-time-use form; some third-party models need an AWS Marketplace subscription, which the console offers on first use",
           "AWS CloudShell: a browser terminal already signed in as you, with the AWS CLI, Python and boto3; files in your home folder persist between sessions",
           "the AWS Free Tier for new accounts changed in 2025 (credits and a free plan): check the Free Tier page rather than assuming a free allowance; the labs cost cents if you clean up"],
          "the console path from the account menu to MFA, then Billing and Cost Management > Budgets, then the Region picker, then the Bedrock model catalog and the CloudShell icon.",
          analogy="A budget alert is a smoke alarm, not a sprinkler: it tells you about the fire, you still have to put it out."),
    ],
    "labs": [
        LAB("Lab: Prepare your account and send your first prompt in the Bedrock Workbench", 4, 15,
            ["Turn on MFA for the root user, then sign in as an admin user (IAM Identity Center or IAM) for the rest of the course.",
             "In Billing and Cost Management, create a monthly cost budget of US$10 with email alerts at 50%, 80% and 100% of actual spend.",
             "Switch the console Region to US East (N. Virginia) us-east-1, open Amazon Bedrock, find Nova 2 Lite in the model catalog and read its model card (model ID, inference profile IDs, features).",
             "Open the Workbench (or playground), choose Nova 2 Lite and ask a Ridgeway Gear question: note the answer, input and output tokens and latency.",
             "Open AWS CloudShell from the console and run `aws sts get-caller-identity` and `aws bedrock list-foundation-models --by-provider amazon --query 'modelSummaries[].modelId'` to confirm the CLI can see Bedrock."],
            "The root user has MFA, the budget has three alerts, the Workbench answered with token counts, and CloudShell listed Amazon model IDs.",
            "Nothing to delete: keep the budget, MFA and CloudShell for the rest of the course; a few test prompts cost a fraction of a cent.",
            ui="85%"),
    ],
    "quiz": {"focus": [
        "What Amazon Bedrock provides compared with hosting a model yourself",
        "Which Bedrock building block fits a scenario (Knowledge Bases, Guardrails, evaluations, customisation, AgentCore)",
        "What happened to Bedrock Agents in 2026 and where new agents are built",
        "How model access works today (enabled by default, Anthropic first-time-use form, Marketplace subscriptions)",
        "Why the labs use one Region and what a us. or global. model ID means",
        "Why a budget alert is not a spending cap",
        "Why daily work uses an admin user instead of the root user",
        "What AWS CloudShell gives you for the labs",
        "Where to find a model's IDs, features and Regions (the model card)",
        "Which layer of the AWS generative AI stack a team needs (applications, building tools, infrastructure)",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Models and inference",
    "lessons": [
        R("core-ai.03", "Tokens and context windows"),
        R("core-ai.12", "Choosing a model: quality, speed and cost"),
        L("The Bedrock model catalog: providers, model cards and model lifecycle", 6,
          "Use the model catalog and model cards to shortlist models for a task, and plan for model lifecycle changes.",
          ["the catalog: 100+ models from Amazon (Amazon Nova, the open-weight Amazon Ergo-1.0, Titan embeddings), Anthropic, OpenAI, Meta, Mistral AI, DeepSeek, Qwen, Cohere and others; filter by provider, modality and capability",
           "a model card tells you: input and output modalities, context window, max output tokens, which APIs and endpoints it supports, Bedrock features it supports (for example Knowledge Bases, Guardrails, prompt caching, batch), service tiers, model IDs and Regions",
           "feature support differs by model: always check the card before you design around a feature (for example Nova 2 Lite supports reasoning and a 1M-token context but is not listed for Knowledge Bases generation)",
           "Amazon Nova in the labs: Nova Micro (text only, fastest, cheapest), Nova Lite (multimodal), Nova 2 Lite (multimodal with optional reasoning); embeddings with Titan Text Embeddings V2 or Nova Multimodal Embeddings",
           "model lifecycle: Active, Legacy (a notice period, usually six months and 45 days for some models, shown on the model card, with an announced end-of-life date) and end of life; keep model IDs in configuration, watch lifecycle notices and test the replacement early",
           "Bedrock Marketplace models run on endpoints you deploy and pay for by instance hour, unlike serverless models"],
          "a model card on screen with its sections highlighted one by one, then a lifecycle timeline Active > Legacy > End of life with a 'switch the config, rerun your tests' arrow."),
        L("Inference options: in-Region, geographic and global cross-Region inference", 6,
          "Choose between in-Region calls and geographic or global cross-Region inference profiles, and explain the data-residency trade-off.",
          ["in-Region inference: the request is processed in the Region you call; the plain model ID (for example amazon.nova-micro-v1:0)",
           "cross-Region inference with system-defined inference profiles: a geographic profile (us., eu., apac., jp. and others) routes within that geography; a global profile (global.) routes to any supported commercial Region for the most capacity",
           "why it matters: higher throughput and fewer throttles at peak, and some models are offered only through profiles (Nova 2 Lite in us-east-1 is called as us.amazon.nova-2-lite-v1:0 or global.amazon.nova-2-lite-v1:0)",
           "data residency: data at rest stays in your source Region; with a profile, processing can happen in the destination Regions listed on the model card; pick geographic profiles when processing must stay in a geography, in-Region when it must stay in one Region",
           "IAM for profiles: allow bedrock:InvokeModel on the inference profile and on the model in each destination Region; logs and CloudTrail stay in the source Region",
           "application inference profiles: profiles you create to tag and track the cost of one application (more in the cost section)"],
          "a world map with a request leaving us-east-1: in-Region stays put, the us. profile fans out to three US Regions, the global. profile fans out worldwide, with a 'where is my data processed' callout."),
        L("Inference parameters: temperature, top-p, max tokens, stop sequences and reasoning", 5,
          "Set inference parameters deliberately for a task and explain how each one changes the output and the cost.",
          ["temperature and top-p control randomness: low for extraction, classification and support answers; higher for brainstorming; change one at a time",
           "max tokens caps the length of the answer (and the cost of output); a response cut off by the cap ends with stopReason max_tokens",
           "stop sequences end the output early at a marker you choose",
           "reasoning (extended thinking) on supported models such as Nova 2 Lite: off by default, turned on with a reasoning setting and an effort level; it improves hard multi-step answers and costs more output tokens and time",
           "in the Converse API these go in inferenceConfig (maxTokens, temperature, topP, stopSequences); model-specific options go in additionalModelRequestFields",
           "measure, don't guess: compare settings on the same prompts and keep the winners in configuration"],
          "three sliders (temperature, top-p, max tokens) changing the same answer live, then a reasoning toggle showing more output tokens and a better answer to a multi-step question."),
    ],
    "labs": [
        LAB("Lab: Compare Nova models and inference settings in the Workbench", 5, 15,
            ["In the Bedrock Workbench in us-east-1, run the same Ridgeway Gear customer email through Nova Micro and Nova 2 Lite side by side (compare mode if offered, or two runs): summarise it and draft a reply.",
             "For each run note the input and output tokens and the latency, and judge which answer is good enough.",
             "Rerun the reply with temperature 0.1 and 0.9 and compare; then set max tokens to 50 and see the answer cut off.",
             "With Nova 2 Lite, ask a three-step refund-calculation question with reasoning off and then on (if the Workbench offers the reasoning setting), and compare answer quality and tokens.",
             "Write a three-line model choice note: which model and settings you would use for summaries, replies and calculations, and why."],
            "You have a note with tokens, latency and your model and parameter choice for three tasks.",
            "Nothing to delete: Workbench runs keep no resources; these runs cost well under one US cent.",
            where=CONSOLE, ui="95%"),
    ],
    "quiz": {"focus": [
        "How tokens drive both cost and what fits in the context window",
        "Choosing a model for a task by quality, speed and cost",
        "What a model card tells you and why to check it before designing",
        "What a model entering Legacy means for an application",
        "The difference between in-Region, geographic and global cross-Region inference",
        "Which option to choose when processing must stay in one geography",
        "IAM permissions needed to call through an inference profile",
        "Which temperature suits extraction versus brainstorming",
        "What happens when max tokens is too low",
        "When turning on reasoning is worth its extra cost",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Calling Bedrock from code",
    "lessons": [
        L("Endpoints and APIs: bedrock-runtime, Converse, InvokeModel and the OpenAI-compatible APIs", 7,
          "Pick the right Bedrock endpoint and API for an application, and explain what each one is for.",
          ["control plane (bedrock: list models, create guardrails, knowledge bases, jobs) versus data plane (bedrock-runtime: inference); Knowledge Bases queries use bedrock-agent-runtime, and AgentCore has its own bedrock-agentcore clients",
           "bedrock-runtime is the recommended inference endpoint: Converse and ConverseStream (one request shape for most models), InvokeModel (each provider's native body), and on /openai/v1 the OpenAI-compatible Chat Completions and Responses APIs, plus the Anthropic Messages API",
           "bedrock-mantle (bedrock-mantle.<region>.api.aws): the same inference engine with the OpenAI-compatible and Messages APIs, for features found only there (server-side tools, background requests, Projects and Workspaces); Guardrails, intelligent prompt routing and cross-Region profiles are bedrock-runtime features",
           "when to choose which: Converse for new AWS-native code and model portability; InvokeModel for provider-specific features; the OpenAI or Anthropic SDKs to bring existing code to Bedrock by changing the base URL and the key; the model card lists which APIs each model supports",
           "per-token prices are the same on both endpoints: choose by features, not price"],
          "a diagram of an application with four arrows into bedrock-runtime (Converse, InvokeModel, Chat Completions/Responses, Messages) and one into bedrock-mantle, each labelled with when to use it."),
        L("Authentication: IAM roles, SigV4 and Amazon Bedrock API keys", 6,
          "Authenticate Bedrock calls the right way for local tests, applications on AWS and OpenAI-compatible SDKs.",
          ["the default: AWS SDKs sign requests with SigV4 using IAM credentials; on AWS (Lambda, ECS, EC2, AgentCore) use an IAM role, never stored keys",
           "IAM decides what a caller may do: bedrock:InvokeModel and bedrock:InvokeModelWithResponseStream (Converse uses these permissions), scoped to specific model or inference profile ARNs",
           "Amazon Bedrock API keys: a bearer token for Bedrock only, set as AWS_BEARER_TOKEN_BEDROCK or passed as the api_key of an OpenAI or Anthropic SDK; short-term keys last as long as your session (up to 12 hours) and long-term keys are tied to an IAM user with an expiry date you choose",
           "AWS guidance: prefer temporary IAM credentials or short-term keys; use long-term keys only for exploration, with an expiry, and never commit them",
           "a key does not grant access by itself: the IAM identity behind it still needs the permissions; organisations can restrict or block API keys with policies"],
          "a side-by-side: SigV4 signing with an IAM role on the left, a bearer token header on the right, both checked against the same IAM policy in the middle."),
        L("The Converse API in Python: messages, system prompts, streaming and images", 7,
          "Call a model with the Converse and ConverseStream APIs from Python, read the response and usage, and send an image.",
          ["boto3.client('bedrock-runtime') and client.converse(modelId=..., messages=[...], system=[...], inferenceConfig={...})",
           "messages alternate user and assistant roles; each message has a list of content blocks (text, image, document, toolUse, toolResult)",
           "the response: output.message.content, stopReason (end_turn, max_tokens, tool_use, guardrail_intervened), usage (inputTokens, outputTokens) and metrics.latencyMs",
           "a multi-turn chat is you sending the whole conversation each time: the API is stateless, so history costs tokens",
           "ConverseStream returns events (messageStart, contentBlockDelta, messageStop, metadata) so the user sees words as they are generated",
           "images and documents as content blocks for multimodal models such as Nova Lite and Nova 2 Lite; check size limits on the model card"],
          "a short Python script built line by line, then the JSON response with stopReason and usage highlighted, then streaming text appearing token by token."),
        L("Tool use with the Converse API: letting a model call your functions", 7,
          "Implement the tool-use loop with Converse so a model can ask your code to run a function and use the result.",
          ["tool use (function calling): you describe tools in toolConfig with a name, a description and a JSON schema for the input",
           "the loop: the model replies with stopReason tool_use and a toolUse block; your code runs the function; you send a toolResult block back with the same toolUseId; the model writes the final answer",
           "the model never runs anything itself: your code decides whether and how to run each call, so validate inputs and enforce permissions there",
           "toolChoice: auto, any (must call a tool) or a specific tool, on models that support it",
           "good tool descriptions are prompts: say when to use the tool, what each field means and what it returns",
           "this is the same pattern agent frameworks such as Strands Agents automate later in the course"],
          "a sequence diagram: user > app > model (tool_use: get_order_status) > app runs the function > toolResult > model final answer, with the loop arrow highlighted."),
        L("Structured outputs: reliable JSON from a model", 5,
          "Get machine-readable JSON from a model reliably, and validate it before your code uses it.",
          ["why free text breaks pipelines: downstream code needs fields, not prose",
           "three ways, from strongest to weakest: structured outputs with a JSON schema on models that support it (for example Claude models and Amazon Ergo-1.0; check the model card), a forced tool call whose input schema is the shape you want, and prompting for JSON with an example",
           "always validate: parse, check required fields and types, and retry or fall back on failure",
           "keep schemas small and flat; describe each field; use enums for fixed choices such as a ticket category",
           "use case for the course project: classify a Ridgeway Gear email into category, urgency and order number"],
          "an email going into the model and coming out as a JSON object with category, urgency and order_id, then a validator ticking each field."),
    ],
    "labs": [
        LAB("Lab: Call Nova 2 Lite with Converse and ConverseStream from CloudShell", 3, 20,
            ["Open AWS CloudShell in us-east-1, check boto3 is available (`python3 -c 'import boto3; print(boto3.__version__)'`) and upgrade it with `pip install --user -U boto3` if the guide asks.",
             "Create `converse_basic.py` from the guide: a system prompt for the Ridgeway Gear assistant and one user question to `us.amazon.nova-2-lite-v1:0`; print the answer, stopReason and token usage.",
             "Add a second turn by appending the assistant reply and a follow-up question to the messages list, and see the input tokens grow.",
             "Create `converse_stream.py` that streams the answer with ConverseStream and prints the usage from the metadata event.",
             "Set maxTokens to 40 and confirm stopReason is max_tokens."],
            "Both scripts run: the basic one prints an answer with stopReason and usage for two turns, and the streaming one prints text as it arrives.",
            "Nothing to delete: keep the scripts in your CloudShell home folder for later labs; the calls cost a fraction of a cent."),
        LAB("Lab: Build a tool-use loop that looks up Ridgeway Gear orders", 4, 20,
            ["In CloudShell, create `tools_loop.py` from the guide with a `get_order_status(order_id)` Python function backed by a small dictionary of fake orders.",
             "Describe the tool in toolConfig with a JSON schema and call Converse with `us.amazon.nova-2-lite-v1:0` and the question 'Where is order RG-1042?'.",
             "When stopReason is tool_use, run the function, send a toolResult with the same toolUseId, and print the final answer.",
             "Ask about an order that does not exist and make the function return an error the model explains politely.",
             "Add a second tool, `get_return_policy(category)`, and ask a question that needs both tools."],
            "The script answers order questions by calling your function, handles a missing order, and uses both tools in one conversation.",
            "Nothing to delete: keep `tools_loop.py` for the agents section."),
    ],
    "quiz": {"focus": [
        "Which client (bedrock, bedrock-runtime, bedrock-agent-runtime) a task needs",
        "When to use Converse, InvokeModel or the OpenAI-compatible APIs",
        "What bedrock-mantle offers that bedrock-runtime doesn't, and the reverse",
        "Why applications on AWS use IAM roles instead of stored keys",
        "Short-term versus long-term Bedrock API keys",
        "Reading stopReason and usage in a Converse response",
        "Why multi-turn conversations get more expensive with each turn",
        "The steps of the tool-use loop and who runs the tool",
        "Where to validate tool inputs and enforce permissions",
        "Ways to get structured JSON output and why to validate it",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Prompt engineering on Bedrock",
    "lessons": [
        R("core-ai.06", "Prompt basics: the four-part prompt"),
        L("Prompt patterns that work on Bedrock models: system prompts, examples, delimiters and reasoning", 7,
          "Apply proven prompt patterns to Bedrock models and know when each one helps.",
          ["put stable instructions in the system prompt (role, rules, tone, output format) and the task and data in the user message",
           "few-shot examples: two to five short input and output pairs teach the format and edge cases better than long rules",
           "delimiters and tags (for example XML-style tags or headings) separate instructions from untrusted data such as customer emails and retrieved documents",
           "ask for step-by-step work on hard problems, or turn on reasoning on models that support it, and ask for only the final answer in the output when users should not see the working",
           "say what to do when unsure ('if the policy doesn't cover it, say so and offer a human') to reduce made-up answers",
           "model families differ: read each provider's prompting guide on the model card links (Amazon Nova, Anthropic Claude and others), and test the same prompt on the models you shortlist"],
          "a weak prompt rebuilt step by step into a strong one (system rules, tagged customer email, two examples, an 'if unsure' rule), with the answer improving after each step."),
        R("aws-ai.08", "Amazon Bedrock Prompt Management: templates, variables and versions"),
        L("Prompts as code: testing, versioning and optimising prompts", 5,
          "Treat prompts like code: keep them versioned, test them against a fixed set of inputs, and use prompt optimisation as a starting point.",
          ["prompts change behaviour as much as code does: store them in Prompt Management or in your repository, never pasted into application code in many places",
           "a small regression set: 10 to 30 real inputs with what a good answer must contain; rerun it whenever the prompt or model changes",
           "versions (prompts have no aliases): applications call a fixed prompt version kept in configuration; promote a new version only after it passes the set",
           "prompt optimisation in Bedrock rewrites a prompt for a chosen model; treat the result as a draft and test it like any other change",
           "log the prompt version and model ID with every response so you can trace a bad answer back"],
          "a pipeline strip: edit prompt > run regression set > compare scores > publish version 3 > the app switches from version 2 to 3, with a rollback arrow."),
    ],
    "labs": [
        LAB("Lab: Build a versioned support-reply prompt in Prompt Management and call it from code", 4, 20,
            ["In Bedrock Prompt Management (us-east-1), create a prompt `ridgeway-reply` with a system prompt, the variables {{customer_email}} and {{policy}}, model Nova Lite and temperature 0.2.",
             "Test it in the console with two sample emails from the guide, adjust the instructions until the replies follow the policy, and create version 1.",
             "Change the tone rule, test again and create version 2; compare the two versions on the same email.",
             "In CloudShell, run `prompt_call.py` from the guide, which calls Converse with the prompt version ARN as modelId and fills the variables with promptVariables.",
             "Switch the script to version 1 and back, and note why applications should pin a version."],
            "The prompt has two versions, and the script gets replies from each version by ARN with the variables filled in.",
            "Prompt Management has no hourly cost; delete the prompt at the end of the course (the final lab lists it) or now if you prefer: Prompt Management > ridgeway-reply > Delete."),
    ],
    "quiz": {"focus": [
        "The four parts of a good prompt",
        "What belongs in the system prompt versus the user message",
        "When few-shot examples help more than extra rules",
        "Why to wrap untrusted data in delimiters or tags",
        "How to reduce made-up answers with an 'if unsure' instruction",
        "What Prompt Management variables and versions are for",
        "Why applications should call a pinned prompt version",
        "What a prompt regression set is and when to run it",
        "How to treat the output of prompt optimisation",
        "What to log with each response to trace a bad answer",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "RAG with Amazon Bedrock Knowledge Bases",
    "lessons": [
        R("core-ai.07", "Embeddings and vector search"),
        R("core-ai.08", "RAG: answering from your own documents"),
        R("aws-ai.06", "Amazon Bedrock Knowledge Bases and vector stores on AWS"),
        L("Managed or customer-managed knowledge base: choosing in 2026", 6,
          "Choose between a Bedrock Managed Knowledge Base and a customer-managed knowledge base for a project, including cost and the features only one type has.",
          ["two types: a Managed Knowledge Base, where Bedrock runs ingestion, the datastore, embeddings and reranking for you, and a customer-managed knowledge base, where you choose and run the vector store (Amazon S3 Vectors, OpenSearch Serverless, Aurora PostgreSQL, Neptune Analytics and others) and the embedding model",
           "only in managed: agentic retrieval (breaks a complex question into sub-queries and retrieves iteratively), built-in managed embeddings and reranking, smart parsing of PDFs, Office files, images, audio and video, connectors for S3, SharePoint, Confluence, Google Drive, OneDrive and a web crawler, document-level permission filtering (ACLs), and native AgentCore Gateway integration",
           "customer-managed fits when you need a specific vector database, direct access to it, or your own search strategy; also for structured data (natural language to SQL over Amazon Redshift) and GraphRAG with Neptune Analytics",
           "cost shape: managed bills mainly by data stored and retrieval calls (check the current pricing page); customer-managed bills for embeddings at sync plus whatever your vector store costs, and some stores (OpenSearch Serverless) bill by the hour even when idle",
           "AWS now recommends the managed type for most new projects; both use the same Retrieve and RetrieveAndGenerate APIs"],
          "a two-column comparison card, managed on the left and customer-managed on the right, then a decision flow: need a specific vector DB? > customer-managed; else > managed.",
          analogy="A managed knowledge base is a serviced apartment; a customer-managed one is a house you furnish and maintain yourself."),
        L("Ingestion choices: parsing, chunking and metadata", 7,
          "Prepare documents and choose parsing, chunking and metadata settings that make retrieval work well.",
          ["garbage in, garbage out: clean, current, de-duplicated documents with clear titles beat clever settings",
           "parsing: the default text parser, a foundation-model parser or Bedrock Data Automation for tables, charts and scanned pages (customer-managed), or the built-in smart parser (managed)",
           "chunking: default, fixed-size (with overlap), hierarchical (small child chunks for matching, larger parent chunks returned for context), semantic (splits where meaning changes) or none (one document, one chunk) in customer-managed knowledge bases; managed offers built-in or fixed-size",
           "chunk size trade-off: small chunks match precisely but lose context; large chunks keep context but add tokens and noise",
           "metadata: a .metadata.json file next to each S3 object (for example category, product, updated year) lets queries filter results",
           "sync after every change: an ingestion job adds, updates and removes chunks to match the source"],
          "a long policy PDF cut into chunks three ways (fixed, hierarchical, semantic) with a highlighted question matching each, then a metadata file attached to a document."),
        L("Querying a knowledge base: Retrieve, RetrieveAndGenerate, filters and citations", 7,
          "Query a knowledge base from code with Retrieve and RetrieveAndGenerate, filter by metadata and show citations.",
          ["Retrieve returns the top chunks with scores and source locations; your code builds the prompt and calls Converse: full control",
           "RetrieveAndGenerate retrieves, builds the prompt, calls the model you name and returns the answer with citations: least code",
           "settings: number of results, metadata filters (equals, in, greaterThan and combinations), search type (semantic or hybrid where supported) and a reranking model to reorder results",
           "citations map each part of the answer to its source chunks: show them to users so they can check",
           "sessions: RetrieveAndGenerate can keep a sessionId for follow-up questions",
           "debugging bad answers: look at what was retrieved first; most RAG failures are retrieval failures (wrong chunks, missing documents, no filter), not model failures"],
          "two code paths side by side, Retrieve + Converse and RetrieveAndGenerate, ending in the same answer card with numbered citations linked to S3 documents."),
        R("core-ai.05", "Hallucinations and how to catch them"),
    ],
    "labs": [
        LAB("Lab: Create a knowledge base from Ridgeway Gear's help documents", 4, 25,
            ["Create an S3 bucket in us-east-1 and upload the five short help documents from the guide (returns, shipping, warranty, sizing, store hours), each with its .metadata.json file.",
             "In Amazon Bedrock AgentCore > Built-in tools > Knowledge Base, create a Managed Knowledge Base with the bucket as an S3 data source (if managed knowledge bases are not offered in your account or Region, follow the guide's customer-managed path in Amazon Bedrock > Knowledge Bases with Amazon S3 Vectors and Titan Text Embeddings V2).",
             "Run a sync and wait until the data source shows the documents as ingested.",
             "In the test panel, ask three questions from the guide with retrieval only, then with generation using Nova Lite, and open the citations to see which chunks were used.",
             "Ask a question the documents don't answer and check that the answer says so."],
            "The knowledge base is synced, answers the three questions with citations to the right documents, and declines the unanswerable one.",
            "Keep the knowledge base and bucket for the next lab and the agent labs; the final lab deletes them. Tiny documents and a few queries cost cents; delete earlier if you stop the course.",
            ui="85%"),
        LAB("Lab: Query the knowledge base from Python with filters and citations", 6, 20,
            ["In CloudShell, set KB_ID to your knowledge base ID and run `kb_retrieve.py` from the guide: call Retrieve for 'Can I return worn boots?' and print each chunk's score and S3 location.",
             "Add a metadata filter (category equals returns) and compare the results.",
             "Run `kb_answer.py`: call RetrieveAndGenerate with Nova Lite (the foundation-model ARN the guide shows) and print the answer and its citations.",
             "Ask a follow-up question using the returned sessionId.",
             "Write down one change to the documents or settings that would improve a weak answer you saw."],
            "Both scripts run: Retrieve prints scored chunks with and without a filter, and RetrieveAndGenerate prints a cited answer and a follow-up.",
            "Nothing new to delete; keep the knowledge base for the agents section."),
    ],
    "quiz": {"focus": [
        "What embeddings and vector search do in RAG",
        "Why RAG reduces made-up answers and when it doesn't",
        "Choosing a Managed Knowledge Base versus a customer-managed one",
        "Features only a Managed Knowledge Base offers",
        "Which vector store choices keep billing when idle",
        "The chunk-size trade-off and hierarchical chunking",
        "What metadata files are for",
        "Retrieve versus RetrieveAndGenerate",
        "Why to show citations to users",
        "Where to look first when a RAG answer is wrong",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Agents with Strands Agents and Amazon Bedrock AgentCore",
    "lessons": [
        R("core-ai.09", "Agents and tool calling"),
        R("core-ai.10", "MCP in one picture"),
        L("Agents on AWS in 2026: Bedrock Agents Classic, the AgentCore harness and code-defined agents", 7,
          "Choose where to build a new agent on AWS today, and explain what happened to Bedrock Agents.",
          ["Amazon Bedrock Agents (2023) is now Bedrock Agents Classic: in maintenance mode, closed to new accounts since 30 July 2026, no new features and a frozen model list; accounts that used it in the past 12 months can keep running and changing their agents, and there is no end-of-life date yet",
           "for new work AWS recommends Amazon Bedrock AgentCore, with two paths: the managed harness (declare model, system prompt and tools in configuration; AgentCore runs the loop) and code-defined agents (write the loop with Strands Agents, LangGraph, CrewAI, the OpenAI Agents SDK, the Claude Agent SDK or your own code, and host it on AgentCore Runtime)",
           "use the harness unless you need custom orchestration, multi-agent routing or an existing codebase; you can export a harness to Strands code later",
           "how Classic concepts map: action groups become Gateway tools (MCP), attached knowledge bases become a retrieval tool through Gateway, return of control becomes inline function tools, session memory becomes AgentCore Memory",
           "migrating: the AgentCore CLI can import a Classic agent's configuration, and AWS publishes an agent skill that guides the migration",
           "also new: Claude Managed Agents on Bedrock (preview, December 2026) for long-running Claude agents in your account"],
          "a timeline Bedrock Agents (2023) > Agents Classic (July 2026, maintenance) next to AgentCore, then a fork: harness (configuration) or code-defined (Strands Agents and others) on AgentCore Runtime."),
        L("Building an agent in code with Strands Agents", 7,
          "Build and run a small agent with the open-source Strands Agents SDK, with your own tools and a Bedrock model.",
          ["Strands Agents: AWS's open-source, model-driven agent SDK for Python and TypeScript; the model plans and picks tools, the SDK runs the loop (it also powers the AgentCore harness)",
           "an agent is a model, a system prompt and tools: Agent(model=..., system_prompt=..., tools=[...])",
           "the @tool decorator turns a Python function into a tool; its docstring and type hints become the description and schema",
           "models: BedrockModel(model_id='us.amazon.nova-2-lite-v1:0', temperature=...) or other providers; the default model may change, so set it explicitly",
           "built-in and community tools, MCP tools through an MCP client, and a retrieval tool for a Bedrock knowledge base",
           "conversation state lives in the agent object; for production you add session storage and memory (AgentCore Memory)",
           "pip install strands-agents strands-agents-tools; runs anywhere with AWS credentials, including CloudShell"],
          "the same order-status tool from the Converse lab, now as a @tool function, plugged into an Agent with three lines, then a trace of the agent deciding to call two tools."),
        L("The AgentCore harness: a managed agent from configuration", 7,
          "Create, deploy and invoke a managed agent with the AgentCore harness, and know what it handles for you.",
          ["the harness turns an agent into configuration: model, system prompt, tools, skills and memory; AgentCore runs the loop, the compute, memory, identity and tracing",
           "each session runs in an isolated microVM with its own filesystem and shell; sessions are stateful, and you continue one by reusing its session ID",
           "tools: AgentCore Gateway targets, remote MCP servers, the built-in Browser and Code Interpreter, and inline functions that pause and return control to your application (human-in-the-loop)",
           "any model from Bedrock, OpenAI, Google Gemini or a LiteLLM-compatible provider; you can override the model per invocation or switch mid-session",
           "the AgentCore CLI (npm install -g @aws/agentcore; needs Node.js 20.12+): agentcore create, agentcore deploy, agentcore invoke --harness NAME --session-id ID, agentcore status, and agentcore remove all then agentcore deploy to tear down",
           "versions and named endpoints for safe roll-out and instant rollback; there is no separate harness charge, you pay for the AgentCore capabilities and model tokens used",
           "managed defaults (such as the default model) can change: set the model and system prompt explicitly"],
          "a config file with model, system_prompt and tools on the left becoming a running agent on the right (microVM, memory, gateway, traces), then a terminal running agentcore create, deploy and invoke."),
        L("AgentCore Runtime, Memory and Gateway: hosting agents, remembering and connecting tools", 8,
          "Explain how AgentCore Runtime, Memory and Gateway work together, and when to use each in an agent design.",
          ["Runtime: serverless hosting for code-defined agents and MCP servers built with any framework; isolated sessions, long-running work (hours), built-in identity, HTTP, MCP and A2A protocols; deploy with the AgentCore CLI (CodeZip or container builds)",
           "Memory: short-term memory (events of a session) and long-term memory built by strategies (summaries, user preferences, semantic facts) and scoped by actor ID, so a returning customer is remembered without resending history",
           "Gateway: turns REST APIs (OpenAPI), Lambda functions and existing MCP servers into one MCP endpoint of tools, with inbound auth and outbound credentials; a Managed Knowledge Base can be a Gateway target",
           "Browser and Code Interpreter: managed, sandboxed tools for web tasks and running code",
           "a reference design for the course project: a Strands agent on Runtime, Memory for customer context, Gateway in front of the order API (Lambda) and the knowledge base",
           "each service is billed by consumption (for example Runtime by active CPU and memory time); check the AgentCore pricing page"],
          "an architecture diagram: user > AgentCore Runtime (Strands agent) with arrows to AgentCore Memory, AgentCore Gateway (Lambda order API, knowledge base) and Code Interpreter, numbered in the order of one request."),
        L("AgentCore Identity, Policy and Observability: running agents safely", 7,
          "Apply identity, policy and observability controls so an agent acts only within its limits and every step can be traced.",
          ["Identity: inbound authentication (who may call the agent: IAM or OAuth/JWT from Amazon Cognito, Okta, Microsoft Entra ID, Auth0) and outbound credentials (OAuth tokens and API keys the agent uses for tools, kept in a token vault, including acting on a user's behalf)",
           "Policy in AgentCore: deterministic rules at the Gateway that are checked on every tool call before it runs (which tools, which actions, under what conditions), written in natural language or in a Cedar-compatible policy language; rules sit outside the model, so a prompt injection can't talk its way past them",
           "least privilege: a narrow execution role, only the tools a task needs, and human approval for risky actions",
           "Observability: OpenTelemetry traces of every step (model calls, tool calls, memory) in Amazon CloudWatch, with latency, tokens and errors; use them to debug and to spot loops and cost spikes",
           "Evaluations and Optimization build on these traces to score agent quality and test improvements (next section)"],
          "a request passing three checkpoints, Identity (who is calling), Policy (may this tool call run) and the tool itself, with every step written into an Observability trace timeline."),
    ],
    "labs": [
        LAB("Lab: Build a Ridgeway Gear agent with Strands Agents in CloudShell", 4, 25,
            ["In CloudShell (us-east-1), create a virtual environment and install `strands-agents` and `strands-agents-tools` as the guide shows.",
             "Create `agent.py` from the guide: a BedrockModel with `us.amazon.nova-2-lite-v1:0`, a system prompt for the help desk, and two @tool functions, `get_order_status` and `search_help` (which calls Retrieve on your knowledge base with KB_ID).",
             "Run it and ask: 'Where is order RG-1042, and can I still return it?' Read the printed tool calls to see the agent use both tools.",
             "Ask a follow-up in the same agent object to see conversation state, then restart the script and see that it is gone.",
             "Change the system prompt to refuse discount requests and test it."],
            "The agent answers by calling both tools, keeps context within one run, and follows the new rule.",
            "Nothing deployed: the agent runs only while the script runs. Keep the files and the knowledge base for the next lab."),
        LAB("Lab: Deploy a managed agent with the AgentCore harness and the AgentCore CLI", 5, 30,
            ["In CloudShell, check `node --version` (20.12 or later; the guide shows how to install a newer Node.js with nvm if needed), install uv, then run `npm install -g @aws/agentcore` and `agentcore --version`.",
             "Run `agentcore create --name RidgewayDesk --template empty`, then `agentcore add harness --name desk` with the low-cost Nova model and the help-desk system prompt the guide gives.",
             "Run `agentcore deploy` (the first deploy bootstraps AWS CDK and takes a few minutes), then `agentcore status`.",
             "Invoke it twice with the same session ID (`agentcore invoke --harness desk --session-id <id> --prompt '...'`): tell it your name and boot size, then ask what it remembers; repeat with a new session ID and see that the conversation history is gone.",
             "Open the AgentCore Observability view in the CloudWatch console and find the trace of one invocation: the model call, its tokens and latency."],
            "The harness is deployed, remembers the conversation within a session but starts a new session without its history, and you found its trace in CloudWatch.",
            "Tear it down in the project folder: `agentcore remove all --yes` then `agentcore deploy --yes`; check AgentCore in the console shows no harness left. Short runs cost cents; an idle harness has no per-hour charge, but remove it anyway.",
            ui="40%"),
    ],
    "quiz": {"focus": [
        "What makes an application an agent rather than a single model call",
        "What MCP standardises",
        "Why a new AWS account can't create Bedrock Agents Classic agents",
        "Choosing between the AgentCore harness and a code-defined agent",
        "How Bedrock Agents Classic concepts map to AgentCore",
        "What the @tool decorator does in Strands Agents",
        "What AgentCore Runtime, Memory and Gateway each do",
        "How a session ID and an actor ID change what the agent remembers",
        "Why Policy in AgentCore stops actions a prompt injection asks for",
        "How Observability traces help debug an agent",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Guardrails and responsible AI",
    "lessons": [
        R("aws-ai.09", "Amazon Bedrock Guardrails: content filters, denied topics, PII and grounding checks"),
        L("Configuring a guardrail: tiers, filter strengths, PII and contextual grounding", 7,
          "Configure each policy of a guardrail with sensible settings for a customer-facing assistant, including the tier and the blocked messages.",
          ["content filters (hate, insults, sexual, violence, misconduct) with a strength per category, set separately for prompts and responses; the prompt attack filter detects jailbreaks and prompt injection in user input",
           "safeguard tiers: Classic (English, French and Spanish, no cross-Region processing) and Standard (60+ languages, better detection, needs cross-Region inference)",
           "denied topics: a name, a plain definition and sample phrases (for example 'investment advice'); word filters for exact words and the managed profanity list",
           "sensitive information filters: block or mask (anonymise) PII types such as email, phone and card numbers, plus your own regular expressions (for example an order-number format)",
           "contextual grounding checks: grounding (is the answer supported by the source) and relevance (does it answer the question) scores with thresholds, for RAG answers",
           "blocked messaging for inputs and outputs, a draft you test, then numbered versions that applications pin",
           "tune with real traffic: too strict frustrates users, too loose lets harm through; test both sides"],
          "the guardrail builder as a stack of policy cards being switched on one by one, each with a test prompt that is blocked, masked or allowed."),
        L("Applying guardrails everywhere: Converse, ApplyGuardrail, knowledge bases and agents", 6,
          "Attach a guardrail to model calls, use ApplyGuardrail on its own, and protect RAG and agent applications.",
          ["with Converse: guardrailConfig with the guardrail ID and version; stopReason guardrail_intervened and an optional trace that shows which policy acted",
           "mark only the parts to check with guardContent blocks, for example the user's question and not your own system prompt",
           "ApplyGuardrail checks any text without calling a model: use it for models outside Bedrock, for retrieved documents before they enter a prompt, or for a final output check",
           "Knowledge Bases: pass a guardrail to RetrieveAndGenerate; agents: guardrails still apply to Bedrock model calls made by an AgentCore agent, and agent-level enforcement sits at AgentCore Gateway",
           "enforce for everyone: IAM condition keys can require a specific guardrail on every inference call",
           "guardrails reduce risk, they don't remove it: keep least privilege, human review for high-stakes actions and monitoring"],
          "three application paths (direct Converse, RAG, agent) each passing through the same guardrail shield, plus a standalone ApplyGuardrail call checking text from a model outside AWS."),
        L("Automated Reasoning checks: verifying answers against your policies", 5,
          "Explain what Automated Reasoning checks do, when they fit, and their limits.",
          ["Automated Reasoning checks turn a policy document (for example a returns or HR policy) into formal logic rules, then check whether an answer is valid, invalid or ambiguous against those rules",
           "they give explanations and suggested corrections, so you can fix or reject an answer instead of guessing",
           "best for rule-heavy domains where wrong answers are costly: eligibility, refunds, compliance, HR",
           "the workflow: upload the policy, review and refine the extracted rules and variables, test with sample question-and-answer pairs, then add the policy to a guardrail",
           "limits: English (US) only, no streaming APIs, available in selected Regions, and no protection against prompt injection; use them alongside content filters and grounding checks, not instead"],
          "a returns policy turned into three logical rules, then two chatbot answers checked: one marked Valid, one marked Invalid with the rule it breaks highlighted."),
        R("core-ai-risk.02", "Prompt injection explained"),
    ],
    "labs": [
        LAB("Lab: Protect the help-desk assistant with a guardrail", 3, 25,
            ["In Amazon Bedrock > Guardrails (us-east-1), create `ridgeway-guard` with: content filters at medium, the prompt attack filter on, a denied topic 'investment advice', PII masking for email and phone, and a regex filter that masks order numbers in responses only if the guide asks.",
             "Add a contextual grounding check with the thresholds from the guide, write blocked messages, and test the draft in the console with the guide's six test prompts (allowed, blocked, masked, injection attempt).",
             "Create version 1.",
             "In CloudShell, run `guarded_converse.py` from the guide: Converse with guardrailConfig (ID and version 1) and trace enabled; print stopReason and which policy intervened for a blocked prompt.",
             "Run `apply_guardrail.py` to check a sample text with ApplyGuardrail without calling a model."],
            "The guardrail blocks the denied topic and the injection attempt, masks PII, and the scripts show guardrail_intervened and an ApplyGuardrail result.",
            "Guardrails bill per text unit checked, with no idle cost; keep `ridgeway-guard` for the evaluation and capstone labs, and the final lab deletes it.",
            ui="70%"),
    ],
    "quiz": {"focus": [
        "Which guardrail policy fits a scenario (content filter, denied topic, word filter, PII, grounding)",
        "What the prompt attack filter detects",
        "Classic versus Standard safeguard tiers",
        "Masking versus blocking sensitive information",
        "What contextual grounding checks score",
        "Using guardContent blocks to check only part of a prompt",
        "When to use the ApplyGuardrail API",
        "How to require a guardrail on every inference call",
        "What Automated Reasoning checks do and their limits",
        "Why guardrails don't replace least privilege and human review",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Evaluating models, RAG and agents",
    "lessons": [
        L("Why evaluate: test sets, metrics and the evaluation loop", 6,
          "Build a small evaluation set for a generative AI feature and pick metrics that match what users need.",
          ["vibe checks don't scale: a fixed test set turns 'it seems better' into numbers you can compare across prompts, models and settings",
           "a good test set: 20 to 200 real or realistic inputs, edge cases and must-refuse cases, with reference answers or a rubric for each",
           "metric families: exact or fuzzy match for fixed answers, task metrics (accuracy, F1, BERTScore) for programmatic checks, LLM-as-a-judge scores (correctness, completeness, helpfulness, harmfulness) for open answers, and human ratings for nuance",
           "evaluate cost and latency too: a slightly better model that costs three times more may be the wrong choice",
           "the loop: baseline > change one thing > rerun > compare > keep or revert; rerun before every release and when a model reaches Legacy"],
          "a test-set table (input, reference answer, must refuse?) feeding a scoreboard that compares prompt v1 and v2 on quality, cost and latency."),
        L("Amazon Bedrock evaluations: automatic, LLM-as-a-judge and human model evaluation", 7,
          "Run and read Bedrock model evaluation jobs, and choose between programmatic, judge-model and human evaluation.",
          ["programmatic (automatic) jobs: built-in or custom prompt datasets, task types (general text generation, summarisation, question and answer, classification) and metrics such as accuracy, robustness and toxicity",
           "LLM-as-a-judge jobs: a second model scores each response on metrics such as correctness, completeness, faithfulness, helpfulness, coherence and harmfulness, with an explanation per score; you can define custom metrics",
           "human evaluation: your own team rates responses through a work portal, for subjective quality",
           "inputs and outputs: a JSONL prompt dataset in S3 and a results folder in S3; the service role needs access to both; you can also bring your own inference responses to evaluate a model outside Bedrock",
           "reading the report: averages per metric, the distribution, and individual low-scoring examples to learn from",
           "cost: you pay for the model inference of the generator and the judge; keep datasets small while you iterate"],
          "the evaluation job wizard (task, models, metrics, dataset S3 path), then a report card comparing two models with per-metric bars and one low-scoring example opened."),
        L("Evaluating knowledge bases and RAG applications", 6,
          "Evaluate a knowledge base's retrieval and its generated answers, and use the metrics to decide what to fix.",
          ["RAG evaluation jobs in Bedrock: retrieve-only (context relevance, context coverage) or retrieve-and-generate (correctness, completeness, faithfulness, citation precision and coverage, harmfulness and others), scored by a judge model",
           "the dataset: questions with ground-truth answers (and expected passages for coverage) in JSONL; you can also evaluate RAG sources outside Bedrock by bringing their responses",
           "reading results: low context relevance means fix retrieval (documents, chunking, filters, reranking); good context but low faithfulness means fix the prompt or the model",
           "compare configurations: same questions, different chunking or number of results, side by side",
           "pair offline evaluation with online signals: user feedback and grounding-check scores from guardrails"],
          "a two-stage RAG pipeline with metrics pinned to each stage (retrieval: relevance and coverage; generation: faithfulness and correctness), and a 'which knob to turn' arrow from each low score."),
        L("Evaluating agents with AgentCore Evaluations", 6,
          "Explain how AgentCore Evaluations scores agent behaviour from traces, before and after release.",
          ["agents need more than answer quality: did they pick the right tool, pass the right parameters, finish the task, and stay within policy",
           "AgentCore Evaluations scores sessions, traces and spans from agents instrumented with OpenTelemetry or OpenInference (for example Strands Agents and LangGraph) using built-in evaluators such as helpfulness, correctness, goal success and tool selection accuracy, or your own",
           "on-demand evaluations on a dataset before release, and online evaluations that sample live traffic, with results in AgentCore Observability in CloudWatch",
           "AgentCore Optimization builds on evaluations: it suggests prompt and tool-description changes and runs A/B tests through Gateway",
           "set alarms on quality scores the same way you do on errors and latency"],
          "an agent trace timeline with evaluator badges on each step (tool selection correct, parameters correct, goal achieved), feeding a quality dashboard with an alarm line."),
    ],
    "labs": [
        LAB("Lab: Compare two Nova models with an LLM-as-a-judge evaluation job", 2, 30,
            ["Create an S3 bucket (or a prefix in your lab bucket) and upload `ridgeway-eval.jsonl` from the guide: 10 help-desk prompts with reference answers in the format Bedrock evaluations expect.",
             "In Amazon Bedrock > Evaluations, create a model evaluation job that uses a judge model: generator Nova Micro, one judge model offered in the list, metrics correctness, completeness and helpfulness, the dataset path and an S3 results path; let the console create the service role.",
             "Create a second job with the same settings and Nova Lite as the generator (or one job comparing both, if the console offers it).",
             "When the jobs finish (often 15 to 30 minutes), open the reports, compare the scores, and read the explanation of the lowest-scoring answer.",
             "Write a two-line recommendation that weighs the scores against each model's price on the pricing page."],
            "Both evaluation jobs have finished, and you have their scores side by side with a recommendation.",
            "Evaluation jobs leave only results files in S3: keep them or delete the results prefix; you pay once for the generator and judge tokens (cents for 10 prompts). The final lab deletes the bucket.",
            ui="85%"),
    ],
    "quiz": {"focus": [
        "Why a fixed test set beats spot checks",
        "What a good evaluation dataset contains",
        "Choosing programmatic, LLM-as-a-judge or human evaluation",
        "What an LLM-as-a-judge evaluation needs (dataset, judge model, metrics, S3, role)",
        "Including cost and latency in a model choice",
        "Retrieve-only versus retrieve-and-generate RAG evaluation",
        "What low context relevance tells you to fix",
        "What low faithfulness with good context tells you to fix",
        "What AgentCore Evaluations measures that answer-quality metrics miss",
        "Online versus on-demand evaluation of agents",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Customising models",
    "lessons": [
        R("core-ai.11", "Prompting vs RAG vs fine-tuning"),
        L("Fine-tuning, reinforcement fine-tuning and distillation on Amazon Bedrock", 7,
          "Choose between supervised fine-tuning, reinforcement fine-tuning and distillation for a use case, and describe how a customisation job runs.",
          ["try prompting and RAG first: customisation teaches behaviour and style, not fresh facts, and every model change needs re-evaluation",
           "supervised fine-tuning: labelled prompt and completion pairs in JSONL teach a format, tone or task; hundreds to thousands of high-quality examples beat many noisy ones",
           "reinforcement fine-tuning (December 2025): instead of labelled answers you give prompts and a reward function (rules or a judge model) that scores outputs, and the model learns to score higher; first offered for Amazon Nova 2 Lite, with more models added since",
           "distillation: a large teacher model generates answers that train a smaller, cheaper, faster student (for example Nova Pro teaching Nova Lite or Micro)",
           "the job: training data in S3, a base model that supports the method, hyperparameters (epochs, learning rate, batch size), a service role, and validation metrics in the output; supported models per method change, so check the documentation",
           "data hygiene: no secrets or personal data you aren't allowed to use; keep a held-out test set for evaluation"],
          "three lanes: fine-tuning (labelled pairs > model), reinforcement fine-tuning (prompts + reward function > model), distillation (teacher answers > student), each ending in the same evaluation gate."),
        L("Running custom and imported models: on-demand deployment, Provisioned Throughput and Custom Model Import", 6,
          "Explain how a customised or imported model is served on Bedrock and how its cost differs from base models.",
          ["a custom model must be deployed before you call it: on-demand deployment for supported models (pay per token) or Provisioned Throughput (model units billed by the hour, with or without a term commitment)",
           "Provisioned Throughput bills every hour it exists: create it for real traffic, delete it when you stop",
           "Custom Model Import brings open-weight models you trained elsewhere (supported architectures such as Llama, Mistral and Qwen) into Bedrock as a serverless model",
           "Bedrock Marketplace and SageMaker AI endpoints are other ways to run models, with instance-hour billing",
           "a simple decision: base model + prompts/RAG first; customise when evaluation shows a gap you can't close; pick the cheapest serving option that meets latency and throughput"],
          "a decision tree from 'base model good enough?' to fine-tune, then 'serve on-demand or Provisioned Throughput?', with an hourly meter ticking on the Provisioned Throughput branch."),
    ],
    "quiz": {"focus": [
        "When prompting or RAG beats fine-tuning",
        "What supervised fine-tuning data looks like",
        "How reinforcement fine-tuning differs from supervised fine-tuning",
        "What distillation does and why teams use it",
        "What a customisation job needs (data in S3, base model, hyperparameters, role)",
        "Why to keep a held-out test set",
        "How a custom model is served on Bedrock",
        "Why Provisioned Throughput must be deleted when not needed",
        "What Custom Model Import is for",
        "Choosing the cheapest serving option that meets requirements",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Production: security, cost and operations",
    "lessons": [
        L("Securing Bedrock applications: IAM, VPC endpoints, encryption and data privacy", 7,
          "Design a secure Bedrock deployment: least-privilege IAM, private connectivity, encryption and correct data-handling claims.",
          ["data privacy: Bedrock doesn't use your prompts and outputs to train models or share them with model providers; data stays in your Region unless you use cross-Region inference",
           "least-privilege IAM: allow only the actions and model or inference-profile ARNs an application needs; deny model families you don't approve; use condition keys to require a guardrail",
           "AWS PrivateLink interface VPC endpoints for bedrock-runtime, bedrock-agent-runtime and AgentCore keep traffic off the internet",
           "encryption: TLS in transit; AWS KMS customer managed keys for knowledge bases, guardrails, custom models, evaluation jobs and agent resources where you need key control",
           "governance across accounts: service control policies in AWS Organizations to block unapproved models or Regions",
           "the shared responsibility model: AWS secures the service; you own access, data you send, safety settings and how outputs are used"],
          "an architecture with an app in private subnets reaching Bedrock through a VPC endpoint, an IAM policy card scoped to two model ARNs, a KMS key icon on the knowledge base, and an SCP blocking one model family."),
        L("Monitoring Bedrock: invocation logging, CloudWatch metrics and CloudTrail", 6,
          "Turn on and use model invocation logging, CloudWatch metrics and CloudTrail to monitor and audit a Bedrock application.",
          ["model invocation logging (off by default): full requests and responses to CloudWatch Logs and/or S3; treat the logs as sensitive data (they hold prompts)",
           "CloudWatch metrics per model: Invocations, InvocationLatency, InputTokenCount, OutputTokenCount, InvocationThrottles, InvocationClientErrors and InvocationServerErrors; the Bedrock console dashboard shows account-wide usage",
           "alarms: throttles, error rate and token spikes; dashboards for token use per application",
           "CloudTrail records API calls (who created or changed a guardrail, knowledge base or agent, and inference calls as data events)",
           "agents: AgentCore Observability traces each step; knowledge bases: managed knowledge bases send retrieval traces and metrics too"],
          "a CloudWatch dashboard with invocation, latency, token and throttle graphs, an alarm firing on throttles, and a log entry opened to show a full prompt and response."),
        L("Bedrock pricing and cost control: tokens, service tiers, batch, caching and routing", 8,
          "Estimate the cost of a Bedrock workload and cut it with the right model, service tier, batch inference, prompt caching and routing.",
          ["what you pay for: input and output tokens per model (output usually costs more), plus feature charges (guardrail text units, knowledge base storage and retrievals, AgentCore usage, customisation and Provisioned Throughput hours); always use the current pricing page",
           "estimate: requests per day x (input tokens x input price + output tokens x output price); system prompts and chat history are input tokens on every call",
           "service tiers on supported models: Standard (pay as you go), Priority (faster, at a premium), Flex (cheaper for work that can wait) and Reserved (dedicated throughput with a term); batch inference runs large JSONL jobs asynchronously at a lower price than on-demand",
           "prompt caching: repeated long prefixes (system prompt, documents, tool definitions) are read from cache at a fraction of the input price; minimum prefix sizes and cache lifetimes differ by model",
           "intelligent prompt routing sends each request to a cheaper or stronger model in the same family; Bedrock Gateway and smart routing entered gated preview in December 2026",
           "attribution: application inference profiles with cost allocation tags, per-request metadata, and AWS Budgets and Cost Explorer; the cheapest token is the one you don't send (shorter prompts, capped outputs, smaller models where evaluation allows)"],
          "a cost calculator card filling in for the help-desk assistant, then levers (smaller model, caching, batch, Flex tier, routing) each knocking a slice off the monthly total."),
        L("Scaling and resilience: quotas, throttling, retries and capacity", 6,
          "Keep a Bedrock application working under load with quotas, retries, cross-Region inference and the right capacity option.",
          ["quotas on bedrock-runtime: requests per minute and tokens per minute per model and Region; see and request increases in Service Quotas; bedrock-mantle uses fair-share scheduling with higher starting limits",
           "throttling: ThrottlingException (HTTP 429) means slow down; use the SDK's retries with exponential backoff and jitter (boto3 adaptive or standard retry mode)",
           "cross-Region inference profiles spread load across Regions for more headroom",
           "design for limits: cap max tokens, queue non-urgent work (batch or Flex), cache answers to repeated questions, and fall back to another model when one is throttled",
           "capacity choices: on-demand, Priority tier for latency-sensitive traffic, Reserved tier or Provisioned Throughput for steady high volume",
           "load-test before launch and watch InvocationThrottles"],
          "a traffic graph rising into a quota line, throttles appearing, then retries with backoff, a global profile and a fallback model smoothing the curve."),
        L("Capstone: a production help-desk assistant on Amazon Bedrock, and what to learn next", 6,
          "Put the course's pieces together into a production architecture, review it with a checklist, and plan next steps.",
          ["the architecture: a web or chat front end > API (Lambda or a container) > an AgentCore agent with a pinned model and system prompt > tools through AgentCore Gateway (order API, Managed Knowledge Base) > a guardrail on every model call > AgentCore Memory for customer context",
           "operations: invocation logging and AgentCore Observability, CloudWatch alarms, an evaluation set run before every change, budgets and cost tags",
           "the production checklist: least privilege, guardrail versions pinned, prompts versioned, model lifecycle watched, quotas checked, clean-up of test resources",
           "what to learn next: the AWS Certified AI Practitioner (AIF-C01) for foundations and the AWS Certified Generative AI Developer - Professional (AIP-C01) for deeper build skills; AgentCore samples and the Strands Agents documentation"],
          "the full architecture diagram assembled piece by piece from earlier sections, then a production checklist with each item ticked."),
    ],
    "labs": [
        LAB("Lab: Turn on invocation logging, tag costs with an application inference profile and set an alarm", 3, 25,
            ["In Amazon Bedrock settings (us-east-1), turn on model invocation logging to a new CloudWatch Logs log group `/bedrock/ridgeway` (text only), letting the console create the role.",
             "In CloudShell, run `make_profile.py` from the guide to create an application inference profile `ridgeway-desk` that copies the `us.amazon.nova-2-lite-v1:0` profile, with the tag project=ridgeway.",
             "Run `converse_basic.py` from Section 3 with the new profile ARN as modelId, three times.",
             "In CloudWatch, open the log group to see the logged request and response, and the AWS/Bedrock metrics (Invocations, InputTokenCount, OutputTokenCount) for the calls.",
             "Create a CloudWatch alarm on InvocationThrottles > 0 for 5 minutes, and (optional) activate the project tag as a cost allocation tag in Billing."],
            "Logging writes your calls to `/bedrock/ridgeway`, the profile carries the project tag, the metrics show your calls, and the alarm exists.",
            "Turn invocation logging off again in Bedrock settings if you don't want to keep it; delete the log group, the alarm and the application inference profile (`aws bedrock delete-inference-profile --inference-profile-identifier <arn>`), or leave them for the final lab.",
            ui="60%"),
        LAB("Lab: Review your costs and clean up every course resource", 5, 15,
            ["Open Billing and Cost Management > Bills (or Cost Explorer filtered to Amazon Bedrock and related services) and note what the course labs cost.",
             "Delete the knowledge base and its data source, then its S3 bucket (empty it first); if you used the customer-managed path, also delete the S3 vector bucket or vector store.",
             "Delete the guardrail `ridgeway-guard`, the prompt `ridgeway-reply`, the application inference profile, the CloudWatch alarm and the `/bedrock/ridgeway` log group, and turn off invocation logging.",
             "Confirm the AgentCore harness project is removed (AgentCore console shows no harness or runtime) and delete the CDK bootstrap stack `CDKToolkit` in CloudFormation only if nothing else in the account uses it.",
             "Check Provisioned Throughput and Marketplace deployments are empty, and keep the budget alert."],
            "Every lab resource is gone and the cost review is written down; only the budget, MFA and your CloudShell files remain.",
            "This lab is the clean-up; afterwards, AWS Budgets keeps watching the account at no cost.",
            where=CONSOLE, ui="95%"),
    ],
    "quiz": {"focus": [
        "What Bedrock does and doesn't do with your prompts and outputs",
        "Scoping IAM permissions to specific models and requiring a guardrail",
        "What a VPC interface endpoint gives a Bedrock application",
        "What model invocation logging records and why the logs are sensitive",
        "Which CloudWatch metric shows throttling",
        "Estimating a workload's monthly token cost",
        "When to use batch inference, the Flex tier or prompt caching",
        "How application inference profiles help with cost attribution",
        "How to handle ThrottlingException",
        "Which resources keep billing until you delete them",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Generative AI on AWS: Amazon Bedrock in Practice",
    "subtitle": "Build real generative AI applications and agents on AWS: Bedrock models and APIs, Knowledge Bases (RAG), Strands Agents and AgentCore, Guardrails, evaluations, security and cost",
    "level": "intermediate",
    "project": "A help-desk assistant for a fictional outdoor-gear shop, Ridgeway Gear, built across the labs in the learner's "
               "own AWS account (us-east-1, console and AWS CloudShell): first prompts in the Workbench, Python calls with "
               "Converse and tool use, a versioned prompt, a knowledge base over five help documents, a Strands agent and "
               "a deployed AgentCore harness, a guardrail, an LLM-as-a-judge evaluation, logging and cost tags, and a final clean-up",
    "prerequisites": ["aws-foundation"],
    "page": {
        "description": (
            "<p><strong>Generative AI on AWS: Amazon Bedrock in Practice</strong> is a hands-on course for building "
            "generative AI applications and agents on AWS as they are built today. You call foundation models through the "
            "Bedrock APIs, ground answers in your own documents with Knowledge Bases, build agents with Strands Agents and "
            "run them on Amazon Bedrock AgentCore, protect them with Guardrails, measure quality with evaluations, and "
            "keep them secure, observable and affordable in production.</p>"
            "<p>The course is current to December 2026, including the new Bedrock console and Workbench, the "
            "OpenAI-compatible APIs, Managed Knowledge Bases, and the move from Bedrock Agents (now Agents Classic) to "
            "AgentCore. Each section has short video lessons, a 10-question quiz with explained answers and guided labs "
            "in your own AWS account, using low-cost Amazon Nova models, with the cost and clean-up of every lab spelled "
            "out. Across the labs you build one project: a help-desk assistant for a fictional outdoor-gear shop.</p>"
        ),
        "highlights": [
            "Current to December 2026: new console, OpenAI-compatible APIs, Managed Knowledge Bases and AgentCore",
            "Python labs with the Converse API, tool use and structured outputs",
            "RAG with Amazon Bedrock Knowledge Bases, metadata filters and citations",
            "Agents with Strands Agents and the Amazon Bedrock AgentCore harness, Runtime, Memory and Gateway",
            "Guardrails, Automated Reasoning checks and LLM-as-a-judge evaluations",
            "Security, monitoring, quotas and cost control for production, with clean-up in every lab",
        ],
        "who_this_is_for": [
            "Developers and cloud engineers who want to build generative AI applications on AWS",
            "Solution architects designing RAG and agent systems with Amazon Bedrock",
            "Learners preparing for AIF-C01 or AIP-C01 who want real hands-on practice",
        ],
        "prerequisites": [
            "Basic AWS: the console, IAM users and roles, S3 buckets and Regions",
            "Basic Python: run a script, edit variables and read a stack trace",
            "An AWS account you can use for labs (most labs cost cents; every lab ends with clean-up)",
        ],
        "learning_outcomes": [
            "Choose Bedrock models, inference profiles and parameters for a task by quality, speed and cost",
            "Call models from Python with the Converse API, streaming, tool use and structured outputs",
            "Build and query knowledge bases for RAG with filters and citations",
            "Build agents with Strands Agents and run them on Amazon Bedrock AgentCore",
            "Protect applications with Bedrock Guardrails and Automated Reasoning checks",
            "Evaluate models, knowledge bases and agents with Bedrock and AgentCore evaluations",
            "Secure, monitor, scale and control the cost of Bedrock workloads in production",
        ],
        "seo_title": "Amazon Bedrock Course: Generative AI on AWS, Hands-On",
        "seo_description": "Hands-on Amazon Bedrock course: models and APIs, Knowledge Bases (RAG), Strands Agents and AgentCore, Guardrails, evaluations, security and cost, with labs.",
        "tools": ["Amazon Bedrock", "Amazon Bedrock AgentCore", "Strands Agents", "Amazon Nova", "AWS CloudShell", "Amazon S3"],
    },
    "sections": S,
    "notes": [
        "Hands-on, not an exam course: no exam tags, no mock tests. Teach the current state as of 23 Dec 2026 and say plainly that model line-ups, features, Regions and prices change monthly: point to the model card, the documentation and the pricing page. Never invent prices, quotas or model lists; the only prices allowed are none (describe cost shape qualitatively).",
        "Facts checked against AWS documentation on 23 Dec 2026: Bedrock serverless models are enabled by default (Model access page retired, Oct 2025); Anthropic models need a one-time first-time-use form; some third-party models need an AWS Marketplace subscription. A redesigned Bedrock console (7 Dec 2026) brings model catalog, Workbench (compare models before coding), API access and a usage dashboard into one flow. Endpoints: bedrock-runtime (recommended; InvokeModel, Converse/ConverseStream, and on /openai/v1 the OpenAI-compatible Chat Completions and Responses APIs, plus the Anthropic Messages API) and bedrock-mantle (bedrock-mantle.<region>.api.aws; Responses, Chat Completions, Messages; server-side tools, background requests, Projects, Workspaces); same engine and same per-token price; Guardrails, intelligent prompt routing and cross-Region inference profiles are bedrock-runtime only. Bedrock API keys: short-term (session, up to 12 h) and long-term (IAM user, chosen expiry), env var AWS_BEARER_TOKEN_BEDROCK. Service tiers: Standard, Priority, Flex, Reserved (per model). Bedrock Gateway and smart routing: gated preview, 1 Dec 2026. Claude Managed Agents for Bedrock: preview, 1 Dec 2026.",
        "Models (Dec 2026): Amazon Nova Micro amazon.nova-micro-v1:0 (text, in-Region in us-east-1 or us. profile), Nova Lite amazon.nova-lite-v1:0 (multimodal; us. profile), Nova 2 Lite amazon.nova-2-lite-v1:0 (multimodal, 1M context, optional reasoning; in us-east-1 only via us.amazon.nova-2-lite-v1:0 or global.amazon.nova-2-lite-v1:0; its card lists Knowledge Bases, evaluation and Prompt Management as not supported, so labs use Nova Lite for knowledge-base generation, Prompt Management and evaluations, and Nova Micro/Nova Lite as evaluation generators), Amazon Ergo-1.0 (open-weight, 1 Dec 2026, coding and agents, us./global. only), Titan Text Embeddings V2, Nova Multimodal Embeddings. Other providers include Anthropic Claude, OpenAI GPT and gpt-oss, Meta Llama, Mistral AI, DeepSeek, Qwen, Cohere, Google Gemma, Moonshot Kimi, MiniMax, NVIDIA, Writer, xAI, Z.ai. Don't list current flagship model versions in lessons; say 'check the catalog'.",
        "Agents (Dec 2026): Amazon Bedrock Agents is now 'Bedrock Agents Classic', in maintenance mode, closed to new customers from 30 July 2026: accounts without Bedrock Agents use in the past 12 months get AccessDeniedException on CreateAgent and InvokeInlineAgent; no new features; model list frozen; no end-of-life date; Knowledge Bases and Guardrails unaffected. AWS recommends AgentCore: the managed harness (GA; config-based; model, system prompt, tools, skills, memory; isolated microVM per session with filesystem and shell; tools via AgentCore Gateway, MCP servers, built-in Browser and Code Interpreter, inline functions for return of control; any Bedrock, OpenAI, Gemini or LiteLLM model; versions and endpoints; no separate harness charge; powered by Strands Agents; can export to Strands code) or code-defined agents on AgentCore Runtime (Strands, LangGraph, CrewAI, LlamaIndex, OpenAI Agents SDK, Claude Agent SDK, Google ADK). AgentCore services: Harness, Runtime, Memory, Gateway, Identity, Code Interpreter, Browser, Observability, Evaluations, Optimization, Policy (Cedar-compatible policy language, or natural language; enforced at Gateway on every tool call), Registry, Payments. AgentCore CLI: `npm install -g @aws/agentcore` (Node.js 20.12+, Python 3.10+, uv); `agentcore create --name X --template empty` then `agentcore add harness --name Y --model '{"bedrockModelConfig":{"modelId":"..."}}' --system-prompt '...'` (the interactive wizard offers config-based harness; `--template agent-python-strands` for code); `agentcore deploy` (CDK bootstrap on first run), `agentcore status`, `agentcore invoke --harness X --session-id ID --prompt '...'` (session IDs 33–100 characters; no actor flag in the CLI), `agentcore dev --mode browser`, `agentcore logs`, `agentcore traces`; tear down with `agentcore remove all --yes` then `agentcore deploy --yes`. The harness CLI default model is a Claude model (needs the Anthropic first-time-use form); labs set a low-cost Nova model explicitly and tell learners how to fall back if the model is refused. Do NOT teach creating a Bedrock Agents Classic agent as a lab step. The older Python `bedrock-agentcore-starter-toolkit` is replaced by the npm CLI.",
        "Knowledge Bases (Dec 2026): two types, Bedrock Managed Knowledge Base (recommended by AWS; managed ingestion, datastore, built-in embeddings and reranking at no extra cost, smart multimodal parsing, agentic retrieval, 7 connectors S3/SharePoint/Confluence/Web Crawler/Google Drive/OneDrive/Custom, ACL-aware retrieval, AgentCore Gateway integration, AgentCore Observability; billed mainly by data stored and retrieval calls, check pricing) and customer-managed (choose vector store: Amazon S3 Vectors, OpenSearch Serverless, Aurora PostgreSQL pgvector, Neptune Analytics GraphRAG, partners; parsing default, foundation model or Bedrock Data Automation; chunking default, fixed-size, hierarchical, semantic, none, custom Lambda; S3 and Custom connectors; structured data with Redshift). Same Retrieve/RetrieveAndGenerate APIs (bedrock-agent-runtime). OpenSearch Serverless bills hourly while it exists.",
        "Guardrails: content filters (hate, insults, sexual, violence, misconduct) and prompt attack filter; Classic tier (English, French, Spanish) and Standard tier (60+ languages, needs cross-Region inference); denied topics; word filters; sensitive information filters (mask or block, regex); contextual grounding (grounding and relevance); Automated Reasoning checks (English US only, no streaming, selected Regions, not a prompt-injection defence; policy refinement workflows added June 2026). ApplyGuardrail API; guardrailConfig in Converse; guardContent blocks; IAM condition key to require a guardrail. Evaluations: programmatic, LLM-as-a-judge (custom metrics allowed), human with your own team, RAG evaluation (retrieve-only or retrieve-and-generate), bring your own responses. Customisation: supervised fine-tuning, reinforcement fine-tuning (Dec 2025, Nova 2 Lite first), distillation, continued pre-training on some models; on-demand deployment or Provisioned Throughput; Custom Model Import.",
        "Labs: the learner's own AWS account in us-east-1, the console and AWS CloudShell (preinstalled AWS CLI, Python 3 and boto3; home folder persists); Python scripts are given in full in each guide; Node.js for the AgentCore CLI may need nvm in CloudShell. The project is the fictional Ridgeway Gear help desk (never a real company). Each lab states what it costs in plain terms (cents) and ends with clean-up; resources reused by later labs say so, and the final lab deletes everything. Never put keys or secrets in files; CloudShell uses the console session's credentials.",
        "Reused library lessons keep their videos, whose renderer jobs have course_title \"\" (checked 23 Dec 2026): aws-ai.04, .05, .06, .08, .09, core-ai.03, .05, .06, .07, .08, .09, .10, .11, .12, core-ai-risk.02. Not reused: aws-ai.07 (it presents Bedrock Agents as an open option, which is no longer true for new accounts) and core-ai-risk.04 (its job names another course). Course lessons may say 'next, we'll look at ...' by topic and should add Bedrock depth rather than repeat the reused lessons.",
    ],
    "source": "planned in a Claude session from the AWS documentation (23 Dec 2026); content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
