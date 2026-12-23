"""The planned outline of Working With Customers: The Forward Deployed Engineer's Playbook (wm-lms BLUEPRINT, CB15-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats. Run once to write courses/<slug>.yaml and the lesson and lab meta files
(re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/working-with-customers-fde-playbook.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "working-with-customers-fde-playbook"

KIT = "a private `fde-playbook` folder of Markdown documents on your computer (or a private GitHub repository)"
PY = "your computer with Python 3 (or a free GitHub Codespace), plus your `fde-playbook` folder"


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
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


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=KIT, ui="85%", env="documents"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: what a Forward Deployed Engineer does",
    "lessons": [
        L("What a Forward Deployed Engineer does, and how the role differs from its neighbours", 6,
          "Describe the FDE role in one sentence and tell it apart from a software engineer, a solutions or sales engineer, a consultant and customer success.",
          ["an FDE is a software engineer who works directly with a customer to get the product working on that customer's real problem, data and systems, then brings what they learned back to the product team",
           "the role grew from Palantir's 'forward deployed' engineers and became common at AI companies (OpenAI, Anthropic, Cohere, Scale and others hire FDEs or similar customer-facing engineering roles) because enterprise AI only creates value once it is fitted to a customer's workflow",
           "neighbours: a product software engineer builds for many customers; a solutions or sales engineer helps win the deal with demos and architecture; a consultant is paid for advice and hours; customer success manages the relationship after go-live; the FDE writes production code for one customer and owns the outcome",
           "what job ads ask for, almost every time: direct customer work, strong coding (usually Python, often TypeScript), APIs and integrations with customer systems, LLM application work, discovery and scoping, clear communication including with executives, and feeding lessons back into the product",
           "what is different about the work: ambiguous problems, systems you don't own, travel or on-site time at many companies, and being judged on the customer's outcome rather than on tickets closed",
           "who this course is for: working developers and cloud or AI engineers moving into FDE, solutions or customer-facing engineering roles"],
          "a role map with five boxes (product engineer, solutions engineer, consultant, customer success, FDE) placed on two axes: 'writes production code' and 'works with one customer', with the FDE alone in the top-right corner.",
          analogy="A product engineer builds the car; an FDE is the engineer who travels with it to a customer's mountain road and makes it climb."),
        L("The FDE engagement lifecycle: from first call to handover", 6,
          "Name the stages of a customer engagement and what each stage must produce before the next one starts.",
          ["the lifecycle used through this course: discover, scope, access and integrate, build the pilot, measure, demo and read out, hand over, feed back to product",
           "the artefact each stage produces: discovery notes and a problem statement; a pilot scope document with success metrics and kill criteria; a data-flow diagram and security answers; a working prototype and an evaluation set; weekly status updates; an executive readout; a handover pack; product feedback",
           "why engagements fail: building before the problem is agreed, no baseline so value can't be shown, access arriving in week five, a champion who leaves, a demo that shows features instead of outcomes, a pilot nobody owns after the FDE leaves",
           "time shapes: a pilot is usually a timeboxed few weeks to a few months; the stages overlap, but skipping one shows up later as rework",
           "the running case in this course: Saffron Freight, a fictional Indian logistics company whose support team is buried in 'where is my shipment?' tickets, and you, an FDE at Aster AI, a fictional AI platform vendor"],
          "a horizontal lifecycle with eight stages, each with the document it produces underneath, and a feedback arrow from the end back to 'product'."),
        L("The FDE mindset: owning outcomes on someone else's turf", 5,
          "Apply four working habits that separate good FDEs: outcome ownership, writing things down, honesty about limits, and serving two masters well.",
          ["outcome over output: the customer cares that tickets get resolved faster, not that you shipped a RAG pipeline",
           "you serve two parties: the customer (make them successful) and your own company (protect the product, the relationship and the margin); when they conflict, say so openly rather than quietly building a one-off fork",
           "write everything down: decisions, assumptions, who agreed to what, and what you learned; memory is not a contract",
           "honesty about limits builds more trust than optimism: say 'not yet' or 'not with this approach' early, with a reason and an alternative",
           "you are a guest in their environment: follow their change process, security rules and working hours, and leave things cleaner than you found them",
           "common mistakes: saying yes to every request, going quiet when something breaks, and building what is technically interesting instead of what moves the metric"],
          "four habit cards (own the outcome, write it down, be honest about limits, serve both sides) with a short 'do' and 'don't' on each."),
    ],
    "labs": [
        LAB("Lab: Read real FDE job ads and map them to the lifecycle", 3, 20,
            ["Create the `fde-playbook` folder (or a private GitHub repository) with a `README.md` that says what it will hold: the documents you write in this course.",
             "Find three current Forward Deployed Engineer job ads on company career pages or a job board, and copy each one's responsibilities and requirements into `01-job-ads.md` with the link and the date you read it.",
             "Tag every line with a lifecycle stage (discover, scope, integrate, build, measure, demo, hand over, feedback) or a skill (coding, APIs, data, AI, communication), using the table in the guide.",
             "Write `01-skills-gap.md`: for each tag, rate yourself 1 to 3 with one piece of evidence, and pick the three gaps you will close during this course."],
            "`01-job-ads.md` has three tagged ads with links and dates, and `01-skills-gap.md` has a rating with evidence for every tag and three named gaps.",
            "None. Keep the folder: every later lab adds a document to it."),
    ],
    "quiz": {"focus": [
        "Telling an FDE apart from a solutions engineer, a consultant and customer success in a scenario",
        "Why AI companies hire FDEs: value appears only when the product fits a customer's workflow",
        "What job ads ask for most often (customer work, coding, integrations)",
        "Ordering the stages of an engagement",
        "Which document each stage should produce",
        "A common reason pilots fail, from a scenario",
        "Outcome versus output",
        "Handling a conflict between what the customer asks and what the product should become",
        "Why decisions and agreements must be written down",
        "Being a guest in the customer's environment (change process, security rules)",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Discovery: finding the real problem",
    "lessons": [
        L("Preparing for a discovery call: research, hypotheses and an agenda", 6,
          "Prepare a discovery call with background research, written hypotheses and a 45-minute agenda you can share in advance.",
          ["research before the call: the customer's business model, recent news and annual report, the team you will meet, what they already use, and what the sales team already promised (read the deal notes)",
           "write two or three hypotheses about the problem and how you will test each one; a hypothesis is something you could be wrong about",
           "an agenda sent in advance: goals of the call, introductions, their current process, pain points and numbers, constraints, next steps; ask them to bring someone who does the work every day",
           "roles on your side: one person leads, one takes notes; agree who answers pricing and contract questions (usually not the FDE)",
           "ask for artefacts before or after the call: sample tickets, screenshots, process documents, a sample data export with personal data removed",
           "common mistakes: arriving with a demo instead of questions, inviting only managers, no note-taker"],
          "a one-page prep sheet with four blocks: company facts, people, hypotheses, agenda, filled in for Saffron Freight."),
        L("Asking good discovery questions: open questions, numbers and the five whys", 7,
          "Run a discovery conversation with open questions, follow-ups that get to numbers, and 'why' chains that reach the root problem.",
          ["open questions first ('walk me through what happens when a customer emails about a late shipment'), then narrow ones to confirm",
           "get numbers: volume, time per case, error rate, cost, backlog, and who measures them today; a problem without a number cannot become a success metric",
           "the five whys to move from a symptom to a cause, used gently (not as an interrogation)",
           "ask about the last time it happened ('tell me about yesterday') instead of 'what usually happens', because concrete stories are more honest than generalisations",
           "listen more than you talk: summarise back what you heard and let them correct you; silence is fine",
           "questions about constraints: data access, security reviews, systems of record, change windows, budget timing and who decides",
           "common mistakes: leading questions ('wouldn't it be great if AI…?'), pitching mid-call, accepting a solution request as the problem"],
          "a conversation flow from a broad opening question down a funnel to a number and a root cause, with example questions at each level."),
        L("From feature requests to a problem statement", 6,
          "Turn what a customer asks for into a written problem statement with who, what, how much and why now.",
          ["customers often arrive with a solution ('we want a chatbot'); your job is to find the job behind it ('reduce the time agents spend finding shipment status')",
           "a problem statement template: who is affected, what they are trying to do, what gets in the way, how big it is (numbers), why it matters now, and what success would look like",
           "separate the problem, the constraints and the proposed solution in your notes",
           "check it with the customer in writing: 'Did we get this right?' is the cheapest bug fix of the whole engagement",
           "when the real problem isn't an AI problem (a missing integration, a bad process, a data-quality issue), say so; it still builds trust",
           "common mistakes: problem statements with no numbers, statements that already contain the solution, and writing it only for yourself"],
          "a before-and-after: the request 'we want a chatbot for support' turned into a five-line problem statement with numbers."),
        L("Stakeholders: champions, economic buyers, users, IT and security", 6,
          "Map the people around an engagement and plan how to keep each one informed and on side.",
          ["the cast: the champion (wants this to succeed and pushes inside), the economic buyer (owns the budget and the final yes), end users (do the work every day), IT and platform owners (systems and access), security and legal (risk), and possible blockers",
           "a stakeholder map: influence against interest, and what each person needs to hear from you",
           "test your champion: can they get you a meeting, data or a decision? If not, they are a friend, not a champion",
           "single-threaded risk: if your only contact leaves, the pilot dies; build two or three relationships",
           "end users decide adoption: involve the people who will use the tool early, not on launch day",
           "common mistakes: talking only to the person who likes you, surprising security late, ignoring the users' manager"],
          "a two-by-two stakeholder grid (influence vs interest) with Saffron Freight's people placed in it and an action next to each."),
    ],
    "labs": [
        LAB("Lab: Plan a discovery call for Saffron Freight", 2, 25,
            ["Read the Saffron Freight briefing in the guide (company facts, deal notes and the people you will meet).",
             "Write `02-discovery-plan.md`: research notes, three testable hypotheses, the 45-minute agenda you would email in advance, and the artefacts you will ask for.",
             "Write twelve discovery questions in a funnel: four open questions, four that get numbers, four on constraints and decision-making; mark which hypothesis each one tests.",
             "Check your questions against the guide's list of leading-question patterns and rewrite any that match."],
            "`02-discovery-plan.md` has research notes, three hypotheses, an agenda and twelve tagged questions with no leading questions.",
            "None. Keep the document for the next lab."),
        LAB("Lab: Turn a discovery call transcript into a problem statement and stakeholder map", 4, 30,
            ["Read the transcript of the Saffron Freight discovery call in the guide.",
             "Write `02-discovery-notes.md`: facts with numbers, quotes worth keeping, constraints, open questions, and which of your hypotheses were confirmed or refuted.",
             "Write `02-problem-statement.md` with the template from the lesson (who, what, obstacle, size, why now, what success looks like); keep any solution out of it.",
             "Add a stakeholder table: each person, their role (champion, buyer, user, IT, security, blocker), what they care about and your next action; compare with the model answer at the end of the guide."],
            "The notes, a problem statement with at least two numbers and no solution in it, and a stakeholder table with an action per person are saved.",
            "None."),
    ],
    "quiz": {"focus": [
        "What to research before a discovery call",
        "Writing a testable hypothesis",
        "Choosing an open question rather than a leading one",
        "Why numbers matter in discovery (baselines and success metrics)",
        "Using 'tell me about the last time' and the five whys",
        "Turning a solution request into a problem statement",
        "What belongs in a problem statement",
        "Recognising when the real problem is not an AI problem",
        "Testing whether a contact is a real champion",
        "The risk of a single-threaded relationship",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Scoping a pilot that can succeed",
    "lessons": [
        L("Choosing the first use case: value, feasibility and risk", 6,
          "Rank candidate use cases on value, feasibility and risk and pick a first pilot that can show results quickly.",
          ["list every use case discovery surfaced, then score each on value (money, time or risk saved), feasibility (data available, systems reachable, tolerance for errors) and risk (customer-facing, regulated, irreversible actions)",
           "the best first pilot: real value, data you can get in week one, a human in the loop, and a result you can measure in weeks",
           "start internal-facing before customer-facing: drafting answers for an agent to approve is safer than replying to customers directly",
           "write down why the others were not picked first; they become phase two",
           "common mistakes: picking the most impressive use case, the one with no data access, or the one the loudest stakeholder wants"],
          "a scored table of four Saffron Freight use cases with value, feasibility and risk columns, and the winner highlighted."),
        R("core-ai.11", "Prompting vs RAG vs fine-tuning"),
        L("Success metrics, baselines and kill criteria", 7,
          "Define a pilot's success metrics with a measured baseline, a target and kill criteria agreed before building.",
          ["three kinds of metric: business outcome (handling time, cost per ticket), quality (accuracy on an evaluation set, agent edit rate) and adoption (share of agents using it, share of drafts accepted)",
           "a baseline measured before the pilot, from the customer's own data, or the result can't be proven later",
           "targets that are specific and dated ('median handling time for status tickets from 9 to 6 minutes by week 6')",
           "guardrail metrics that must not get worse: customer satisfaction, escalations, errors sent to customers",
           "kill criteria agreed up front ('if draft accuracy on the evaluation set is under 80% by week 3, we stop or change approach'): they protect both sides and make 'no' an acceptable outcome",
           "common mistakes: vanity metrics (messages generated), no baseline, moving the target after the fact"],
          "a metric card with baseline, target, guardrail and kill criterion for the Saffron Freight pilot."),
        L("Writing the pilot scope document", 7,
          "Write a one-page pilot scope document the customer signs off: goal, in and out of scope, metrics, plan, responsibilities, risks and assumptions.",
          ["the sections: problem statement, goal, in scope, out of scope, success metrics and kill criteria, timeline with milestones, who does what on each side (including data and access owners), assumptions, risks and dependencies, how decisions are made",
           "'out of scope' is the most useful line: it prevents most arguments later",
           "write assumptions so they can be checked ('Saffron provides read access to the ticket system by day 5')",
           "a RAID view (risks, assumptions, issues, dependencies) starts here and is updated weekly",
           "get written sign-off from the champion and the economic buyer; agreement in a meeting is not sign-off",
           "keep the commercial terms (price, contract) with your account team; the scope document is the technical and outcome agreement"],
          "a one-page scope document with its sections, and 'out of scope' and 'kill criteria' highlighted."),
        L("Estimating, timeboxing and handling scope creep", 6,
          "Estimate a pilot as timeboxed milestones, and handle new requests with a change process instead of silent yeses.",
          ["estimate in ranges and milestones, not single dates; name the biggest unknowns (access, data quality, approvals)",
           "timebox the pilot and fix the time, flex the scope: what is in week 1, 3 and 6",
           "a simple change process: write the request down, say what it costs in time or what it pushes out, and let the customer choose",
           "saying no well: 'yes, and here is what moves' or 'not in this pilot, here is where it goes'",
           "common mistakes: quoting the happy path, absorbing requests to look helpful, and letting 'small' changes eat the timeline"],
          "a timeline with three milestones and a change request card showing 'add email channel' and what it pushes out."),
    ],
    "labs": [
        LAB("Lab: Write the Saffron Freight pilot scope document", 5, 35,
            ["Score the four candidate use cases from the guide on value, feasibility and risk in `03-use-cases.md`, and write two lines on why the winner goes first.",
             "Write `03-pilot-scope.md` with every section from the lesson: problem, goal, in scope, out of scope, metrics with baselines and targets, guardrails, kill criteria, milestones, responsibilities, assumptions, risks and dependencies.",
             "Write one change request from the guide's scenario ('can it also answer by WhatsApp?') with its cost and options.",
             "Check your document against the guide's review checklist and fix every 'no'."],
            "`03-use-cases.md` and `03-pilot-scope.md` exist; the scope has a baseline, a dated target, a kill criterion and an out-of-scope list, and the checklist has no open 'no'.",
            "None."),
    ],
    "quiz": {"focus": [
        "Scoring use cases on value, feasibility and risk",
        "Why an internal-facing, human-in-the-loop pilot is a good first step",
        "Choosing between prompting, RAG and fine-tuning for a customer need",
        "The three kinds of pilot metric (outcome, quality, adoption)",
        "Why a baseline must be measured before the pilot",
        "Guardrail metrics",
        "What kill criteria are for",
        "Why 'out of scope' matters in a scope document",
        "Written sign-off and who must give it",
        "Handling a new request during a timeboxed pilot",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Working in the customer's environment",
    "lessons": [
        L("Getting access and your first week on site", 6,
          "Plan the first week of an engagement: accounts, access requests, environments and working agreements, without breaking anything.",
          ["access takes longer than building: request accounts, VPN, test environments and data access on day one, with named owners and dates in the scope's assumptions",
           "environments: never test in production; ask for a sandbox or a copy of the data with personal data removed; know which systems are the system of record",
           "deployment models you will meet: your company's cloud (SaaS), the customer's cloud account or VPC, on-premises and air-gapped networks; each changes what you can install and how data moves",
           "working agreements: channels, meeting cadence, change windows, who approves deployments, on-call expectations",
           "follow their change process even when it is slow; a shortcut that breaks something costs the relationship",
           "common mistakes: shared logins, copying customer data to a laptop, installing tools without asking"],
          "a week-one checklist with columns 'what', 'owner at customer', 'due', and a small diagram of SaaS, customer VPC and on-prem deployment options."),
        L("Handling customer data: classification, minimisation and residency", 7,
          "Handle a customer's data safely: know its classification, use the minimum, keep it where it must stay, and get written approval.",
          ["classify first: public, internal, confidential, personal and sensitive personal data; ask the customer for their own classification policy",
           "minimise: take only the fields the pilot needs, mask or remove names, phone numbers and addresses where you can, and prefer synthetic or redacted samples for development",
           "where data may go: residency rules, the customer's contracts and laws such as India's Digital Personal Data Protection Act and its rules (being phased in) or the EU's GDPR; whether an AI provider may store or train on prompts depends on the contract and settings, so check and write it down",
           "retention and deletion: agree how long pilot data is kept and how it is deleted at the end",
           "a data processing agreement (DPA) and the customer's approvals are signed by legal teams, not by the FDE; your job is to give them accurate facts",
           "common mistakes: pasting customer data into a personal AI tool, test files in email, 'temporary' copies that live forever"],
          "a data-flow strip from the customer's ticket system through redaction to the AI service and back, with a residency boundary drawn around it."),
        R("core-ai-risk.01", "Privacy, bias and copyright: what not to share"),
        L("Passing the security review: questionnaires, diagrams and honest answers", 6,
          "Prepare for a customer's security review with a data-flow diagram, accurate questionnaire answers and a list of controls.",
          ["enterprise customers review every new vendor and integration: security questionnaires (often based on standard templates), architecture and data-flow diagrams, and reports such as SOC 2 or ISO/IEC 27001 certificates held by your company",
           "the data-flow diagram reviewers want: every system, every arrow labelled with what data moves, how it is encrypted, where it is stored and who can access it",
           "AI-specific questions: does the model provider keep or train on data, where inference runs, how prompts and outputs are logged, how prompt injection and harmful output are handled",
           "answer honestly and precisely; 'we don't know yet, here is when we will' beats a wrong 'yes'; route contract and certification questions to your security team",
           "start early: a review can take weeks and is often the longest item on the plan",
           "common mistakes: diagrams with unlabelled arrows, promising controls that don't exist, starting the review after the build"],
          "a labelled data-flow diagram for the pilot with encryption, storage and access notes on each arrow, next to three sample questionnaire questions and good answers."),
        R("core-security.03", "Least privilege and role-based access"),
        R("core-security.06", "Secrets: what not to hard-code, and where to keep them"),
    ],
    "labs": [
        LAB("Lab: Draw the pilot's data flow and answer a security questionnaire", 6, 35,
            ["Write `04-week-one.md`: the access requests, environments and working agreements for the Saffron Freight pilot, each with an owner and a due date.",
             "Draw the pilot's data-flow diagram (Mermaid in Markdown, or any drawing tool exported as an image) with every arrow labelled: data, encryption, storage and access.",
             "Answer the twelve security-questionnaire questions in the guide in `04-security-answers.md`; mark each answer as fact, plan or 'to confirm with our security team'.",
             "Write a data-handling note: classification of each field you use, what you mask, where data is stored, how long, and how it is deleted."],
            "`04-week-one.md`, a labelled data-flow diagram, twelve marked questionnaire answers and a data-handling note are in the folder.",
            "None."),
    ],
    "quiz": {"focus": [
        "Why access requests start on day one",
        "Never testing in a customer's production environment",
        "Deployment models: SaaS, customer VPC, on-premises and air-gapped",
        "Data classification and minimisation",
        "Residency and contract rules for where data may go",
        "Never pasting customer data into personal AI tools",
        "What reviewers expect in a data-flow diagram",
        "Answering a security questionnaire honestly",
        "Least privilege for pilot accounts and service identities",
        "Keeping secrets out of code and chat",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Integrating with customer systems",
    "lessons": [
        L("Integration patterns: APIs, webhooks, files and queues", 7,
          "Choose an integration pattern for a customer system (REST API polling, webhooks, batch files or a queue) and write down its contract.",
          ["REST APIs: you call them; rate limits, pagination and versioning matter",
           "webhooks: the customer system calls you when something happens; you must verify signatures, answer quickly, and handle retries and duplicates (idempotency keys)",
           "batch files: nightly exports to storage; simple and common in older systems; plan for late, partial and malformed files",
           "queues and event streams: decouple systems and absorb bursts",
           "the integration contract to write down: payload examples, field meanings, auth, rate limits, error handling, retries, who owns each side and who to call when it breaks",
           "prefer the customer's supported, documented interfaces over scraping screens or reading their database directly",
           "common mistakes: no retry or duplicate handling, assuming fields are always present, building on an undocumented endpoint"],
          "four small diagrams side by side (poll, webhook, batch file, queue) with one strength and one risk under each."),
        L("Authenticating to customer systems: API keys, OAuth 2.0 and service accounts", 6,
          "Pick the right way for an integration to authenticate to a customer system and keep its credentials safe.",
          ["API keys: simple, but long-lived and often too powerful; scope and rotate them",
           "OAuth 2.0: the client-credentials flow for system-to-system access, and the authorization-code flow when acting for a user; tokens expire and scopes limit access",
           "service accounts and workload identity in the customer's cloud instead of personal accounts",
           "least privilege: read-only where possible, only the objects the pilot needs, and separate credentials per environment",
           "store secrets in a secret manager the customer approves, never in code, chat or tickets; agree rotation and revocation at the end",
           "acting for a user: when an AI assistant reads data on a user's behalf, it must see only what that user may see"],
          "a comparison of API key, OAuth client credentials and service account across lifetime, scope and who it acts as."),
        L("Reading customer data with SQL: the queries you write in week one", 7,
          "Profile a customer's data with a handful of SQL queries to understand volumes, quality and the baseline metric.",
          ["SQL is still how most customer data is reached: a read replica, a warehouse or an export loaded into a local database",
           "first queries: count rows, see a sample, check date ranges, count nulls and duplicates, group by category and status",
           "join tickets to shipments to see what customers actually ask about",
           "compute a baseline: median handling time per ticket type with GROUP BY, and why the median is safer than the average for skewed times",
           "data quality findings are discovery findings: free-text status fields, missing timestamps and duplicates change the plan",
           "work on a read-only copy, select only the columns you need, and never export personal data you don't need"],
          "a sequence of five short SQL queries on a tickets table, each with its result and the question it answers."),
        L("Connecting AI to customer systems safely: tools, connectors and MCP", 6,
          "Design how an AI assistant reaches customer systems through tools or MCP servers with least privilege and human approval for risky actions.",
          ["the model never calls a system directly: your code exposes tools (functions or MCP server tools) that it may request, and your code runs them",
           "read tools first: look up a shipment, fetch a ticket; write tools (refund, change an address, send an email) need human approval in a pilot",
           "each tool gets the narrowest credential and acts with the end user's permissions where possible",
           "log every tool call with inputs and outputs so you can debug and audit",
           "untrusted text in tickets and documents can carry prompt injection, so tool permissions, not the prompt, are the real control",
           "check what connectors the customer already approves before writing a new one"],
          "an assistant in the middle with three tools (get_shipment, get_ticket, draft_reply), each arrow labelled read or write and a human approval gate on the write tool."),
        R("core-ai.10", "MCP in one picture"),
    ],
    "labs": [
        LAB("Lab: Profile Saffron Freight's ticket data with SQL", 3, 35,
            ["Run the setup script from the guide with Python 3: it creates `saffron.db`, a SQLite database with synthetic `tickets` and `shipments` tables (no real personal data).",
             "Run the profiling queries from the lesson with Python's `sqlite3` module (the guide gives a tiny query runner): row counts, date ranges, null and duplicate checks, tickets by category.",
             "Join tickets to shipments, find the share of tickets that are 'where is my shipment?', and compute the median handling time for that category.",
             "Write `05-data-profile.md` with the queries, results, three data-quality findings and the baseline you will put in the scope document."],
            "`05-data-profile.md` lists the queries and results, the share of status tickets, their median handling time as a baseline, and three data-quality findings.",
            "Delete `saffron.db` when you finish if you like; the setup script can recreate it.",
            where=PY, env="python-local", ui="60%"),
        LAB("Lab: Design the ticket-system integration and tool permissions", 4, 30,
            ["Read the integration notes in the guide: the ticket system can send webhooks or be polled, and the shipment system offers a REST API with OAuth 2.0 client credentials.",
             "Write `05-integration-design.md`: the pattern you choose for each system and why, a sample webhook payload, signature checking, retries, duplicates and rate limits.",
             "List the assistant's tools with read or write, the credential and scope each uses, and which need human approval.",
             "Add an 'if it breaks' table: what fails, how you detect it, who at the customer you call."],
            "The design names a pattern per system, has a payload, retry and duplicate handling, a tool table with scopes and approvals, and an 'if it breaks' table.",
            "None."),
    ],
    "quiz": {"focus": [
        "Choosing between polling an API, webhooks, batch files and queues",
        "Handling webhook retries and duplicates (idempotency)",
        "What an integration contract records",
        "Why not to scrape screens or read a customer database directly",
        "OAuth 2.0 client credentials versus authorization code",
        "Least privilege and per-environment credentials for integrations",
        "Profiling data with counts, nulls, duplicates and GROUP BY",
        "Why the median is a safer baseline than the average for handling times",
        "Read tools versus write tools and human approval",
        "Why tool permissions, not prompts, are the control against prompt injection",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Building the pilot and proving it works",
    "lessons": [
        L("Prototype to pilot: thin slices and the walking skeleton", 6,
          "Plan a pilot build as thin end-to-end slices that put something real in users' hands early and grow it safely.",
          ["a walking skeleton: the thinnest version that runs end to end in the customer's environment (ticket in, draft out, agent sees it) before any part is polished",
           "slice by user value, not by layer: one ticket type end to end beats a perfect retrieval layer with no UI",
           "show work in progress every week to real users; their reactions are data",
           "prototype code is not pilot code: before real users touch it, add logging, error handling, access control and a way to switch it off",
           "keep customer-specific code thin and on top of the product; a one-off fork is a long-term cost for both companies",
           "common mistakes: polishing in private for weeks, demo-only code that can't run in their environment"],
          "a build plan in three slices across weeks, each going end to end through ticket, retrieval, draft and agent review."),
        R("core-ai.08", "RAG: answering from your own documents"),
        R("core-ai.05", "Hallucinations and how to catch them"),
        L("Evaluations the customer believes: golden sets from their own examples", 7,
          "Build an evaluation set from the customer's real examples, score outputs with a clear rubric, and report results they trust.",
          ["the customer trusts results on their own cases, not public benchmarks: build a golden set of 50 to 200 real, redacted examples with the right answer, chosen with their experts",
           "cover the mix: common cases, hard cases, cases where the right answer is 'I don't know, escalate'",
           "a rubric with a few clear criteria (correct facts, follows policy, tone, safe to send) scored by people and, once checked against people, by an LLM judge",
           "measure before and after each change so improvements and regressions are visible",
           "report results with examples, not only a percentage, and include the failures",
           "common mistakes: testing on the examples you tuned on, only easy cases, and scores no customer expert has checked"],
          "a golden-set table with input, expected answer, model answer and rubric scores, rolling up into a before-and-after bar."),
        R("core-ai-risk.02", "Prompt injection explained"),
    ],
    "labs": [
        LAB("Lab: Build a golden set and score two versions of the assistant", 4, 35,
            ["Copy the twenty redacted Saffron Freight tickets and expected answers from the guide into `06-golden-set.csv` and add five hard or 'should escalate' cases of your own.",
             "Write `06-rubric.md` with four criteria and a 0 to 2 scale for each, with an example of each score.",
             "Score the two sets of assistant answers in the guide (version A and version B) against your rubric in a spreadsheet or the CSV.",
             "Write `06-eval-report.md`: scores per criterion for A and B, three example failures, and your recommendation; check it against the guide's model report."],
            "The golden set has 25 rows, the rubric has four criteria with examples, both versions are scored, and the report recommends a version using examples.",
            "None.", ui="80%"),
    ],
    "quiz": {"focus": [
        "What a walking skeleton is",
        "Slicing by user value instead of by technical layer",
        "What prototype code needs before real users touch it",
        "Why to avoid customer-specific forks of the product",
        "When RAG fits a customer's need",
        "Catching hallucinations in a pilot",
        "Building a golden set from the customer's own examples",
        "Writing an evaluation rubric",
        "Not testing on examples you tuned on",
        "Prompt injection through customer documents and tickets",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Debugging and incidents where you don't own the system",
    "lessons": [
        L("Debugging in someone else's environment: reproduce, observe, keep a hypothesis log", 7,
          "Debug a failure in a customer's environment you can't fully see, using reproduction, logs and a written hypothesis log.",
          ["first, stop the harm: switch the feature off or fall back if users are affected",
           "reproduce: get the exact input, time, user and environment; a bug you can reproduce is half fixed",
           "observe: your own logs and traces first, then ask the customer for theirs with a precise request (time window, request id); add correlation ids to every request you make",
           "a hypothesis log: each hypothesis, the evidence for and against, the test you ran and the result; it stops going in circles and makes handover easy",
           "change one thing at a time, and through their change process",
           "the usual suspects in customer environments: expired credentials, firewall and proxy rules, TLS inspection, rate limits, schema changes in their systems, time zones and data quality",
           "common mistakes: guessing in production, blaming the customer before evidence, fixing without writing down why"],
          "a hypothesis log table with four rows (credentials, proxy, schema change, rate limit), evidence and result, ending on the confirmed cause."),
        R("core-obs.03", "Logs that help: structure, levels and retention"),
        L("Incident communication with customers: first message, updates and the close", 6,
          "Write clear incident messages to a customer: the first notice, regular updates and the resolution, with severity and honest ownership.",
          ["speed beats completeness: tell the customer what you know within the time your agreement or common sense requires, before they find out themselves",
           "a severity scale agreed in advance decides who is told and how fast",
           "the first message: what is affected, since when, the impact, what you are doing, when the next update comes",
           "updates on a fixed rhythm even when there is no news; never let the customer chase you",
           "the close: what happened, the impact, the fix, and what changes so it doesn't happen again, with a postmortem date",
           "own your part without blaming people; say sorry for the impact; don't speculate about causes in writing",
           "align with your own support and account teams so the customer hears one story"],
          "three message cards (first notice, update, resolved) for a Saffron Freight incident, each with its fields highlighted."),
        R("core-career.06", "Runbooks and blameless postmortems: show how you handle incidents"),
    ],
    "labs": [
        LAB("Lab: Work an incident: hypothesis log and customer messages", 3, 35,
            ["Read the incident timeline in the guide: after Saffron Freight's weekend change, the assistant's drafts show 'status unknown' for half the tickets.",
             "Write `07-hypothesis-log.md` with at least four hypotheses, the evidence for and against each from the log excerpts in the guide, and the test you would run next; find the confirmed cause.",
             "Write the three customer messages (first notice, an update, resolved) in `07-incident-comms.md` with severity, impact, actions and next-update times.",
             "Write a one-page blameless postmortem with timeline, cause, impact, what went well and three action items with owners; compare with the guide's model answers."],
            "The hypothesis log reaches the confirmed cause from the evidence, the three messages have every required field, and the postmortem has owners for its action items.",
            "None."),
    ],
    "quiz": {"focus": [
        "First step when a pilot feature harms users (stop the harm)",
        "Asking a customer for logs precisely (time window, request id)",
        "Why correlation ids help across systems",
        "What a hypothesis log records",
        "Usual causes of failure in customer environments",
        "Structured logs and what not to log",
        "What the first incident message must say",
        "Updating on a fixed rhythm",
        "Owning a mistake without blame or speculation",
        "What a blameless postmortem includes",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Demos and communication that build trust",
    "lessons": [
        L("Demos that build trust: a story with the customer's own data", 6,
          "Plan and run a demo that tells the customer's story with their own data and ends with a clear decision.",
          ["start from the problem and the metric, not the architecture",
           "use their data and their words: a redacted real ticket beats a perfect toy example",
           "a run-of-show: who speaks, the three moments to show, the questions to ask, the decision you want at the end",
           "show the limits on purpose: a case where it says 'I don't know' or escalates; it builds more trust than perfection",
           "rehearse, have a recorded backup, and never demo untested changes",
           "end with the ask: the next step, the owner and the date",
           "common mistakes: feature tours, live-coding, demoing to the wrong audience, running over time"],
          "a run-of-show timeline for a 30-minute demo with the story beats, the 'limits' moment and the ask at the end."),
        L("Hard conversations: objections, bad news and 'can it also do X?'", 6,
          "Handle objections, deliver bad news early and answer requests outside scope without losing trust.",
          ["listen, acknowledge, ask a question, then answer: most objections hide a worry (job loss, risk, extra work)",
           "bad news early and with a plan: what happened, the impact on the plan, options, your recommendation",
           "'can it also do X?': thank them, write it down, say where it goes (this pilot, phase two, the product roadmap) and what it would cost",
           "never promise roadmap dates for your product; say you will take it to the product team and come back",
           "disagree with evidence, not authority, and in private before in public",
           "common mistakes: defending instead of listening, hiding slips until the deadline, yes to please"],
          "three short scenes as dialogue cards (an objection, a delay, a new request), each with a weak reply and a strong reply."),
        L("Writing for executives: the one-page update", 6,
          "Write a one-page update an executive can read in two minutes: the answer first, the numbers, risks and the decision you need.",
          ["the bottom line up front: status, what it means, what you need",
           "numbers against the baseline and target, not activity lists",
           "risks with owners and the decision needed, with a date",
           "plain words, no jargon, no architecture unless asked; put details in an appendix",
           "a green, amber or red status that is honest; 'green until it's red' destroys trust",
           "common mistakes: burying the ask, long paragraphs, metrics with no baseline"],
          "a one-page update with four blocks: headline, metrics vs target, risks and decisions, next steps."),
        L("Running the weekly cadence: status updates, RAID logs and decision records", 6,
          "Run an engagement's weekly rhythm with a status update, a RAID log and short decision records.",
          ["a weekly meeting with a fixed agenda: progress against milestones, metrics, risks, decisions needed",
           "the weekly written update sent the same day, also to people who missed the meeting",
           "the RAID log: risks, assumptions, issues and dependencies, each with an owner and a date, reviewed every week",
           "decision records: what was decided, by whom, why, and what was rejected; they settle 'who agreed to this?' later",
           "keep your own team informed too: account, product and support",
           "common mistakes: meetings without notes, a RAID log nobody reads, decisions made in chat and lost"],
          "a RAID log table with one entry of each type and a short decision record beside it."),
    ],
    "labs": [
        LAB("Lab: Write the demo run-of-show for the pilot review", 2, 30,
            ["Read the guide's setting: Saffron Freight's COO, support head and two team leads will see the pilot in week 4; the eval results from section 6 are in.",
             "Write `08-demo-run-of-show.md`: the goal, the audience and what each cares about, a minute-by-minute plan, the three moments to show with the ticket for each, the 'limits' moment, the backup plan and the ask.",
             "Write answers to the three hard questions in the guide (jobs, wrong answers, cost) using the listen-acknowledge-ask-answer pattern.",
             "Check the run-of-show against the guide's checklist."],
            "The run-of-show has a timed plan, three moments with real tickets, a limits moment, a backup plan, a clear ask, and answers to the three hard questions.",
            "None."),
        LAB("Lab: Write the weekly status update and RAID log", 4, 25,
            ["Read the week-3 notes in the guide: progress, a slipped access request, metric results and a new request from the COO.",
             "Write `08-weekly-update.md` as a one-page update: headline and status colour, metrics against baseline and target, risks, decisions needed with dates, next steps.",
             "Write `08-raid-log.md` with at least two risks, two assumptions, one issue and two dependencies, each with an owner and a date.",
             "Write one decision record for the COO's request; compare your update with the guide's model answer."],
            "The update leads with the status and the ask, shows metrics against the baseline, and the RAID log and decision record have owners and dates.",
            "None."),
    ],
    "quiz": {"focus": [
        "Starting a demo from the problem and the metric",
        "Why to show a limitation during a demo",
        "Ending a demo with an ask, owner and date",
        "The listen, acknowledge, ask, answer pattern for objections",
        "Delivering bad news early with options",
        "Answering 'can it also do X?' without promising roadmap dates",
        "Bottom line up front in an executive update",
        "An honest status colour",
        "What a RAID log holds",
        "Why decision records matter",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Value, readout, handover and the product loop",
    "lessons": [
        L("Measuring value: from pilot metrics to a business case", 7,
          "Turn pilot results into a business case with time and money saved, costs, and honest assumptions a finance team accepts.",
          ["start from measured pilot results against the baseline, not from projections",
           "convert to money with the customer's own numbers: minutes saved per ticket times tickets per month times loaded cost per hour, and say which numbers are theirs",
           "count the full cost: licences or usage, integration, people's time to review drafts, running and support",
           "show a range (conservative, expected) and the assumptions behind each",
           "value that isn't money: faster answers to customers, fewer errors, staff satisfaction; describe it but don't inflate it",
           "common mistakes: counting every saved minute as cash, ignoring review time, projecting from the best week"],
          "a worked calculation from minutes saved to monthly value with costs subtracted, in a conservative and an expected column."),
        L("The executive readout: go, extend or stop", 6,
          "Run a pilot's executive readout that compares results with the agreed metrics and asks for a clear decision.",
          ["the readout answers one question: do we go to production, extend the pilot, or stop?",
           "structure: the problem and goal, what we built (one slide), results against the success metrics and guardrails, what we learned, the business case, the recommendation, the plan and what is needed",
           "use the kill criteria honestly; recommending 'stop' when they weren't met protects your credibility",
           "pre-wire it: walk the champion and key people through it before the meeting, so there are no surprises",
           "end with the decision, owners and dates written down the same day"],
          "an eight-slide readout outline with the recommendation slide highlighted and three possible outcomes: go, extend, stop."),
        L("Handover: runbooks, training and owning the exit", 6,
          "Hand over a pilot so the customer's team can run it without you: runbook, ownership, training and an exit checklist.",
          ["plan the exit from the start: who at the customer owns the system after you leave",
           "the handover pack: architecture and data flows, how to deploy and roll back, the runbook for common failures, monitoring and alerts, credentials ownership and rotation, the evaluation set and how to re-run it, known issues",
           "train the people who will run it, and watch them do it once without you",
           "hand over support channels: who to call at your company after the pilot",
           "close out: revoke your access, delete data as agreed, record it in writing",
           "common mistakes: knowledge only in your head, credentials still in your name, no owner named"],
          "a handover checklist in three columns (documents, people, access and data) with each item ticked."),
        L("The product feedback loop: turning field work into product", 6,
          "Feed what you learn in the field back to your product team as clear, evidence-backed feedback instead of one-off code.",
          ["you are your company's eyes on real customers: patterns across engagements are worth more than any single fix",
           "write feedback with evidence: the problem, who has it, how often, the workaround you built, the impact, and a suggested direction",
           "separate one-customer needs from patterns; three customers with the same workaround is a product feature",
           "turn workarounds into reusable pieces: connectors, templates, evaluation sets and playbooks",
           "share playbooks with other FDEs so the next engagement starts further ahead",
           "common mistakes: feedback as complaints, forks that never return to the product, lessons kept in private notes"],
          "a loop diagram: customer engagement to field notes to a product feedback document to a product change to the next engagement."),
    ],
    "labs": [
        LAB("Lab: Write the executive readout and business case", 2, 35,
            ["Use the pilot results in the guide (baseline, week-6 metrics, costs and Saffron Freight's volumes and hourly cost).",
             "Write `09-business-case.md`: monthly value in a conservative and an expected column, full costs, assumptions and which numbers came from the customer.",
             "Write `09-exec-readout.md` as an eight-slide outline in Markdown: problem, what was built, results against metrics and guardrails, learnings, business case, recommendation (go, extend or stop) with reasons, plan and asks.",
             "Check the recommendation against the kill criteria from your scope document and the guide's checklist."],
            "The business case shows a conservative and an expected value with costs and labelled assumptions, and the readout ends with a clear recommendation consistent with the kill criteria.",
            "None."),
        LAB("Lab: Write the handover pack and a product feedback note", 4, 30,
            ["Write `09-handover.md`: owner at the customer, architecture summary, deploy and rollback steps, a runbook with three common failures, monitoring, credentials and their rotation, the evaluation set and known issues.",
             "Add an exit checklist: training sessions, access revoked, data deleted as agreed, support contacts.",
             "Write `09-product-feedback.md` for your product team about one pattern from the pilot (from the guide's field notes), with evidence, frequency, workaround and impact.",
             "Compare both with the guide's model answers and fix any gap."],
            "The handover pack names a customer owner and covers runbook, monitoring, credentials and evaluation set, the exit checklist is complete, and the feedback note has evidence and impact.",
            "None."),
    ],
    "quiz": {"focus": [
        "Building value from measured results rather than projections",
        "Converting time saved into money with the customer's own numbers",
        "Counting the full cost, including review time",
        "Showing conservative and expected ranges",
        "The one question an executive readout answers",
        "Using kill criteria honestly in a recommendation",
        "Pre-wiring a readout with the champion",
        "What a handover pack contains",
        "Closing out access and data at the end of an engagement",
        "Writing product feedback with evidence and telling patterns from one-offs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Capstone and your FDE career",
    "lessons": [
        L("Capstone brief: a full engagement from brief to readout", 5,
          "Plan the capstone: a new customer case taken from the first brief to a scope, data and security notes, an evaluation and an executive readout.",
          ["the capstone customer: Lotus Care Clinics, a fictional chain of clinics whose billing team spends hours checking insurance claims before submission",
           "what makes it different from Saffron Freight: health data is sensitive personal data, mistakes cost money and trust, and the users are billing staff rather than support agents",
           "the deliverables: discovery plan and notes, problem statement, pilot scope with metrics and kill criteria, data-flow and data-handling note, golden set and evaluation report, demo run-of-show, executive readout and handover outline",
           "how it is judged: a checklist in the lab guide, the same one a hiring manager would use",
           "turning the capstone into a portfolio piece with nothing confidential in it"],
          "the capstone deliverables as a row of document icons under the lifecycle stages, with Lotus Care Clinics as the customer."),
        R("core-career.04", "What makes a portfolio project convincing"),
        L("Getting hired as an FDE: the case interview, decomposition and your stories", 7,
          "Prepare for FDE interviews: the customer case or decomposition interview, the coding rounds and the behavioural stories.",
          ["typical FDE loops combine coding, a system or integration design, a customer case (often called a decomposition interview at some companies) and behavioural questions about customers",
           "the case interview: clarify the goal and users, ask for numbers, break the problem into parts, propose a first slice, name risks and how you would measure success; think aloud",
           "what interviewers look for: structured thinking under ambiguity, customer empathy, technical depth and honesty about trade-offs",
           "stories to prepare: a difficult stakeholder, a time you said no, a production incident, a time you learned a new domain fast, feedback you gave a product team",
           "your portfolio: the capstone documents plus code you can show; real users or a real customer (with permission) count most",
           "practise out loud with a friend and time yourself"],
          "a case-interview flow: clarify, quantify, decompose, first slice, risks, measure, with an example question for each step."),
        R("core-career.07", "Behavioural answers with STAR: build your story bank"),
    ],
    "labs": [
        LAB("Lab: Capstone: take Lotus Care Clinics from brief to executive readout", 1, 120,
            ["Read the Lotus Care Clinics brief, the discovery call transcript and the sample data description in the guide.",
             "Write the discovery notes, the problem statement and the pilot scope document with baseline, targets, guardrails and kill criteria.",
             "Write the data-flow diagram and a data-handling note suitable for sensitive health data, and answer the guide's six security questions.",
             "Build a golden set of fifteen cases from the guide's examples with a rubric, score the sample outputs and write the evaluation report.",
             "Write the demo run-of-show, the executive readout with a recommendation and a one-page handover outline; score your work with the guide's checklist."],
            "Every capstone document is in a `10-capstone/` folder and the checklist in the guide scores at least 80%.",
            "Remove anything confidential before publishing the capstone; all case data in the guide is fictional.", ui="85%"),
        LAB("Lab: Practise a case interview and build your story bank", 3, 30,
            ["Set a 30-minute timer and answer the guide's case prompt out loud (record yourself on your phone if you can), following clarify, quantify, decompose, first slice, risks, measure.",
             "Write `10-case-notes.md`: your structure, the questions you asked, your first slice and how you would measure it; compare with the guide's model answer and note two improvements.",
             "Write five STAR stories in `10-story-bank.md` for the five FDE themes in the lesson, each with a measurable result.",
             "Add the capstone and your best documents to your portfolio README with one-line descriptions."],
            "The case notes include a model-answer comparison with two improvements, the story bank has five STAR stories with results, and the portfolio README links the capstone.",
            "None."),
    ],
    "quiz": {"focus": [
        "What changes when a customer's data is health data",
        "Capstone deliverables and how they map to the lifecycle",
        "Removing confidential details from portfolio work",
        "What makes a portfolio project convincing to a hiring manager",
        "The steps of a case or decomposition interview",
        "What interviewers look for in a customer case",
        "Choosing a first slice in a case interview",
        "Structuring a STAR answer with a measurable result",
        "Which stories an FDE should prepare",
        "Thinking aloud and being honest about trade-offs in interviews",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Working With Customers: The Forward Deployed Engineer's Playbook",
    "subtitle": "Discovery, scoping, customer data and integrations, evaluations, incidents, demos, executive readouts and handover for engineers who build AI with customers",
    "level": "intermediate",
    "project": "One fictional customer engagement carried through the labs: Saffron Freight, a logistics company whose support "
               "team wants an AI assistant for shipment-status tickets. The learner writes the documents an FDE writes "
               "(discovery plan, problem statement, pilot scope, data flow and security answers, SQL data profile, "
               "integration design, golden set and evaluation report, incident messages, demo run-of-show, weekly update, "
               "business case, executive readout, handover pack) in a private `fde-playbook` folder, then repeats the "
               "whole engagement for a second customer, Lotus Care Clinics, as a capstone",
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Building AI for yourself is one thing. Making it work for a customer, on their problem, their data and "
            "their systems, is the job of a <strong>Forward Deployed Engineer</strong>, and it is the part most engineers "
            "have never practised. <strong>Working With Customers: The Forward Deployed Engineer's Playbook</strong> "
            "teaches it step by step: discovery calls, problem statements, scoping a pilot with success metrics and kill "
            "criteria, getting access and handling customer data, passing the security review, integrating with customer "
            "systems through APIs, webhooks and SQL, evaluations the customer believes, debugging and incident "
            "communication, demos, executive updates, the business case, handover and the product feedback loop.</p>"
            "<p>Each section has short video lessons, a 10-question quiz with explained answers and practical labs. In the "
            "labs you run one realistic engagement for a fictional logistics company and write the documents an FDE "
            "writes, from the discovery plan to the executive readout, then do it again for a clinic chain as a capstone "
            "you can show in interviews.</p>"
        ),
        "highlights": [
            "The full engagement: discovery, scope, integrate, build, measure, demo, read out, hand over",
            "Problem statements, success metrics and kill criteria that make pilots succeed",
            "Customer data, security reviews, integrations, SQL and safe AI tool access",
            "Evaluations on the customer's own examples, and debugging systems you don't own",
            "Demos, incident messages, weekly updates and executive readouts with templates",
            "A capstone engagement and FDE interview practice for your portfolio",
        ],
        "who_this_is_for": [
            "Software, cloud and AI engineers moving into Forward Deployed Engineer roles",
            "Solutions, sales and customer engineers who want to own delivery, not just the demo",
            "Engineers at AI startups and services companies who work directly with clients",
        ],
        "prerequisites": [
            "Some experience building software; you don't need to have worked with customers",
            "Basic idea of how LLM applications work (RAG, tools); the key ideas are recapped",
            "A computer with a text editor; one lab uses Python 3 (or a free GitHub Codespace)",
        ],
        "learning_outcomes": [
            "Explain what a Forward Deployed Engineer does and run an engagement from first call to handover",
            "Run discovery calls and write problem statements with numbers",
            "Scope a pilot with baselines, success metrics, guardrails and kill criteria",
            "Work safely in a customer's environment: access, data handling and security reviews",
            "Design integrations with customer systems and profile customer data with SQL",
            "Prove a pilot works with a golden set and evaluation report the customer trusts",
            "Debug failures you don't own and communicate incidents clearly",
            "Give demos, executive updates and readouts, hand over cleanly and feed lessons back to product",
        ],
        "seo_title": "Forward Deployed Engineer Course: Customer Playbook",
        "seo_description": "Learn the Forward Deployed Engineer job: discovery, pilot scoping, customer data, integrations, evals, incidents, demos, exec readouts and handover.",
        "tools": ["Markdown", "SQLite", "Python", "Mermaid"],
    },
    "sections": S,
    "notes": [
        "A professional-skills course for working engineers moving into FDE roles; not an exam course (no domain tags, no exam tips). Vendor-neutral: never invent statistics, salaries, hiring numbers or company processes; when naming companies that hire FDEs (Palantir, OpenAI, Anthropic, Cohere, Scale), say only that they hire for the role. Interview formats vary by company: say 'often' or 'at some companies', and 'check the company's own interview guide'.",
        "Running case: Saffron Freight (fictional Indian logistics company, about 300 support agents, many 'where is my shipment?' tickets by email and chat) and the learner as an FDE at Aster AI (fictional AI platform vendor). Capstone: Lotus Care Clinics (fictional clinic chain, billing team checking insurance claims). Always call them fictional at first mention in a lab; all data in labs is synthetic. Use these names consistently across lessons and labs.",
        "Legal and compliance facts are kept qualitative and current as of Dec 2026: India's Digital Personal Data Protection Act 2023 with the DPDP Rules notified in November 2025 and phased in over about 18 months; the EU GDPR; SOC 2 reports and ISO/IEC 27001 certificates are held by the vendor; a DPA is signed by legal teams. Never give legal advice or exact deadlines; say 'check with the customer's legal and security teams'.",
        "Labs are document exercises in the learner's private `fde-playbook` folder (Markdown; a private GitHub repository is optional). Each lab guide contains all the case material it needs (briefings, transcripts, log excerpts, sample tickets, metrics) and ends with a model answer or checklist to compare against. One lab (05-1) uses Python 3's standard library only (sqlite3) to create and query a synthetic SQLite database; the guide gives the full setup script. No cloud accounts and nothing to pay.",
        "Lessons are course-only and may say 'next, we'll look at ...' by topic; reused library lessons (core-ai.05, .08, .10, .11, core-ai-risk.01, .02, core-security.03, .06, core-obs.03, core-career.04, .06, .07) keep their existing videos, whose jobs name no course.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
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
