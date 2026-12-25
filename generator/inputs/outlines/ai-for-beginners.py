"""The planned outline of AI for Beginners (wm-lms TRACKER OC2, old-course rebuild).

The old course (38 lessons with YouTube videos) is rebuilt the new way (owner, 24-25 Dec 2026): same topic, audience
and roughly the same section and lesson order, written fresh for December 2026. Planned and written in a Claude
session (no API key), in the generator's formats and saved with tools/ingest_answers.py. Shared library lessons
(core-ai.*, core-ai-risk.*, python.31/.32) are reused where they fit and keep their videos. Run once to write
courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title):

    python3 generator/inputs/outlines/ai-for-beginners.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "ai-for-beginners"

BROWSER = "your web browser, with free accounts on two or more AI assistants (ChatGPT, Claude, Gemini or Microsoft Copilot)"
COLAB = ("Google Colab in your browser (free), with a free Gemini API key from Google AI Studio kept in Colab Secrets; "
         "no card needed")
N8N_WHERE = "n8n (n8n Cloud free trial or self-hosted) in your browser, with a free Gemini API key from Google AI Studio"
CODESPACE = "a GitHub Codespace on your own new repository (free monthly allowance), with Python, uv and Node.js ready"


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers,
            "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def R(ref, title):
    """A shared library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video; the renderer never draws a course name (P10-41), and its narration names no course."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=BROWSER, ui="90%", env="browser"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


