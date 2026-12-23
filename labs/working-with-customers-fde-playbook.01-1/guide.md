# Lab: Read real FDE job ads and map them to the lifecycle

**Goal.** Set up the `fde-playbook` folder you will use for every lab, read three real Forward Deployed Engineer job ads, tag each requirement with a lifecycle stage or a skill, and turn the result into an honest skills-gap list.

**Where and cost.** A private folder of Markdown files on your computer, or a private GitHub repository. About 20 minutes. Free: no cloud account and nothing to pay.

**Before you start.**

- Any text editor works (VS Code, Notepad, TextEdit in plain-text mode).
- A web browser to read job ads.
- Keep your notes private. Job ads are public, but your self-ratings are for you.

## 1. Create the `fde-playbook` folder

**Option A: a folder on your computer**

1. Open your file manager (File Explorer on Windows, Finder on macOS, Files on Linux).
2. Go to your Documents folder and create a new folder. Name: `fde-playbook`.
3. In your editor, choose **File > New File**, then **File > Save As**, and save it inside the folder as `README.md`.

Command-line fallback (macOS, Linux or Git Bash on Windows):

```bash
mkdir -p ~/Documents/fde-playbook && cd ~/Documents/fde-playbook && touch README.md 01-job-ads.md 01-skills-gap.md
```

You should see no output; `ls` then lists the three files.

**Option B: a private GitHub repository**

1. Sign in at github.com and choose **+ (top right) > New repository**.
2. Repository name: `fde-playbook`. Visibility: **Private**. Tick **Add a README file**.
3. Select **Create repository**. You can edit files in the browser with the pencil icon, or press `.` on the repository page to open the web editor.

**Both options:** put this text in `README.md` and save:

```markdown
# FDE playbook

My working documents for customer engagements as a Forward Deployed Engineer:
job-ad analysis, discovery plans and notes, problem statements, pilot scope,
data-flow and security answers, data profile, integration design, evaluation
reports, incident messages, demo plans, weekly updates, business case,
executive readout, handover pack and product feedback.

All customer names and data in this folder are fictional.
```

## 2. Collect three current FDE job ads

1. Search a job board or company career pages for "Forward Deployed Engineer". Several AI companies hire for the role (for example OpenAI, Anthropic, Cohere and Scale), and so do data and software companies such as Palantir; others hire FDEs or similar customer-facing engineering roles under other titles. Titles vary, so also look for close variants such as "Forward Deployed Software Engineer".
2. Pick three ads that are open now, ideally from three different companies.
3. Create `01-job-ads.md` and paste each ad's **responsibilities** and **requirements** as bullet lists, using this template:

```markdown
## Ad 1: <Job title>, <Company>
- Link: <URL>
- Date read: <YYYY-MM-DD>
- Location / travel: <as stated in the ad>

### Responsibilities
- <line copied from the ad>  [tag]

### Requirements
- <line copied from the ad>  [tag]
```

Copy the lines as written. Don't summarise yet: the exact wording is the evidence.

## 3. Tag every line

Add one tag in square brackets at the end of each line. Use a lifecycle stage when the line describes a part of an engagement, and a skill when it describes a capability. If a line truly covers two, use two tags, but no more.

| Tag | Use it for lines about |
|---|---|
| `discover` | understanding customer problems, workshops, requirements |
| `scope` | defining use cases, pilots, success criteria, prioritising |
| `integrate` | connecting to customer systems, data pipelines, deployment in their environment |
| `build` | prototypes, production applications, shipping code for customers |
| `measure` | evaluations, metrics, proving impact |
| `demo` | presenting to customers and executives, readouts |
| `hand over` | enabling customer teams, documentation, training |
| `feedback` | feeding field learnings to product and research teams |
| `coding` | languages (Python, TypeScript), software engineering practice |
| `APIs` | REST, webhooks, authentication, integrations as a skill |
| `data` | SQL, data engineering, working with messy data |
| `AI` | LLM applications, prompting, retrieval, agents, evaluation methods |
| `communication` | writing, presenting, stakeholder management, travel and on-site work |

Example of a tagged line (illustrative wording, not from a specific ad):

```markdown
- Partner with customer engineering teams to deploy LLM applications into
  their production environments  [integrate] [AI]
```

When all three ads are tagged, add a short tally at the bottom of `01-job-ads.md`:

```markdown
## Tally
| Tag | Count across 3 ads |
|---|---|
| build | 7 |
| communication | 6 |
| ... | ... |
```

## 4. Write your skills gap

1. Create `01-skills-gap.md`.
2. For every tag that appears in your tally, rate yourself 1 to 3 and give **one piece of evidence**: something you have done, not something you believe.
   - **1**: I have read about it or tried it once.
   - **2**: I have done it at work or in a real project, with help.
   - **3**: I have done it on my own, more than once, and could teach it.
3. Pick the **three gaps** you will close over the coming topics. Choose tags with a high count in the tally and a low rating.

```markdown
# Skills gap

| Tag | Rating (1-3) | Evidence |
|---|---|---|
| coding | 3 | Maintain a Python service at work; wrote its test suite |
| discover | 1 | Have never run a customer call; joined two as a listener |
| ... | ... | ... |

## My three gaps
1. <tag>: why it matters in the ads, and the first thing I will do
2. <tag>: ...
3. <tag>: ...
```

## Check your work

- [ ] `README.md` says what the folder will hold.
- [ ] `01-job-ads.md` has **three** ads, each with a link and the date you read it.
- [ ] Every responsibility and requirement line has at least one tag from the table.
- [ ] The tally counts each tag across the three ads.
- [ ] `01-skills-gap.md` has a rating **and** a piece of evidence for every tag in the tally.
- [ ] Three gaps are named, each with a reason and a first action.

## Clean up

None. Keep the folder: every later lab adds a document to it.

## Model answer (key parts)

Your ads will differ, but most learners find a pattern like this:

- **The most common tags** are usually `build`, `integrate`, `communication` and `coding`, followed by `AI` and `discover`. `feedback` appears in most ads, often only once, as a line about working with product or research teams.
- **Travel or on-site work** appears in many ads; tag it `communication` and note the stated amount, if any.
- **A strong gap list** picks gaps that the ads stress and the learner can show evidence for later, for example:
  1. `discover`: every ad mentions customer problem-finding; I will practise with the discovery-plan and transcript labs.
  2. `measure`: ads ask for proving impact; I will build a golden set and an evaluation report.
  3. `demo`: ads mention executives; I will write a run-of-show and an executive readout.
- **A weak gap list** names vague goals ("get better at AI") or picks tags that barely appear in the ads.
- **Evidence** is specific and checkable: "led the migration of our billing API to OAuth 2.0" rather than "good at APIs".
