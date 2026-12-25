"""The planned outline of Prompting for Professionals (wm-lms TRACKER OC1, old course rebuild).

One of the five old courses that played YouTube videos (owner, 24 Dec 2026: rebuild them the new way; 25 Dec: "Yes to
all"). The topic, audience and roughly the section and lesson order are the old course's (three parts: the method, by
role, your prompt kit); everything is written fresh in a Claude session (no API key), updated to December 2026, and
saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml and the lesson and lab meta files
(re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/ai-at-work-prompting-for-professionals.py

All lessons are course-only (`<slug>.NN`): the course is for non-technical professionals and no shared library lesson
fits. The course stays paid at its current price (FP-00).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "ai-at-work-prompting-for-professionals"

WHERE = ("any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot (a free account is "
         "enough; use the one your company has approved if it has one), with the made-up practice material in the guide")


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers,
            "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup="Nothing to clean up. Keep the chat and your notes: the next lab builds on them."):
    return {"title": title, "env": "browser", "where": WHERE, "ui_share": "100%", "minutes": minutes,
            "after_lesson": after_lesson, "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "The method: brief, show, refine, check",
    "lessons": [
        L("Start here: getting real work out of AI", 4,
          "Say what the course teaches, which AI assistants work for it, and how to practise each lesson safely.",
          ["who this is for: people who already use ChatGPT, Claude, Gemini or Microsoft Copilot a little and find the answers generic or untrustworthy",
           "the promise: one method for any task (brief, show, refine, check), then worked examples for six roles, then a personal prompt kit you keep",
           "any of the big assistants works; the free tiers are enough for every lab; if your company has approved one, use that one",
           "the course is vendor-neutral: menus and model names change every few months, the method does not",
           "how to study: watch, read the notes, try the prompt on a made-up example, do the lab, take the quiz",
           "the one safety rule from day one: practise with made-up material, and never paste real customer, employee or company data into a tool your company has not approved"],
          "a title card; the path as three stops (the method, by role, your kit); four assistant names side by side; a 'made-up data only' rule card.",
          analogy="Learning to brief AI is like learning to brief a capable new colleague: the skill carries over to every tool they might use."),
        L("Why AI gives you generic answers", 6,
          "Explain why a short prompt produces an average answer, and spot the missing details in a one-line request.",
          ["a language model predicts a likely answer from patterns; every gap in your prompt is filled with the most typical guess",
           "a one-line prompt gets the answer that fits anyone, so it fits nobody well",
           "what only you know: who it is for, what it is for, what has already happened, what good looks like, what to avoid",
           "the fix is not longer prompts or magic phrases; it is the right details",
           "the new-colleague test: if a capable new colleague would need to ask you questions first, so does the AI",
           "a quick habit: ask the AI what it would need to know to do the task well for your situation",
           "modern assistants are better at guessing, and some remember past chats, but they still cannot know today's specifics unless you say them"],
          "the same one-line request answered twice: a bland generic answer and a specific one after context is added; a gap diagram with question marks; the new-colleague test card.",
          analogy="Asking a stranger to 'write a nice email' gets you a greeting card. Telling them who it is for and why gets you your email."),
        L("Brief AI like a new colleague: the briefing card", 7,
          "Write a prompt with the six parts of the briefing card: role, context, task, audience, format and limits.",
          ["the briefing card: role, context, task, audience, format, limits",
           "role: who the AI should act as, and which expertise it should bring",
           "context: the situation, background, what has happened and why the task matters now",
           "task: one clear verb and outcome; split big jobs into steps",
           "audience: who will read it and what they already know; the part most people leave out",
           "format: length, structure, headings or table columns, tone",
           "limits: what not to do, what not to invent, and what to write when information is missing (for example 'write [CHECK] instead of guessing')",
           "worked example: a weekly team update rewritten from a lazy prompt to a full brief",
           "you rarely need all six parts at length; context and audience change the answer most"],
          "the six-part card building up line by line; a lazy prompt and the full brief side by side; the two outputs compared.",
          analogy="A briefing card is the checklist a good manager runs through before handing work to someone new."),
        L("Show it what good looks like: examples, templates and formats", 6,
          "Use one or two examples, a template or a named format to get output in exactly the style and shape you need.",
          ["one or two good examples teach a style better than any list of adjectives like 'professional but friendly'",
           "say what to copy and what not to copy: 'match the length, tone and structure, not the content'",
           "templates with placeholders give you the same structure every time",
           "named formats: headings, bullet limits, a table with named columns, a subject line plus three paragraphs",
           "label the parts of the prompt (Example 1, Example 2, New task) so the AI does not mix them up",
           "a bad example teaches bad habits: pick examples you would be happy to send",
           "worked example: two past client updates used as examples for a new one"],
          "a prompt with labelled example blocks; an output that copies structure but not content; a table format specified column by column.",
          analogy="Showing an example is like handing a tailor a shirt that fits: faster and more precise than describing the fit in words."),
        L("Give it your material: documents, files and long inputs", 6,
          "Attach or paste documents and data the right way, and ask questions that stay anchored to them.",
          ["AI answers far better from your material than from its general knowledge: notes, reports, emails, spreadsheets, PDFs",
           "attach files or paste text; mark where pasted material starts and ends (for example with headings or quotation marks)",
           "put the material first and the question after it, and say 'use only the material above'",
           "ask it to quote or point to the part of the document each claim comes from",
           "long documents: ask for a structured summary first, then ask detailed questions",
           "spreadsheets and exports: say what each column means and what you want calculated; check the numbers yourself",
           "what not to upload: confidential, personal or customer data unless your company has approved the tool and the use",
           "worked example: messy meeting notes turned into a decision and action list, anchored to the notes"],
          "a prompt with a delimited material block and the question after it; an answer with quoted sources; an 'approved tools only' warning card.",
          analogy="Giving AI your documents is like giving a new colleague the project folder instead of asking them to guess what is in it."),
        L("Let AI interview you, then edit together", 6,
          "Have the AI ask you questions before it drafts, then improve the draft with specific feedback and a critique.",
          ["when you are not sure what to include, ask the AI to interview you first: one question at a time, a set number of questions",
           "ask it to summarise your answers so you can correct them before any drafting starts",
           "edit together with specific feedback: what to change, why, and 'keep everything else the same'",
           "ask for a critique before a rewrite, so you choose which points get fixed",
           "ask for two or three options when the wording matters, then combine the best parts",
           "start a fresh chat when a long conversation drifts or carries old mistakes",
           "worked example: a difficult message to a client built through an interview, a draft, a critique and a revision"],
          "an interview chat with numbered questions; a critique list with ticks next to chosen fixes; before and after paragraphs.",
          analogy="It works like a good editor: asks the questions first, then marks up the draft with you."),
        L("Thinking modes, research and agents: picking the right tool for the task", 6,
          "Choose between a quick answer, a thinking (reasoning) mode, a research mode and an agent, and brief each one well.",
          ["by late 2026 the main assistants offer several modes: a fast default, a thinking or reasoning mode, a deep research mode that searches the web and writes a cited report, and agent features that take actions in a browser or apps",
           "fast mode for drafting, rewriting and short questions; thinking mode for analysis, planning, maths and tricky trade-offs",
           "thinking modes reason on their own: give the goal, the facts and the constraints, not step-by-step instructions on how to think",
           "research modes: say the question, the scope, the time period and the kind of sources you trust; then open and check the sources it cites",
           "agents and connectors (email, calendar, files): only connect what your company allows, and review every action before it is sent or saved",
           "names and menus differ by product and change often; look for the mode, not the brand name",
           "worked example: the same market question asked in fast mode and in research mode, and what changes"],
          "a four-column compare (fast, thinking, research, agent); a research brief card; a 'review before it acts' checkpoint.",
          analogy="It is like choosing between a quick hallway question, a sit-down working session and asking someone to go and research a report."),
        L("Check AI's work before you send it", 7,
          "Check an AI draft for wrong facts, invented details and weak spots before it reaches anyone else.",
          ["AI can sound sure and still be wrong; names, numbers, dates, quotes, links and policies are where it slips most",
           "ask it to list every name, number, date and claim, and say which came from your material and which it assumed",
           "check the claims that matter against the source yourself: open links, recalculate key numbers",
           "ask it to argue against its own draft: weak points, missing perspectives, what the reader might misread",
           "watch for confident filler: invented statistics, made-up references, promises nobody approved",
           "the final read is yours: tone, audience, anything sensitive, and whether you would sign it",
           "you are responsible for what you send, whoever drafted it",
           "a short check-before-you-send list to use every time"],
          "an answer with claims highlighted and tagged 'from your notes' or 'assumed'; a checklist card; a red flag on an invented statistic.",
          analogy="Treat an AI draft like work from a fast, keen intern: useful, but you check it before your name goes on it."),
    ],
    "labs": [
        LAB("Lab: Rewrite a lazy prompt with the briefing card", 3, 15,
            ["Run a one-line lazy prompt on the made-up weekly team notes the guide gives, and save the answer.",
             "Ask the AI what it would need to know to do the task well, and note the gaps it lists.",
             "Rewrite the prompt with the six parts of the briefing card, filling the gaps from the notes.",
             "Run the full brief in a new chat and compare the two answers against the guide's checklist."],
            "you have the lazy answer and the briefed answer side by side, and the briefed one names the right audience, uses the requested format and marks missing information instead of inventing it."),
        LAB("Lab: Interview, draft, critique and revise a difficult message", 6, 20,
            ["Start a new chat and ask the AI to interview you, one question at a time, about the made-up client situation in the guide.",
             "Correct its summary of your answers, then ask for a first draft that follows a format you name.",
             "Ask for a critique of the draft as the client would read it, and choose which points to fix.",
             "Ask for a revision that changes only the chosen points, and compare the first and final drafts."],
            "you have an interview summary, a first draft, a critique with your chosen fixes and a final draft where only those points changed."),
        LAB("Lab: Fact-check a summary against its source", 8, 15,
            ["Paste the made-up project report from the guide and ask for a one-paragraph summary for a director.",
             "Ask the AI to list every name, number, date and claim in its summary and tag each as from the report or assumed.",
             "Check each tagged claim against the report yourself and mark any that are wrong or invented.",
             "Ask for a corrected summary that uses only the report, and run the check-before-you-send list on it."],
            "every claim in the final summary traces to a line in the report, any assumed or wrong claim from the first version is listed with its fix, and the checklist is complete."),
    ],
    "quiz": {"focus": [
        "Why a one-line prompt produces a generic answer",
        "The new-colleague test for a prompt",
        "The six parts of the briefing card",
        "Which briefing-card parts change the answer most",
        "Telling the AI what to write when information is missing",
        "Using examples: what to copy and what not to copy",
        "Putting your material first and anchoring the question to it",
        "Interview first, then critique before rewrite",
        "Choosing between fast, thinking, research and agent modes",
        "What to check before you send an AI draft",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "The method at work: six roles",
    "lessons": [
        L("AI for managers and team leads: notes, updates and tough messages", 7,
          "Use AI to turn meeting notes into actions, write status updates and decision memos, and prepare difficult conversations.",
          ["meeting notes to a decision and action list with owners and dates, marked [CHECK] where the notes are unclear",
           "weekly status updates for different readers: the team, your manager, a senior leader",
           "one-to-one preparation: questions to ask and how to open, from a general description of the situation",
           "decision memos: options, trade-offs and a recommendation in a fixed format",
           "team announcements and difficult messages: tone first, then facts, then next steps",
           "describe people situations in general terms: no names, appraisals, health or personal details",
           "AI helps with structure and wording; judgement about people stays with you"],
          "messy notes becoming an action table; one update rewritten for three readers; a 'keep people details out' card.",
          analogy="AI is the note-taker and first drafter in the room; you are still the manager."),
        L("AI for sales and marketing: research, outreach and campaigns", 7,
          "Prepare calls, write follow-ups and outreach, and draft campaigns in your brand voice, with every claim checked.",
          ["call preparation from public information and your own notes: likely priorities, questions to ask, possible objections",
           "follow-up emails after a call, from your notes, with one clear next step",
           "objection handling: practise with the AI playing a sceptical buyer",
           "pipeline reviews from a CRM export: patterns, stalled deals and questions to ask (check every number)",
           "campaign briefs and posts in your brand voice, using two or three real past posts as examples",
           "repurposing a long piece (a webinar, a report) into an email, posts and a short summary",
           "check every fact about a real company and every claim about your product before it goes out; no invented statistics or customer names"],
          "a call-prep card; a follow-up email with one next step highlighted; one long article fanning out into four formats.",
          analogy="It is like having a researcher and a copywriter on call, but the customer relationship and the promises stay yours."),
        L("AI for HR and recruiting: job ads, interviews and policies", 7,
          "Draft inclusive job ads, structured interview questions, onboarding plans and policy summaries, keeping personal data out.",
          ["job ads from a rough brief: responsibilities, must-haves versus nice-to-haves, plain and inclusive wording",
           "ask the AI to flag biased, exclusionary or off-putting wording; your policy and local law still decide",
           "structured interview questions with what a strong answer looks like, the same for every candidate",
           "onboarding plans for the first 30, 60 and 90 days",
           "policy summaries and FAQs in plain language, checked against the real policy",
           "preparing a difficult conversation from a general description, without names or records",
           "candidate and employee data is personal data: keep CVs, appraisals and records out unless your company has approved the tool for that use",
           "AI should not make or rank hiring decisions on its own; people decide, and many places regulate automated hiring tools"],
          "a rough brief becoming a structured job ad; flagged phrases with suggested fixes; an interview scorecard; a personal-data warning card.",
          analogy="AI can lay out the interview kit; the people in the room still do the hiring."),
        L("AI for finance and analysts: explain, comment and check", 7,
          "Draft variance commentary, get spreadsheet formula help, compare scenarios and explain numbers to non-finance readers, then verify them.",
          ["variance commentary from a budget-versus-actual table: what moved, by how much and the likely reasons to confirm",
           "spreadsheet formula help: describe the columns and the result you want, ask for the formula and an explanation",
           "scenario comparisons: best, expected and worst cases laid out in a table with the assumptions stated",
           "explaining numbers to non-finance readers in plain language",
           "ask it to show its working step by step, and say which figures it calculated and which it copied",
           "AI can make arithmetic and reading errors with tables: recalculate every key number in the spreadsheet yourself",
           "keep unreleased financial results, payroll and customer financial data out of tools your company has not approved"],
          "a small budget table with variance arrows; a formula with its explanation; a three-scenario table; a 'recalculate before you send' card.",
          analogy="Use AI like a quick junior analyst: helpful with the first draft, never the final word on a number."),
        L("AI for teachers and trainers: lesson plans and quizzes", 6,
          "Plan lessons and workshops, write objectives, quizzes and rubrics, and adapt material for different levels.",
          ["lesson and workshop plans from a topic, an audience, a duration and the outcome you want",
           "learning objectives that say what learners will be able to do",
           "quizzes with explanations and plausible wrong options; check every answer yourself",
           "rubrics with clear levels for an assignment",
           "versions for different levels: simpler, more advanced, or for a different background",
           "check every fact, date and answer key before learners see it",
           "keep student and participant records out; anonymise work before asking for feedback ideas"],
          "a 60-minute plan as a timeline; a quiz question with its explanation; a rubric table; one paragraph at two levels.",
          analogy="AI is a tireless teaching assistant for preparation; the teaching and the marking judgement stay with you."),
        L("AI for customer support: calm replies, done safely", 6,
          "Draft calm replies to upset customers, summarise long threads, write escalation notes and build reply templates and FAQ articles.",
          ["replies to upset customers: acknowledge, explain what is known, say what happens next, in your company's tone",
           "thread summaries with a timeline, the customer's actual problem and what has been promised so far",
           "escalation notes for another team: facts, impact, what has been tried, what is needed",
           "reply templates and FAQ articles from your real resolved cases, with placeholders",
           "promise only what is confirmed: no new dates, refunds, discounts or policies the AI made up",
           "customer names, contact details and order histories stay out of tools your company has not approved; replace them with placeholders",
           "read every reply as the customer before you send it"],
          "an angry email and a calm reply with its three parts marked; a thread turned into a timeline; a 'confirmed promises only' card.",
          analogy="AI helps you stay calm on paper, but only the company can make promises."),
    ],
    "labs": [
        LAB("Lab: Turn messy meeting notes into actions and an update", 1, 15,
            ["Paste the made-up meeting notes from the guide and ask for a decision and action list with owner, task and due date, marking unclear items [CHECK].",
             "Ask for a short status update from the same notes for a senior leader, in a format you name.",
             "Check every owner, date and decision against the notes and correct anything the AI got wrong.",
             "Save the corrected action list and update in your notes."],
            "the action table has an owner and date (or [CHECK]) for every action, nothing in it is missing from or contradicts the notes, and the update fits the format and length you asked for."),
        LAB("Lab: Write variance commentary and check every number", 4, 20,
            ["Paste the made-up budget-versus-actual table from the guide and say what each column means.",
             "Ask for variance commentary for a non-finance manager, with the calculation shown for each line.",
             "Recalculate each variance yourself (on paper or in a spreadsheet) and mark any the AI got wrong.",
             "Ask for a corrected version that uses only your checked numbers and lists the reasons it assumed as questions to confirm."],
            "every variance in the final commentary matches your own calculation, assumed reasons appear as questions rather than facts, and the language suits a non-finance reader."),
        LAB("Lab: Reply to an upset customer and build a template", 6, 20,
            ["Paste the made-up complaint thread from the guide and ask for a timeline summary with what has been promised so far.",
             "Ask for a reply in the company's tone that acknowledges the problem, says what is confirmed and gives the next step, with no new promises.",
             "Check the reply against the thread and the guide's list of what is confirmed, and fix anything invented.",
             "Turn the final reply into a reusable template with placeholders for names, dates and order details."],
            "the reply promises nothing beyond the confirmed list, the timeline matches the thread, and the template has placeholders instead of any customer detail.",
            "Nothing to clean up. Keep the template in your notes for your prompt kit."),
    ],
    "quiz": {"focus": [
        "Turning meeting notes into actions without inventing owners or dates",
        "Keeping people details out of manager prompts",
        "Using past posts as examples for brand voice",
        "Checking facts about real companies and product claims",
        "Flagging biased wording in job ads and who decides",
        "Candidate and employee data in AI tools",
        "Verifying AI arithmetic on financial tables",
        "Checking quiz answers and anonymising student work",
        "Promising only what is confirmed in support replies",
        "Replacing customer details with placeholders",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Your prompt kit, used safely",
    "lessons": [
        L("Custom instructions and memory: brief the AI about you once", 6,
          "Set up custom instructions (personalisation) so every chat starts knowing your role and preferences, and manage what the assistant remembers.",
          ["custom instructions (called personalisation or preferences in some products) tell the assistant about you once: your role, your audience, your preferred style and format",
           "a good set of instructions is short and specific: who you are, what you usually need, how you like answers, what to avoid",
           "memory: some assistants can remember facts from past chats; you can view, edit or delete what they remember and turn it off",
           "temporary or incognito chats for one-off or sensitive questions that should not shape future answers",
           "check what your instructions and memory contain from time to time; remove anything outdated or sensitive",
           "work accounts may manage these settings centrally; follow your company's policy",
           "worked example: custom instructions for a sales manager, before and after"],
          "a settings card with the four parts of good instructions; a memory list with edit and delete icons; the same prompt answered with and without instructions.",
          analogy="Custom instructions are the 'about me' page you would give a new assistant on day one, so you don't repeat yourself every morning."),
        L("Projects, custom assistants and agents: standing briefs for repeated tasks", 7,
          "Set up a project or a custom assistant that holds the brief, examples and files for a task you repeat.",
          ["a project (in ChatGPT, Claude and others) keeps chats, files and standing instructions for one piece of work together",
           "custom assistants hold a fixed brief for one repeated task: GPTs in ChatGPT, Gems in Gemini, agents in Microsoft 365 Copilot; names and plans that include them change, so check the current help pages",
           "what goes into a standing brief: the briefing card for the task, one or two examples, the format, the limits and the check-before-you-send step",
           "test it on three real-style cases before you rely on it, and fix the brief, not each answer",
           "sharing with your team: only through the company's approved workspace, and with no confidential files that others should not see",
           "keep a version note: what you changed and why",
           "worked example: a 'weekly client update' project with two examples and a format"],
          "a project panel with instructions, files and chats; a standing-brief template; a test table with three cases and pass marks.",
          analogy="A project is a labelled folder with the instructions stapled to the front: anyone who opens it knows how the work is done."),
        L("Use AI safely at work: data, policy and approved tools", 7,
          "Decide what may and may not go into an AI tool at work, and use approved tools within your company's policy.",
          ["the main risks: confidential data leaving the company, personal data, wrong answers sent as fact, copyright and ownership questions, and over-reliance",
           "consumer and work versions differ: business and enterprise plans usually offer stronger data protection and admin controls, but check your company's agreement and settings",
           "a never-paste list: passwords and keys, customer and employee personal data, unreleased financial results, contracts and confidential plans, unless the tool and the use are approved",
           "anonymise: replace names, numbers and identifying details with placeholders before you paste",
           "laws apply: data-protection laws such as India's DPDP Act and the EU's GDPR, and AI-specific rules such as the EU AI Act; your company's policy turns them into rules for you",
           "be open about AI help where your company or the context expects it, and never pass off invented facts",
           "when unsure, ask: your manager, IT or the policy owner"],
          "a traffic-light card (fine, anonymise first, never); a placeholder swap on a sample email; a 'consumer versus work account' compare.",
          analogy="Treat an unapproved AI tool like a public notice board: write nothing there you would not pin up in the lobby."),
        L("Build and maintain your personal prompt kit", 6,
          "Build a small library of tested prompt templates for your own role, and keep it up to date.",
          ["a prompt kit: your custom instructions, five to ten tested templates for tasks you repeat, your check-before-you-send list and your never-paste list",
           "each template: a name, when to use it, the prompt with [SQUARE BRACKET] placeholders, an example of good output and a check step",
           "start from your most frequent tasks: the weekly update, the meeting summary, the reply you write every day",
           "test each template on two or three cases, then save the version that works",
           "store it where you work: a document, a notes app, or saved prompts in your approved assistant",
           "review the kit every month or two: models and features change, and so do your tasks",
           "the habits that last: brief, show, refine, check, every time"],
          "a kit page with four parts; one template card filled in; a review calendar reminder; the method's four words as the closing card.",
          analogy="A prompt kit is like a chef's recipe cards: tested once, used every day, adjusted when the ingredients change."),
    ],
    "labs": [
        LAB("Lab: Set up custom instructions and a project for a repeated task", 2, 20,
            ["Write custom instructions for your role using the guide's four-part template (made-up details are fine), and save them in your assistant's personalisation settings.",
             "Create a project (or a custom assistant) for one task you repeat, and add a standing brief with the briefing card, one example and a format.",
             "Test it on the three made-up cases in the guide, and note where the output misses.",
             "Improve the standing brief, not the individual answers, and run the three cases again."],
            "your instructions are saved, the project or custom assistant has a standing brief with an example and a format, and the second test round passes the guide's checks on all three cases.",
            "Keep the project for the next lab. If you used a work account, remove any made-up practice files you no longer need."),
        LAB("Lab: Build your personal prompt kit", 4, 25,
            ["Copy the prompt-kit template from the guide into a document or notes app.",
             "Add your custom instructions, the support template from the role labs and three templates for tasks you do every week, each with placeholders and a check step.",
             "Test each new template once with made-up details and record an example of good output.",
             "Add your never-paste list and check-before-you-send list, and set a reminder to review the kit."],
            "your kit has instructions, at least four tested templates (each with placeholders, an example and a check step), a never-paste list, a check-before-you-send list and a review date.",
            "Nothing to clean up. Keep your kit and review it every month or two."),
    ],
    "quiz": {"focus": [
        "What custom instructions should contain",
        "Viewing, editing and turning off memory",
        "When to use a temporary chat",
        "What a project or custom assistant holds",
        "Testing a standing brief and fixing the brief, not the answer",
        "Sharing custom assistants with a team safely",
        "Consumer versus work accounts and data protection",
        "Items on a never-paste list and anonymising",
        "Laws and company policy on AI use",
        "What goes into a personal prompt kit and how often to review it",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Prompting for Professionals",
    "subtitle": "Get specific, trustworthy work out of ChatGPT, Claude, Gemini and Copilot: one method, six roles, your own prompt kit",
    "level": "beginner",
    "project": ("A personal prompt kit the learner builds through the labs with made-up practice material: a lazy prompt "
                "rewritten with the briefing card, a difficult message drafted through an interview and critique, a "
                "fact-checked summary, an action list and update from meeting notes, checked variance commentary, a "
                "customer reply turned into a template, custom instructions and a project for a repeated task, and the "
                "final kit of tested templates with a never-paste list and a check-before-you-send list."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>You have tried ChatGPT, Claude, Gemini or Microsoft Copilot, and the answers feel generic, or you are not "
            "sure you can trust them. <strong>Prompting for Professionals</strong> shows you why, and gives you one "
            "method that works for any task and any assistant: brief the AI like a new colleague, show it what good "
            "looks like, give it your material, refine the draft together and check it before you send. It is updated "
            "for December 2026, including thinking and research modes, memory, projects and custom assistants.</p>"
            "<p>Then you see the method at work for managers, sales and marketing, HR and recruiting, finance and "
            "analysts, teachers and trainers, and customer support, and you finish by building your own prompt kit and "
            "a clear list of what never goes into AI at work. Each section has short video lessons, a 10-question quiz "
            "with explained answers and written labs that use made-up practice material. No coding, and a free account "
            "with any of the big assistants is enough.</p>"
        ),
        "highlights": [
            "One method for any task: brief, show, refine, check",
            "The briefing card: role, context, task, audience, format and limits",
            "Thinking modes, research modes and agents, and when to use each (December 2026)",
            "Worked examples for managers, sales and marketing, HR, finance, teachers and customer support",
            "Custom instructions, memory, projects and custom assistants for work you repeat",
            "Eight written labs with made-up practice material, and a personal prompt kit you keep",
        ],
        "who_this_is_for": [
            "Professionals who use AI assistants a little and want specific, reliable results",
            "Managers and team leads who want their team to use AI well and safely",
            "Anyone in sales, marketing, HR, finance, teaching or support who writes, summarises or analyses every day",
        ],
        "prerequisites": [
            "No coding or technical background needed",
            "A web browser and a free account with ChatGPT, Claude, Gemini or Microsoft Copilot (or your company's approved assistant)",
            "Some everyday writing or analysis work you would like to do faster",
        ],
        "learning_outcomes": [
            "Explain why AI gives generic answers and how to fix them",
            "Write prompts with the six parts of the briefing card",
            "Use examples, templates, formats and your own documents to control the output",
            "Draft through an interview, a critique and a revision instead of one long prompt",
            "Choose between fast, thinking, research and agent modes",
            "Check AI drafts for wrong or invented facts before they reach anyone",
            "Apply the method to management, sales and marketing, HR, finance, teaching and support tasks",
            "Set up custom instructions and projects, follow your company's AI rules and keep a tested prompt kit",
        ],
        "seo_title": "Prompting for Professionals: AI at Work Course",
        "seo_description": "Get specific, trustworthy work from ChatGPT, Claude, Gemini and Copilot: the briefing card, examples, checking, six roles and your own prompt kit.",
        "tools": ["ChatGPT", "Claude", "Gemini", "Microsoft Copilot"],
    },
    "sections": S,
    "notes": [
        "Non-technical, vendor-neutral course for working professionals in India and worldwide. No coding. Explain each term the first time. Name ChatGPT, Claude, Gemini and Microsoft Copilot as examples, never as endorsements, and treat them equally.",
        "Current state checked 25 Dec 2026, described qualitatively on purpose because menus, plan names and model names change every few months: the main assistants all offer file uploads, a fast default and a thinking (reasoning) mode, a deep research mode with cited sources, memory of past chats that the user can view, edit or turn off, temporary chats, custom instructions or personalisation, projects, and custom assistants (GPTs in ChatGPT, Gems in Gemini, agents in Microsoft 365 Copilot; Claude has projects). Agent features can act in a browser or connected apps. Vendor guidance agrees: give reasoning modes the goal and constraints rather than step-by-step 'think' instructions; put long material first and the question after it; examples steer style; write normally instead of in capitals. Never name model versions, prices, plan limits or which plan includes which feature: say 'check the current help pages'.",
        "Owner rules on wording: no references to the old brand, social media or video platforms, no calls to follow or sign up, and never call the course free (it is paid). Lessons are course-only but still follow the writer rules: no 'in this course', no lesson numbers. Laws named only generally (India's DPDP Act, the EU's GDPR, the EU AI Act) without dates or specific obligations.",
        "Labs are written guides with no video: each one includes its own made-up practice material inline (team notes, a client situation, a project report, a budget table, a complaint thread, test cases), with made-up companies and people (example names like Kavya Rao, Kestrel Supply Co.) and example.com addresses only. The steps work in any of the four assistants in a browser; where menu names differ, the guide says what to look for. No real customer or company data, and a reminder to use the company-approved tool at work.",
    ],
    "source": "planned in a Claude session (old course rebuild, OC1); content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