NOTHING = "Nothing to clean up. Keep your notes document: later labs add to it."
KEEP_NB = "Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them."

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Getting started",
    "lessons": [
        L("Learning AI from zero: what you will be able to do", 5,
          "Describe what you will be able to do with AI by the end, how the lessons, labs and quizzes fit together, and set up a simple way to learn.",
          ["no maths and no coding needed to start: the first half works entirely in a web browser, the second half adds a little Python in ready-made notebooks",
           "the road map: how AI works, prompting, AI for everyday work, no-code assistants and automation, Python and AI APIs, chatting with your own documents (RAG), agents, tools and MCP, then safety, privacy and careers",
           "how each section works: short video lessons, a hands-on lab with most of them, and a 10-question quiz with explained answers",
           "what you need: a computer with a modern browser, free accounts on two AI assistants, later a free Google account for Colab and a free GitHub account; no card for any lab",
           "a learning habit that works: watch, then do the lab the same day, keep one notes document of your best prompts and what went wrong",
           "a rule for the whole course: AI is a fast, confident assistant that can be wrong, so you stay the one who checks"],
          "a road map drawn as nine stops from 'How AI works' to 'Safety and careers', with a browser icon on the first half and a notebook icon on the second; then a loop: watch, lab, quiz, notes.",
          analogy="Learning AI is like learning to drive: you don't need to build the engine, but you do need to know the controls, the rules of the road and when to brake."),
        L("The four AI assistants to start with: ChatGPT, Claude, Gemini and Microsoft Copilot", 6,
          "Choose and set up a general AI assistant, know what the free plans give you, and change the settings that matter for privacy.",
          ["the four big general assistants in December 2026: ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google) and Microsoft Copilot; all have a free plan with daily limits and paid plans with more use and stronger models",
           "what they share: chat, file and image upload, web search, voice, projects or custom assistants; what differs: writing style, limits, which apps they connect to (Google Workspace, Microsoft 365) and privacy defaults",
           "models change every few months, so learn the skills, not one product; having two assistants lets you compare answers and check one against the other",
           "settings to change on day one: whether your chats may be used to improve the models (a setting in each app), chat history and memory, and temporary or incognito chats to keep a chat out of your history and memory (still not for confidential data)",
           "never paste passwords, card numbers, client data or anything confidential into a consumer AI app; work accounts on business plans have different, stricter terms",
           "free limits and features change often: check each app's current plan page rather than trusting a video or a blog post"],
          "four assistant cards side by side with the same prompt typed into each; a 'settings' panel zooms in on the 'improve the model for everyone' switch and a temporary chat toggle.",
          analogy="Picking an assistant is like picking a phone: they all call, text and take photos; the differences matter less than learning to use one well."),
    ],
    "labs": [
        LAB("Lab: Set up two AI assistants and compare one prompt", 2, 15,
            ["Create or sign in to free accounts on two assistants of your choice (for example ChatGPT and Claude, or Gemini and Microsoft Copilot).",
             "In each one, open the data and privacy settings, decide whether your chats may be used for training, and find the temporary or incognito chat option.",
             "Create a notes document (Google Docs, Word or a plain text file) called 'AI notes' with a table: prompt, assistant, what was good, what was wrong.",
             "Send the same practical prompt from the guide to both assistants and record the differences in your table."],
            "Both assistants are set up with the privacy settings you chose, and your 'AI notes' table holds one prompt compared across two assistants.",
            NOTHING),
    ],
    "quiz": {"focus": [
        "What the course expects and needs (no maths, browser first, Python later)",
        "How lessons, labs and quizzes fit together",
        "The four main general AI assistants and who makes them",
        "What free plans of AI assistants usually include and limit",
        "Why learning skills beats learning one product",
        "Using two assistants to compare and check answers",
        "The training-data setting in AI assistants",
        "Temporary or incognito chats and when to use them",
        "What never to paste into a consumer AI app",
        "Why to check current plan pages instead of old videos or posts",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "How AI actually works",
    "lessons": [
        R("core-ai.01", "AI vs ML vs deep learning vs generative AI"),
        R("core-ai.02", "How an LLM writes answers: next-token prediction"),
        R("core-ai.03", "Tokens and context windows"),
        R("core-ai.04", "Training vs inference"),
        R("core-ai.05", "Hallucinations and how to catch them"),
    ],
    "labs": [
        LAB("Lab: See tokens and context limits for yourself", 3, 15,
            ["Open a free online tokenizer from the guide and paste three texts: an English sentence, the same sentence in Hindi or another language, and a few lines of code; record the token counts.",
             "Estimate how many pages of text a 200,000-token context window holds using the guide's rule of thumb.",
             "In one assistant, start a new chat, tell it three facts about a made-up project, chat about something else for a while, then ask for the facts back.",
             "Write in your notes why long chats drift and when to start a fresh chat with a short summary."],
            "Your notes record token counts for three texts, a page estimate for a large context window, and the result of the memory test with your conclusion.",
            NOTHING),
        LAB("Lab: Catch a hallucination and check the answer", 5, 15,
            ["Ask an assistant, with web search turned off where possible, three questions from the guide that tempt it to invent details (a made-up book, a precise statistic, a quote).",
             "Mark each claim in the answers as checked, wrong or unverifiable, using a search engine and the original sources.",
             "Ask the same questions again with web search on, or ask the assistant to say 'I don't know' when unsure, and compare.",
             "Add a five-point 'check before you trust' list to your notes."],
            "Your notes show at least one invented or unverifiable claim you caught, the improved answer, and your five-point checking list.",
            NOTHING),
    ],
    "quiz": {"focus": [
        "How AI, machine learning, deep learning and generative AI nest inside each other",
        "Predictive vs generative AI with examples",
        "Next-token prediction and why answers vary",
        "What a token is and why non-English text uses more tokens",
        "What a context window is and what happens when it fills up",
        "Training vs inference and whether chats change the model",
        "Why a model's knowledge has a cut-off date",
        "Why language models hallucinate",
        "Practical ways to catch a hallucination",
        "When to start a fresh chat",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Prompting that works",
    "lessons": [
        R("core-ai.06", "Prompt basics: the four-part prompt"),
        L("Few-shot prompting: show examples, get better results", 6,
          "Use one or more worked examples in a prompt to get output in exactly the style, format and judgement you want.",
          ["zero-shot (just the instruction), one-shot and few-shot (two to five examples) prompts; examples show what words alone struggle to describe: tone, length, format and edge cases",
           "a good example set: realistic, varied, including one tricky case, and clearly marked (for example 'Example 1: Input ... Output ...') so the model doesn't confuse examples with the real task",
           "the risk: the model copies surface details of the examples (the same length, the same words, the same answer every time), so vary them and keep them short",
           "worked example: sorting customer messages into complaint, question or praise with three labelled examples",
           "few-shot for style: paste two of your own past emails and ask for a new one in the same voice",
           "when to stop adding examples: if three good examples don't fix it, the instruction is unclear or the task needs splitting"],
          "a prompt builds up on screen: instruction, then three labelled examples, then the new input; the output snaps into the same format; a bad example set where every answer is 'complaint' is shown and fixed.",
          analogy="Few-shot prompting is like showing a new colleague three finished reports before asking for the fourth: they copy what they see."),
        L("Think step by step: reasoning models and when to ask for steps", 6,
          "Get more accurate answers on problems with several steps, by asking for the working or by choosing a reasoning model, and know when it doesn't help.",
          ["why multi-step problems go wrong: the model commits to an answer word by word, so a quick first guess can derail the rest",
           "chain-of-thought prompting: asking the model to work through the problem step by step before the final answer, which helps on maths, logic, planning and comparisons",
           "reasoning models (thinking modes in ChatGPT, Claude, Gemini and Microsoft Copilot) now do this on their own: they think before answering, take longer and use more of your limits",
           "when to use a thinking mode: multi-step maths, planning, tricky comparisons, code; when not to: quick facts, rewriting text, simple formatting",
           "ask for the working, then check it: a confident chain of steps can still contain a wrong step, so verify numbers with a calculator or spreadsheet",
           "a useful pattern: 'First list what you need to know, then solve, then check your answer against the question'"],
          "a word problem about a shop discount answered wrong in one line, then right with numbered steps; a toggle switches a chat to a thinking mode and a timer shows the extra seconds.",
          analogy="Asking for the steps is like asking a student to show their working: it catches the slip before the final answer."),
        L("Get tables and JSON from AI every time", 6,
          "Ask for output in a fixed structure (a table, a list or JSON) that you can paste into a spreadsheet or another tool without fixing it by hand.",
          ["why structure matters: structured answers are easier to scan, compare, paste into a spreadsheet and use in automations",
           "ask for the format explicitly: the columns of a table in order, or the exact JSON keys with an example; say what to do with missing values ('write unknown', not a guess)",
           "Markdown tables copy into Google Sheets, Excel and Word; JSON is the format automations and code read",
           "keep it consistent: give the same column names every time, ask for one row per item and no extra commentary",
           "check the result: count the rows, look for invented values in cells that should be 'unknown', and spot-check against the source",
           "in code, APIs can force JSON that matches a schema (structured outputs), which the Python section uses"],
          "a messy paragraph of five laptops' specs turning into a clean table with fixed columns, then into JSON with the same keys, then pasted into a spreadsheet."),
        L("Stop saying 'make it better': how to iterate with AI", 6,
          "Improve an AI answer in a few targeted rounds with specific feedback, instead of vague requests or starting over.",
          ["'make it better' gives the model nothing to aim at; specific feedback names what to change and why: shorter, for a different reader, a missing point, a wrong tone",
           "the loop: draft, review against your goal, give one to three specific changes, repeat; keep what works ('keep the opening, rewrite the last paragraph')",
           "ask the AI to critique its own draft against your criteria first, then revise; or ask it which questions it needs answered to do better",
           "branching: edit your earlier prompt instead of piling corrections into a long chat, and start fresh with a summary when the chat drifts",
           "save your final prompt in your notes as a reusable template, with the blanks marked",
           "know when to stop: when the remaining changes are faster to make by hand"],
          "a draft email on screen with three rounds of feedback; vague 'make it better' gives a random rewrite, specific feedback changes exactly the marked lines; the final prompt is saved as a template."),
    ],
    "labs": [
        LAB("Lab: Fix a weak prompt with the four parts and examples", 2, 15,
            ["Send the weak prompt from the guide ('write a post about our product') and save the answer in your notes.",
             "Rewrite it with the four parts (role, task, context, format) and compare the answer.",
             "Add three short examples of the tone you want (few-shot) and compare again.",
             "Save the best prompt in your notes as a template with the blanks marked."],
            "Your notes hold three versions of the prompt with their answers and a reusable template you would use again.",
            NOTHING),
        LAB("Lab: Get a table and JSON, then iterate to a final version", 5, 15,
            ["Paste the product notes from the guide and ask for a comparison table with the exact columns given; paste the table into a spreadsheet.",
             "Ask for the same data as JSON with fixed keys and 'unknown' for anything missing; check that no values were invented.",
             "Ask for a short recommendation for a given reader, then improve it in two rounds of specific feedback.",
             "Try one question in a thinking mode and in a normal mode, and note the difference."],
            "A spreadsheet holds the AI-made table with correct values, your notes hold valid JSON with 'unknown' where data was missing, and the final recommendation after two rounds of feedback.",
            NOTHING),
    ],
    "quiz": {"focus": [
        "The four parts of a good prompt",
        "Zero-shot vs few-shot prompting",
        "What makes a good set of examples",
        "The risk of the model copying surface details of examples",
        "When asking for step-by-step reasoning helps",
        "What reasoning (thinking) modes do and what they cost",
        "Asking for a table or JSON with fixed columns or keys",
        "Handling missing values in structured output",
        "Giving specific feedback instead of 'make it better'",
        "When to edit the earlier prompt or start a fresh chat",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "AI for everyday work",
    "lessons": [
        L("Summarise a long report with AI, and check the summary", 6,
          "Turn a long document into a summary for a specific reader, then check it against the source so you can trust it.",
          ["upload the file (PDF, Word, slides) instead of pasting; very long files may be cut or skimmed, so ask what the assistant could read",
           "a good summary request names the reader and purpose: 'a one-page brief for my manager: decisions needed, risks, numbers'",
           "ask for page or section references for each point, and quotes for key numbers, so you can check them",
           "known failure modes: missing what's in tables and charts, mixing up similar numbers, overweighting the first pages, inventing a conclusion the report doesn't make",
           "check: open the source at three referenced points, verify every number, and ask 'what important points did you leave out?'",
           "privacy: confidential reports belong only in tools your organisation approves"],
          "a 60-page PDF fanning out into a one-page brief; each bullet carries a page number tag; a magnifier checks one number against the page and flags a mismatch.",
          analogy="An AI summary is like a colleague's meeting notes: very useful, but you check the numbers before you forward them."),
        L("Write better emails and reports with AI", 6,
          "Use AI to plan, draft and polish emails and reports in your own voice, while keeping the facts and the final judgement yours.",
          ["start from your points, not from nothing: list the facts, the ask and the reader, then ask for a draft",
           "set tone and length explicitly: 'polite but firm, under 120 words, no jargon'; give a past email of yours as an example of your voice",
           "for reports: ask for an outline first, agree it, then draft section by section; keep your own data and conclusions",
           "polish: ask for a clarity edit, a shorter version, or a version for a different reader; ask it to flag claims that need a source",
           "watch for generic filler, over-formal phrasing and made-up details; read it aloud before sending",
           "be open about AI use where your workplace or school expects it"],
          "three bullet points and a reader card turn into a short email; a tone slider moves from casual to formal; a report outline expands section by section."),
        L("Analyse a spreadsheet with AI, and check the numbers", 7,
          "Upload a spreadsheet to an AI assistant, ask clear questions about it, get charts and formulas, and verify the results yourself.",
          ["assistants analyse uploaded CSV and Excel files by writing and running code behind the scenes, which is far more reliable than reading numbers in their head",
           "prepare the file: one header row, one table per sheet, clear column names, no merged cells",
           "ask specific questions: totals by month, top five products, growth rates, outliers; ask for a chart and the formula you can use in your own sheet",
           "check: ask it to show the code or steps, recompute one or two results yourself with a formula or a pivot table, and watch for rows it silently dropped",
           "AI inside the spreadsheet: Gemini in Google Sheets and Microsoft Copilot in Excel can write formulas and explain them",
           "don't upload personal or confidential data to a consumer app; anonymise first"],
          "a sales CSV uploaded, a question typed, the assistant showing a small code block, a bar chart appearing, and a pivot table in a spreadsheet confirming the same total."),
        L("Use AI on images and screenshots: read, extract and explain", 6,
          "Use an assistant's vision to read text from images, turn screenshots into tables, explain charts and error messages, and know where it fails.",
          ["modern assistants are multimodal: they accept images and screenshots and can read text, tables, charts and handwriting in them",
           "useful jobs: a photo of a receipt to a table, a screenshot of an error to an explanation, a chart to the key trend, a whiteboard photo to notes",
           "be specific: say what to extract and in what format, and crop to the part that matters",
           "failure modes: misreading small or blurry text, inventing values in unreadable cells, miscounting objects, misreading chart scales",
           "check extracted numbers against the image, especially totals and dates",
           "privacy: screenshots often contain names, emails and account numbers; crop or blur them first"],
          "a crumpled receipt photo becoming a three-column table; a screenshot of an error message with the cause highlighted; a blurry digit flagged as 'check this'."),
        L("Research with AI and real sources, and spot fake links", 7,
          "Use AI research features to find and summarise real sources, check every citation, and avoid made-up references.",
          ["a plain chat answers from memory and can invent sources; web search and deep research modes fetch real pages and cite them",
           "deep research (in ChatGPT, Gemini, Claude and others) runs many searches over several minutes and writes a cited report; it is a starting point, not the final word",
           "check every citation: open the link, confirm the page exists, says what the answer claims and is a trustworthy source; prefer original sources over blogs that copy them",
           "signs of a fake or weak reference: a link that doesn't open, a title that doesn't match, a real journal with an invented article, a quote you can't find on the page",
           "ask for sources from a specific kind of place (official documentation, government sites, peer-reviewed papers) and recent dates",
           "keep a source list with what each source supports"],
          "a cited answer with numbered links; each link is opened: two check out, one is a 404 and one says something different, and both get a red flag."),
        R("core-ai-risk.07", "Checking AI's work before you use it"),
    ],
    "labs": [
        LAB("Lab: Summarise a long report and check three claims", 1, 15,
            ["Download the public report named in the guide (a long PDF) and upload it to an assistant.",
             "Ask for a one-page brief for a named reader with page references for each point.",
             "Open the PDF at three referenced pages and check the claims and numbers; ask what was left out.",
             "Record in your notes what was right, what was wrong and how you would phrase the request next time."],
            "Your notes hold the brief, three checked claims marked right or wrong with page numbers, and your improved request.",
            NOTHING),
        LAB("Lab: Analyse a sales spreadsheet and verify the totals", 3, 15,
            ["Create the sample sales CSV from the guide and upload it to an assistant that can analyse files.",
             "Ask for total sales by month, the top five products and a chart; ask it to show its steps.",
             "Open the CSV in Google Sheets or Excel and recompute the monthly totals with a pivot table or SUMIFS.",
             "Ask the assistant for a formula you can paste into your sheet for one of the results, and test it."],
            "Your spreadsheet's own totals match the assistant's (or you found and noted the difference), and the AI-written formula works in your sheet.",
            "Delete the uploaded file from the assistant's chat or files area if you don't want it kept. Keep your spreadsheet."),
        LAB("Lab: Research a question and check every source", 5, 15,
            ["Pick a research question from the guide and run it in a web-search or deep-research mode.",
             "Open every cited link and mark it in your notes as supports the claim, does not support it, or broken.",
             "Ask a plain chat (search off) for five sources on the same question and check them the same way.",
             "Write a three-sentence answer of your own using only sources you verified."],
            "Your notes list every source with its check result, at least one weak or fake reference caught, and your own answer citing only verified sources.",
            NOTHING),
    ],
    "quiz": {"focus": [
        "Writing a summary request for a specific reader and purpose",
        "Checking an AI summary against the source",
        "Drafting emails and reports with AI while keeping your own voice and facts",
        "How assistants analyse spreadsheets by running code",
        "Preparing a spreadsheet so AI can read it well",
        "Verifying AI spreadsheet results with your own formulas",
        "Useful jobs and failure modes of AI on images and screenshots",
        "How web search and deep research modes differ from plain chat",
        "Signs of a fake or weak citation",
        "A routine for checking AI's work before you use it",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "No-code assistants and automation",
    "lessons": [
        L("Build a custom AI assistant with your own files (no code)", 7,
          "Create a custom assistant that answers from your own files and follows standing instructions, using the no-code tools in the main AI apps.",
          ["the no-code options in December 2026: custom GPTs and Projects in ChatGPT, Projects in Claude, Gems in Gemini, agents in Microsoft Copilot (Microsoft 365), and NotebookLM for answering only from your sources",
           "the three ingredients: standing instructions (who it is and how it answers), knowledge files (PDFs, documents, notes) and optional tools (web search, file analysis, image generation)",
           "good knowledge files: clean, current, clearly named, one topic per file; remove outdated versions so it doesn't mix them",
           "NotebookLM-style tools answer only from your uploaded sources and show citations, which makes checking easy",
           "sharing: a custom assistant can be private, shared by link or shared in a workspace; anyone who can use it can often get it to reveal its files, so never upload secrets",
           "limits: plans and features differ by app and change often; check the current help pages"],
          "a builder screen with three panels (instructions, knowledge files, tools) filling up for a 'Leave policy helper'; a question gets an answer with a citation pointing to page 4 of the policy PDF."),
        L("How to write instructions for a custom AI assistant", 6,
          "Write clear standing instructions for a custom assistant: its job, audience, rules, answer format and what to do when it doesn't know.",
          ["instructions are a job description: role, who it serves, what it covers and what it must not do",
           "rules that matter: answer only from the knowledge files for policy questions, cite the file and section, say 'I don't know, ask HR' when the files don't cover it",
           "format rules: length, tone, bullets or prose, language; give one short example answer",
           "conversation starters help users begin with good questions",
           "test before sharing: ten realistic questions including two it should refuse or hand off; fix the instructions and test again",
           "keep a version note: what you changed and why, so you can undo a change that made it worse"],
          "an instruction document builds up in labelled blocks (Role, Scope, Rules, Format, When unsure); a test sheet with ten questions gets ticks and two crosses that lead to an edited rule."),
        L("Automate your inbox with AI and n8n (no code)", 7,
          "Understand how a no-code workflow tool like n8n uses an AI step to sort incoming messages and draft replies, with a human checking before anything is sent.",
          ["workflow automation: a trigger (a new email or form entry) starts a chain of steps (nodes) that move data from app to app",
           "n8n is a workflow tool you can use in the cloud or run yourself; Zapier and Make are similar; Microsoft Power Automate fits Microsoft 365",
           "the AI step: send the message text to a chat model with instructions, and get back a category, a priority and a draft reply as structured fields",
           "routing: an If or Switch step sends each category somewhere different (a label, a spreadsheet row, a chat alert)",
           "keep a human in the loop: save drafts instead of sending, and review them; add rules for what the AI must never do",
           "costs and keys: each AI step uses tokens on your AI provider's key; connect apps through the tool's credentials store, never by pasting keys into steps"],
          "a workflow canvas: Email trigger → AI classify (category, priority, draft) → Switch → three branches (label, sheet row, draft for review); a 'never send automatically' sign on the last step.",
          analogy="A workflow is a sorting office: letters arrive, a clerk (the AI step) reads and labels each one, and conveyor belts carry them to the right desk."),
        L("No-code or code for AI: when to switch", 5,
          "Decide when no-code assistants and workflow tools are enough and when a small amount of Python gives you more control.",
          ["no-code wins when the job fits the app: personal productivity, a team assistant over documents, simple automations between popular apps",
           "signs you have outgrown it: you need custom logic, many records at once, exact control of prompts and models, testing, lower cost per request, or your own app",
           "code gives you the API directly: choose the model, set the system prompt and temperature, force structured output, loop over thousands of items",
           "you don't need to be a software engineer: a notebook in Google Colab and a few lines of Python are enough to start, and AI assistants help you write them",
           "a middle path: workflow tools have code steps, and code can call the same tools",
           "what comes next: Python basics, API keys, your first API call"],
          "a balance scale with no-code tools on one side and a notebook on the other; checklist items ('1,000 rows', 'custom logic', 'exact model') drop onto the code side and tip it."),
    ],
    "labs": [
        LAB("Lab: Build a custom assistant with instructions and files", 2, 15,
            ["Create the sample policy documents from the guide (a fictional company's leave and expenses policies).",
             "Create a custom assistant (a GPT, a Claude Project, a Gemini Gem or a NotebookLM notebook) and upload the files.",
             "Write instructions with role, scope, rules (cite the section; say 'ask HR' when unsure) and format.",
             "Test it with the ten questions in the guide, including two it should not answer from the files, and fix one instruction."],
            "Your assistant answers the policy questions with citations, hands off the two out-of-scope questions, and your notes record one instruction you changed and why.",
            "Keep the assistant private, or delete it in the app's assistant list if you don't need it."),
        LAB("Lab: Sort messages with an AI step in n8n", 3, 20,
            ["Start an n8n Cloud free trial (or run n8n yourself with Docker if you already have it) and create a workflow named 'Inbox sorter' with a Form trigger.",
             "Add a free Gemini API key from Google AI Studio as an n8n credential and add a Text Classifier (or Basic LLM Chain) node with the categories from the guide.",
             "Connect each Text Classifier category output to its own Edit Fields node with a label and a draft reply (with a Basic LLM Chain instead, route the categories with a Switch node).",
             "Submit the five sample messages from the guide through the form and check each route in the executions list."],
            "All five sample messages run through the workflow and land in the right branch with a sensible draft reply, and nothing is sent automatically.",
            "Deactivate the workflow. If you used the n8n Cloud trial, you can let it expire; delete the Gemini key in Google AI Studio only if you won't do the Python labs (they use it too).",
            where=N8N_WHERE),
    ],
    "quiz": {"focus": [
        "No-code custom assistant options in the main AI apps",
        "The three ingredients of a custom assistant",
        "Preparing good knowledge files",
        "Why not to upload secrets to a shared custom assistant",
        "Parts of good standing instructions",
        "Testing a custom assistant before sharing it",
        "Triggers, nodes and routing in workflow automation",
        "Keeping a human in the loop in AI automations",
        "Handling API keys in workflow tools",
        "Signs you have outgrown no-code tools",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Python and AI APIs",
    "lessons": [
        L("Python in 10 minutes for AI beginners", 9,
          "Read and run the small amount of Python the AI lessons use: variables, strings, lists, dictionaries, functions, loops and installing packages, in Google Colab.",
          ["Google Colab runs Python notebooks in your browser for free: code cells, text cells, run with Shift+Enter, nothing to install",
           "variables and types: text strings, numbers, True and False; f-strings to build prompts with values inside",
           "lists for many items, dictionaries for named fields (the same shape as JSON), and loops to do something for each item",
           "functions: def, parameters and return; calling a function you wrote and one from a package",
           "packages: pip install in a notebook cell, then import; reading an error message from the last line up",
           "use an AI assistant to explain or fix a line of code, then run it to check"],
          "a Colab notebook with cells running one by one: a variable, an f-string prompt, a list loop, a dictionary printed as JSON, a small function, and a red error message read from the bottom.",
          analogy="A notebook is a recipe card where each step can be cooked and tasted on its own before the next."),
        L("What is an API key, and how not to leak it", 6,
          "Explain what an API key is, get one for an AI provider, keep it secret in Colab Secrets or environment variables, and know what to do if it leaks.",
          ["an API is a way for programs to talk to a service; an API key is a password for your program that identifies you and is billed or rate-limited to you",
           "where keys come from: the provider's developer console (Google AI Studio for Gemini, the OpenAI platform, the Claude Console); some have a free tier with limits, others need credit",
           "never put a key in code, a notebook you share, a screenshot or a chat; store it in Colab Secrets, an environment variable or a .env file that is never committed",
           "what happens when keys leak: bots scan public GitHub repositories within minutes and run up bills or abuse your quota",
           "if a key leaks: revoke it in the console at once, create a new one, and check usage; deleting the commit is not enough",
           "limit damage: separate keys per project, spending limits or budget alerts where the provider offers them"],
          "a key icon moving from a console to a locked Colab Secrets panel; a second key pasted into code is pushed to a public repository and a bot grabs it; a big 'revoke and replace' button."),
        R("python.31", "Calling AI model APIs from Python: Anthropic and OpenAI SDKs"),
        L("System prompts, temperature and cost: AI API basics", 7,
          "Control a model through the API with a system prompt, messages, temperature and a token limit, and estimate what each call costs.",
          ["a request has a model name, a system prompt (standing instructions), a list of messages (user and assistant turns) and settings",
           "the API has no memory: to continue a conversation you send the earlier messages again, which is why long chats cost more",
           "temperature controls randomness: low (around 0 to 0.3) for extraction and facts, higher for brainstorming; reasoning models may fix or ignore it",
           "max output tokens caps the length and the cost; a cut-off answer reports a stop reason such as length or max tokens",
           "cost is input tokens times the input price plus output tokens times the output price; output usually costs more; the response's usage block gives the counts",
           "check the provider's current pricing page and free-tier limits instead of remembering numbers"],
          "a request drawn as a form (model, system, messages, temperature, max tokens); the temperature dial turns and three answers spread out; a usage block feeds a small cost calculator."),
        R("python.32", "Structured output and tool calling from Python"),
    ],
    "labs": [
        LAB("Lab: Run your first Python notebook and store a key safely", 2, 15,
            ["Open Google Colab, create a notebook named 'ai-beginners' and run the warm-up cells from the guide (variables, an f-string, a list, a dictionary, a function).",
             "Create a free Gemini API key in Google AI Studio.",
             "Add it to Colab Secrets as GEMINI_API_KEY, give the notebook access, and read it with google.colab.userdata without printing it.",
             "Run the guide's check cell that confirms the key is loaded by showing only its length."],
            "The warm-up cells run without errors, the key is in Colab Secrets (not in any cell), and the check cell prints only the key's length.",
            KEEP_NB, where=COLAB, ui="40%"),
        LAB("Lab: Make API calls with a system prompt, temperature and a token limit", 4, 15,
            ["Install the google-genai package and send your first prompt to a Gemini model from the notebook.",
             "Add a system instruction and compare answers at temperature 0 and 1.5 for the same prompt.",
             "Set a small maximum output length, see the answer cut off, and read the finish reason.",
             "Print the usage counts (input and output tokens) and estimate the cost with the illustrative prices in the guide."],
            "The notebook shows answers at two temperatures, a cut-off answer with its finish reason, and token counts with a cost estimate.",
            KEEP_NB, where=COLAB, ui="40%"),
        LAB("Lab: Extract clean JSON from invoices with a schema", 5, 15,
            ["Define a Pydantic model Invoice (vendor, invoice number, date, currency, total, line items) in the notebook.",
             "Send the three sample invoice texts from the guide with the model as the response schema and parse the results into Invoice objects.",
             "Add a check that the line items add up to the total and flag any invoice that fails.",
             "Save the results to a CSV file and open it."],
            "All three invoices parse into Invoice objects, the one with a wrong total from the guide is flagged, and the CSV holds one row per invoice.",
            KEEP_NB, where=COLAB, ui="40%"),
    ],
    "quiz": {"focus": [
        "Running code cells in Google Colab",
        "Lists, dictionaries and f-strings in prompts",
        "Reading a Python error message",
        "What an API key is and who pays for its use",
        "Where to keep an API key and where never to put it",
        "What to do when a key leaks",
        "The parts of a model API request",
        "Why the API has no memory between calls",
        "What temperature and max output tokens do",
        "Getting structured output that matches a schema",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Chat with your documents (RAG)",
    "lessons": [
        R("core-ai.11", "Prompting vs RAG vs fine-tuning"),
        R("core-ai.07", "Embeddings and vector search"),
        L("Chunking documents for AI search", 6,
          "Split documents into chunks that search well, choose a sensible chunk size and overlap, and keep the metadata you need for citations.",
          ["why chunk: a model's context and an embedding both work best on focused passages, and you only want to send the relevant parts",
           "chunk size trade-off: too small loses meaning, too big mixes topics and wastes tokens; a few hundred words is a common start",
           "split on structure first (headings, paragraphs, list items), then by length; add a small overlap so sentences on a boundary aren't lost",
           "keep metadata with every chunk: source file, page or section heading, date; it powers citations and filters",
           "clean the text: remove headers, footers and navigation; tables and scanned PDFs need special handling",
           "test it: look at a few chunks yourself and ask whether each could answer a question on its own"],
          "a policy document cut into chunks by heading, with overlap shown as a shaded band; each chunk gets a label (file, page, heading); a bad split through the middle of a table is shown and fixed."),
        R("core-ai.08", "RAG: answering from your own documents"),
    ],
    "labs": [
        LAB("Lab: Compare meanings with embeddings", 2, 15,
            ["In your 'ai-beginners' notebook, embed eight short sentences from the guide with a Gemini embedding model.",
             "Compute cosine similarity between every pair and show the closest pair for each sentence.",
             "Embed a question and rank the sentences by similarity to it.",
             "Write in a text cell one case where meaning matched without shared words, and one surprise."],
            "The notebook ranks the sentences for your question with the most relevant first, and your note records one meaning match without shared words.",
            KEEP_NB, where=COLAB, ui="40%"),
        LAB("Lab: Build a tiny RAG that answers with citations", 4, 20,
            ["Load the three sample policy pages from the guide, chunk them by heading with metadata (file and heading).",
             "Embed the chunks and write a search function that returns the top three chunks for a question.",
             "Send the question with the retrieved chunks and instructions to answer only from them and cite the heading; otherwise say you don't know.",
             "Ask the five test questions from the guide, including one the documents can't answer, and check each citation."],
            "Four answers cite the right heading, the unanswerable question gets 'I don't know', and each citation matches the chunk it came from.",
            KEEP_NB, where=COLAB, ui="40%"),
    ],
    "quiz": {"focus": [
        "Why you can't paste every document into a prompt",
        "Choosing between prompting, RAG and fine-tuning",
        "What an embedding represents",
        "How vector search finds similar meaning",
        "Why documents are split into chunks",
        "Chunk size and overlap trade-offs",
        "Metadata to keep with each chunk",
        "The retrieve, augment, generate steps of RAG",
        "Making a RAG answer cite its sources",
        "What a RAG system should do when the documents don't cover a question",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "AI agents, tools and MCP",
    "lessons": [
        R("core-ai.09", "Agents and tool calling"),
        L("AI tool calling step by step", 7,
          "Follow one tool call from start to finish: describing a tool, the model asking for it, your code running it and the model using the result.",
          ["a model can't do anything by itself; tool calling lets it ask your program to run a function, such as checking the weather, looking up an order or doing exact maths",
           "step 1: describe each tool with a name, a clear description and a JSON Schema for its parameters",
           "step 2: the model replies with a tool call (name and arguments) instead of text; step 3: your code checks the arguments and runs the function",
           "step 4: you send the result back and the model writes the final answer; it may call several tools or the same tool again",
           "this loop, repeated until the job is done, is an agent; set a maximum number of steps",
           "safety: your code decides what really runs; validate arguments, and ask a human before anything that changes data, sends messages or spends money"],
          "a four-step sequence diagram between user, model and your code: question, tool call get_order_status(order_id), function result, final answer; then a loop arrow with a step limit."),
        R("core-ai.10", "MCP in one picture"),
        L("Build your own MCP server in Python", 8,
          "Build a small MCP server in Python with the official SDK, expose a tool and a resource, and test it with the MCP Inspector and an AI app.",
          ["what you build: a server that offers tools (functions the AI can call), resources (data it can read) and prompts (ready-made templates) through the Model Context Protocol",
           "the official Python SDK's MCPServer class (from mcp.server import MCPServer; FastMCP was the 1.x name): create the server, decorate a function with @mcp.tool(), and its name, type hints and docstring become the tool's description and schema",
           "transports: stdio for a local server that an app starts on your computer, Streamable HTTP for a server other people reach over the network",
           "test with the MCP Inspector: list tools, call them with sample arguments and see the raw results before any AI is involved",
           "connect it to an MCP client such as Claude Desktop, an IDE or a coding agent through its config file",
           "keep it safe: expose only what is needed, validate inputs, and make read-only tools by default"],
          "a short Python file with @mcp.tool() on a function get_leave_balance; the Inspector lists the tool and runs it; a desktop AI app then calls it in a chat."),
        R("core-ai-risk.04", "Least privilege for agents"),
    ],
    "labs": [
        LAB("Lab: Let a model call your Python function", 2, 15,
            ["In your 'ai-beginners' notebook, write two Python functions from the guide: get_order_status(order_id) and convert_currency(amount, from_code, to_code) with a fixed rate table.",
             "Pass them as tools to a Gemini model and ask a question that needs one of them; print the tool call the model makes.",
             "Run the function, send the result back and print the final answer.",
             "Ask a question that needs both tools and add a limit of five tool calls."],
            "The notebook shows the model's tool calls with arguments, your functions' results and correct final answers, and the loop stops within five calls.",
            KEEP_NB, where=COLAB, ui="40%"),
        LAB("Lab: Build an MCP server and test it with the Inspector", 4, 20,
            ["Create a new GitHub repository named 'mcp-hello', open it in a Codespace and set up a project with uv and the official MCP Python SDK.",
             "Write server.py with two read-only tools from the guide (a leave-balance lookup and a word counter) and one resource.",
             "Start the MCP Inspector against your server, list the tools and call each one with sample arguments.",
             "Add input checks (an unknown employee id returns a clear error), run the Inspector again, then commit and push."],
            "The Inspector lists both tools and the resource, the tools return the expected results, the unknown id returns your clear error, and the code is pushed.",
            "Stop the Codespace; delete it and the repository if you don't want to keep them.", where=CODESPACE, ui="20%", env="codespaces"),
    ],
    "quiz": {"focus": [
        "The difference between a chatbot and an agent",
        "How a tool is described to a model",
        "Who actually runs a tool when a model asks for it",
        "The steps of one tool call from question to answer",
        "Why agents need a step limit",
        "What MCP standardises and why it helps",
        "Tools, resources and prompts in an MCP server",
        "stdio vs Streamable HTTP transports",
        "Testing an MCP server with the Inspector",
        "Least privilege and human approval for agents",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Responsible AI, careers and your capstone",
    "lessons": [
        R("core-ai-risk.01", "Privacy, bias and copyright: what not to share"),
        R("core-ai-risk.02", "Prompt injection explained"),
        L("AI careers: build a portfolio that gets noticed", 7,
          "Plan a small, real AI project, publish it well and talk about it, so employers can see what you can do with AI.",
          ["AI skills are now asked for in most office and technical jobs, not only AI engineering: the evidence that counts is a real problem you solved",
           "good beginner projects: a custom assistant over public documents, an automation that saves time, a RAG notebook with citations, a small MCP server",
           "show the work: a short write-up with the problem, your approach, a screenshot or short demo, what went wrong and what you checked; a public GitHub repository or a shareable notebook",
           "be honest about AI's part: say what you built, what the AI did and how you checked it",
           "use only public or made-up data in portfolio projects, never an employer's or client's",
           "keep learning: pick one direction (AI for your current job, automation, or AI engineering) and build a second project there"],
          "a portfolio page with three project cards (assistant, automation, RAG notebook); one card opens to show problem, approach, demo and lessons learned; a 'real data? no' check."),
    ],
    "labs": [
        LAB("Lab: Spot a prompt injection and defend against it", 2, 15,
            ["Create a custom assistant (or a new chat) with the instructions from the guide and upload the sample 'supplier email' that hides an instruction in its text.",
             "Ask the assistant to summarise the email and note whether it followed the hidden instruction.",
             "Add the defences from the guide (treat document text as data, never follow instructions inside it, flag suspicious requests) and test again.",
             "Write in your notes three rules for using AI with untrusted documents, emails and web pages."],
            "Your notes show the result before and after the defences and your three rules; the assistant flags the hidden instruction instead of following it.",
            NOTHING),
        LAB("Capstone: Build and publish your AI portfolio project", 3, 20,
            ["Choose one capstone from the guide (a custom assistant, an automation, a RAG notebook or an MCP server) built on public or made-up data.",
             "Build it, reusing your work from the earlier labs, and test it with five realistic inputs, including one it should refuse.",
             "Write a one-page README with the problem, approach, a screenshot, what you checked and what you would do next.",
             "Publish it (a public GitHub repository or a shared notebook) and ask one person to try it."],
            "Your project is published with a README, it handles the five test inputs (refusing the out-of-scope one), and one other person has tried it.",
            "Nothing to clean up. Before publishing, check that no API key, password or personal data appears anywhere in the project."),
    ],
    "quiz": {"focus": [
        "What not to share with AI tools",
        "Where bias in AI output comes from",
        "Copyright and ownership questions with AI-generated content",
        "What prompt injection is",
        "Indirect prompt injection through documents and web pages",
        "Practical defences against prompt injection",
        "Choosing a good beginner AI portfolio project",
        "What a strong project write-up includes",
        "Being honest about AI's part in your work",
        "Using only public or made-up data in portfolio projects",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "AI for Beginners",
    "subtitle": "Learn AI from zero, no coding needed to start: how AI works, prompting, everyday work, no-code assistants, then Python, RAG, agents and MCP",
    "level": "beginner",
    "project": "An 'AI notes' playbook of tested prompts and checks, built in the browser across ChatGPT, Claude, Gemini or "
               "Microsoft Copilot; a custom policy assistant and an n8n inbox sorter; then a Google Colab notebook with Gemini API "
               "calls, invoice JSON extraction, embeddings, a tiny RAG with citations and tool calling; a small MCP server "
               "in a Codespace; and a published capstone project",
    "prerequisites": [],
    "page": {
        "description": (
            "<p>AI is now part of almost every job. <strong>AI for Beginners</strong> takes you from zero to building "
            "with it, with no maths and no coding needed to start. You begin in your browser with ChatGPT, Claude, "
            "Gemini and Microsoft Copilot: how AI actually works, prompting that works, and using AI for real everyday work "
            "(summaries, emails, spreadsheets, images and research), always checking what it gives you. Then you "
            "build no-code assistants and automations, and, with ready-made Google Colab notebooks, call AI APIs in "
            "Python, chat with your own documents (RAG), and build simple agents with tools and your own MCP "
            "server.</p><p>Each section has short video lessons, hands-on labs with full written guides, and a "
            "10-question quiz with explained answers. Every lab uses free plans and free tiers, so you need no card. "
            "Updated for December 2026.</p>"
        ),
        "highlights": [
            "How AI really works: tokens, context windows, training vs inference and hallucinations",
            "Prompting that works: the four-part prompt, examples, step-by-step reasoning, tables and JSON",
            "AI for everyday work: summaries, emails, spreadsheets, images and research you can check",
            "No-code custom assistants and an AI inbox automation in n8n",
            "Python and AI APIs in Google Colab: keys kept safe, structured output and costs",
            "Chat with your own documents (RAG), tool calling, MCP and your own MCP server",
            "Privacy, bias, copyright and prompt injection, plus a portfolio capstone",
            "19 hands-on labs on free plans, no card needed",
        ],
        "who_this_is_for": [
            "Complete beginners who want to use AI well at work or in study",
            "Office, business and creative professionals who want reliable results from AI assistants",
            "Students and career changers who want a first step towards building with AI",
        ],
        "prerequisites": [
            "No coding or maths needed to start; the Python lessons begin from zero",
            "A computer with a modern web browser",
            "Free accounts: two AI assistants, a Google account (Colab and Google AI Studio) and GitHub for the MCP lab",
        ],
        "learning_outcomes": [
            "Explain how large language models work, and why they make things up",
            "Write prompts that get reliable, well-formatted answers, and improve them in a few rounds",
            "Use AI for summaries, writing, spreadsheets, images and research, and check the results",
            "Build a custom assistant over your own files and an AI automation with a human in the loop",
            "Call an AI API from Python with safe key handling, structured output and cost awareness",
            "Build a small RAG system that answers from documents with citations",
            "Explain agents, tool calling and MCP, and build a simple MCP server",
            "Use AI responsibly: privacy, bias, copyright and prompt injection",
        ],
        "seo_title": "AI for Beginners Course: Learn AI From Zero (No Coding Needed)",
        "seo_description": "Learn AI from zero: how AI works, prompting, AI for everyday work, no-code assistants, Python APIs, RAG, agents and MCP, with 19 hands-on labs.",
        "tools": ["ChatGPT", "Claude", "Gemini", "Microsoft Copilot", "n8n", "Google Colab", "Python", "GitHub Codespaces"],
    },
    "sections": S,
    "notes": [
        "Beginner course for non-technical learners first: explain each term the first time, plain words, short sentences, everyday examples (work emails, receipts, a shop, a leave policy). Name AI products as examples, never as endorsements; never invent prices, limits, benchmark numbers, version numbers or feature lists. Say 'check the current plan or pricing page' instead of quoting prices or limits; any prices in the labs are labelled illustrative. Never mention YouTube, Instagram, subscribing, comments, 'link in the description', 'free course', any personal brand or any other website than webmagicinformatica.com. No video names a course.",
        "Facts checked on 25 Dec 2026: the main general assistants are ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google) and Microsoft Copilot, each with a free plan and paid plans; all offer file upload, web search, voice, reasoning or thinking modes, deep research and custom assistants (custom GPTs and Projects in ChatGPT, Projects in Claude, Gems in Gemini, agents in Microsoft Copilot; NotebookLM answers only from your sources). Anthropic's current models are the Claude 5 family; OpenAI's API has GPT-6.x and GPT-5.6 models; Google has Gemini models. Don't state model ids or prices in narration: say 'a large model' or 'a small fast model' and name families only. The Gemini API has a free tier with rate limits through Google AI Studio keys (free-tier prompts may be used to improve Google's products: say so in the labs). The Python package is google-genai (from google import genai). MCP: the current specification is 2026-07-28 (stdio and Streamable HTTP transports; the old HTTP+SSE transport is deprecated); MCP is under the Agentic AI Foundation (Linux Foundation); the official Python SDK is the `mcp` package with MCPServer (from mcp.server import MCPServer; FastMCP was the 1.x name); the MCP Inspector runs with npx @modelcontextprotocol/inspector.",
        "Labs: sections 1-5 run in the browser on free plans (the n8n lab uses the n8n Cloud free trial or a self-hosted n8n). Sections 6-8 use one Google Colab notebook 'ai-beginners' with a free Gemini API key in Colab Secrets (GEMINI_API_KEY, read with google.colab.userdata), the google-genai package and Pydantic; illustrative prices only. The MCP lab (08-2) uses a GitHub Codespace on the learner's new repository 'mcp-hello' with uv and the `mcp` package. Each guide gives complete code and sample data (fictional company 'Northwind Leaf', its leave and expenses policies, invoices and sales CSV created in the guide). No card or paid account is needed.",
        "Reused library lessons (core-ai.01-.11, core-ai-risk.01/.02/.04/.07, python.31/.32) keep their videos; their narration names no course. New lessons are course-only and may say 'next, we'll look at ...' by topic; no video names the course.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 24-25 Dec: old-course rebuild, no API key)",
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
