# AI careers: build a portfolio that gets noticed

Two people apply for the same job. Both write "AI skills" on their CV. One of them adds a link: a small assistant that answers questions from a public travel policy, with a one-page write-up of how it was built and tested. Guess which one the interviewer asks about. A portfolio turns a claim into evidence, and a small, real project is enough to start.

## Why a project beats a claim

Many office and technical jobs now ask for AI skills, not only AI engineering roles. Marketing, operations, HR, finance and support teams all want people who can use AI well and safely. Everyone can say they use AI. What stands out is a **real problem you solved**, shown clearly, with evidence that you checked the results.

## Good beginner projects

Pick one that matches the work you want to do:

| Project | What it shows | Built with |
|---|---|---|
| A custom assistant over public documents | You can give AI the right sources and instructions, and test it | A custom GPT, a Claude Project, a Gemini Gem or NotebookLM |
| An automation that saves time | You can connect apps and keep a human in the loop | n8n, Zapier, Make or Power Automate |
| A RAG notebook with citations | You can chunk, search and make answers cite their sources | Python in Google Colab with the Gemini API |
| A small MCP server | You can expose safe, tested tools to AI apps | Python and the `mcp` package |

Smaller and finished beats bigger and half-done. One project that works and is explained well is worth more than five ideas.

## Show the work

A short **write-up**, often the project's README, is what people actually read. Keep it to one page:

1. **The problem**: one or two sentences, in plain words. "New staff ask the same travel policy questions every week."
2. **Your approach**: what you built and why you chose that tool.
3. **A screenshot or short demo**: one image of it working is worth a paragraph.
4. **What went wrong**: the honest part. "It mixed up two versions of the policy until I removed the old file."
5. **What you checked**: your test questions and results, including what it should refuse.
6. **What you would do next.**

Publish it where people can open it: a **public GitHub repository** with the README, or a **shareable notebook** in Google Colab. Then link to it from your CV and your LinkedIn profile.

## Be honest about AI's part

Say clearly what **you** built, what the **AI** did, and how you **checked** it. For example: "I wrote the instructions and test questions; the assistant drafted the answers; I checked every answer against the policy and fixed two instructions." Interviewers value judgement and checking more than a claim that you did everything by hand. Being open about AI use is also expected in many workplaces now.

## Use only public or made-up data

A portfolio is public. Never use an employer's or a client's documents, emails, customer lists or code, even with names removed. Use:

- **Public documents**: government guides, open policies, published reports.
- **Made-up data**: a fictional company with invented policies, invoices and sales.

Before you publish, check that no API key, password or personal data appears anywhere: in the code, the notebook, the screenshots or the commit history.

## Worked example: one project card

Ravi wants to move into an operations role. His portfolio card reads:

- **Problem**: a fictional tea company's staff ask the same leave questions every week.
- **Approach**: a NotebookLM notebook over two made-up policy files, plus written instructions for a custom GPT version, compared on the same ten questions.
- **Demo**: a screenshot of an answer with its citation.
- **What went wrong**: the first version answered a pay question; he added a hand-off rule.
- **Checked**: ten test questions, two of them out of scope, all marked right after the fix.
- **Next**: an n8n workflow that sorts leave requests.

It is small, honest and easy to talk about in an interview.

## Keep learning in one direction

After the first project, choose one direction and build a second project there:

- **AI for your current job**: assistants and checks for the tasks you already do.
- **Automation**: workflows that connect apps, with people approving the risky steps.
- **AI engineering**: Python, APIs, RAG, agents and MCP.

Two projects in one direction tell a clearer story than five unrelated ones.

## Try it

1. Choose one project from the table that fits the job you want.
2. Write the problem in two sentences and list the public or made-up data you will use.
3. Build the smallest version that works, and test it with five realistic inputs, including one it should refuse.
4. Write a one-page README with the six parts above.
5. Publish it and ask one person to try it.
6. Clean up: check that no key, password or personal data is anywhere in the project.

## Common mistakes

- Starting a project too big to finish.
- A repository with code but no write-up.
- Using real work data "because it was handy".
- Hiding or overstating AI's part.

## Key terms

- **Portfolio**: a small set of published projects that show what you can do.
- **README**: the write-up at the top of a repository.
- **Made-up data**: invented sample data that belongs to no real person or company.
- **Write-up**: a short account of the problem, approach, results and lessons learned.
