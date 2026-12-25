# Lab: Research a question and check every source

## Goal

You will research one question with an assistant's web search or deep research mode, open every source it cites and mark whether it supports the claim. Then you ask a plain chat, with search off, for sources on the same question and check those too. You finish with a short answer of your own that cites only sources you verified.

## Where and cost

- **Where:** your web browser, one or two of your assistants and a normal search engine.
- **Time:** about 15 minutes, plus a few minutes of waiting if you use deep research.
- **Cost:** nothing. Free plans only; no card needed. Deep research may be limited to a few runs on free plans, or not offered; if so, use the normal web search mode. Check the current plan page if you want details.

## Before you start

- Open your "AI notes" document and add a heading: `Source check`, with this table:

| # | Source (title and publisher) | Link | Result | Kind of source |
|---|---|---|---|---|
| | | | | |

For **Result**, use one of three labels: **supports the claim**, **does not support it**, or **broken** (the link doesn't open, or the page doesn't exist).

## 1. Pick a question and run it with search

1. Choose one of these questions:
   - Do short breaks during the working day improve office workers' wellbeing or productivity?
   - Does working from home change how many hours people work?
   - Does sleeping less than six hours a night affect memory in adults?
2. Open your assistant and start a new chat.
3. Turn on web search or deep research. In most assistants it is a button under the message box or in the tools or **+** menu next to it, labelled **Search**, **Web search**, **Deep research** or **Research**.
4. Send your question with instructions for the sources:

```text
[your question]
Use sources only from government or official health websites, universities or
peer-reviewed papers, preferably from the last five years. Cite every claim. For each
source, give the title, the publisher, the link and the sentence that supports the claim.
```

5. If you used deep research, the assistant may ask a clarifying question or show a plan first; answer it briefly and let it run. It can take several minutes.

## 2. Open and mark every cited link

1. For each source in the answer, add a row to your table.
2. Open the link in a new tab. Then:
   - If the page doesn't open, shows "page not found", or the title doesn't match, mark it **broken**.
   - If it opens, press **Ctrl+F** (**Cmd+F** on a Mac) and search for a few words of the supporting sentence the assistant gave. Read the paragraph around it.
   - If the page says what the answer claims, mark **supports the claim**. If it says something weaker, different or nothing at all on the point, mark **does not support it**.
3. Fill in **Kind of source**: original (a study, official data or an official guidance page) or secondary (a news article or blog that reports someone else's work). Where a secondary source reports a study, try to find the original study and check that instead.

What you should see: most links usually work, but it is common to find at least one that says something weaker than the answer (for example "some workers" turned into "all workers") or a claim attached to a page that doesn't mention it.

## 3. Ask a plain chat for sources, with search off

1. Start a new chat. Make sure web search is off (and deep research is not selected). If your assistant does not let you turn search off, add `Do not search the web; answer from what you already know.` to the prompt.
2. Send:

```text
[your question]
List five sources that answer this question: for each, the authors, title, journal or
publisher, year and a link.
```

3. Check each of the five sources the same way: open the link, and if it doesn't work, search for the exact title in quotes in a search engine or a scholarly search engine such as Google Scholar.
4. Add a row for each in your table.

What you might see: references that look perfect, with real authors and real journals, but an article you cannot find anywhere, or a link to a different paper. A real journal name is not proof that the article exists. Mark these **broken** and note "probably invented".

## 4. Write your own answer

1. Look at your table and keep only the sources marked **supports the claim**, preferring original sources.
2. Write a three-sentence answer to your question in your own words. After each claim, put the source number from your table in brackets, for example `(source 2)`.
3. Add one line: how many sources the search mode gave, how many supported their claims, and how many of the plain chat's five sources were real.

## Check your work

- Your notes list every source from both runs with its result: supports the claim, does not support it, or broken.
- At least one weak or fake reference is caught and marked. If every source checked out, note that, and write which of the plain chat's sources was the hardest to confirm and why.
- Your three-sentence answer cites only sources you verified yourself.

## Clean up

Nothing to clean up. Keep your notes document: later labs add to it.
