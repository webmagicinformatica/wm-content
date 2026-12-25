# Lab: Summarise a long report and check three claims

## Goal

You will upload a long public report to an assistant, ask for a one-page brief for a named reader with a page reference for every point, then open the report at three of those pages and check the claims and numbers yourself. You finish with a better request saved in your notes.

## Where and cost

- **Where:** your web browser, a PDF viewer (your browser can open PDFs) and one of your assistants that accepts file uploads.
- **Time:** about 15 minutes.
- **Cost:** nothing. Free plans only; no card needed. File upload limits on free plans differ between assistants and change often; if your upload is refused, try your other assistant or check its current plan page.

## Before you start

- Open your "AI notes" document and add a heading: `Report summary check`.
- You will use a public report, so there is no privacy problem. Never upload confidential work documents to a personal account.

## 1. Download a long public report

Use the World Health Organization's annual statistics report, **World health statistics**. WHO publishes a new edition each year as a free PDF of well over 50 pages, full of tables, charts and numbers, which makes it a good test.

1. In a search engine, search for `World health statistics WHO report`.
2. Open the result on the **who.int** website (the official WHO site) for the most recent edition, for example "World health statistics 2025: monitoring health for the SDGs". Check that the address starts with `https://www.who.int/`.
3. On the publication page, select **Download** (or the PDF link) and save the file.
4. Open the PDF and note how many pages it has.

If you cannot get it, use another long annual report from an official publisher instead, such as the **World Bank Annual Report** (search for `World Bank Annual Report PDF` and use the **worldbank.org** result). The steps are the same.

One detail matters later: the page number your PDF viewer shows (for example "page 34 of 96") can differ from the number printed on the page, because covers and contents pages come first. Decide which one you will use and tell the assistant.

## 2. Upload it and ask for a brief

1. In your assistant, start a new chat.
2. Attach the PDF: click the **+** or paperclip icon next to the message box, choose **Upload a file** (or similar) and select the PDF. Wait until the upload finishes.
3. First, check what it could read. Send:

```text
Before you summarise: could you read the whole file? How many pages does it have, and
which pages or sections could you not read?
```

Compare the page count with what your PDF viewer showed. If it could not read everything, note that in your notes.

4. Now send the brief request:

```text
Write a one-page brief for Meera, a programme manager at a small health charity, who has
five minutes to read it. Cover: the three most important findings, the key numbers, and
one risk or gap the report highlights. Use bullet points.
After each bullet, give the page number, using the page numbers my PDF viewer shows
(the cover is page 1). For every number, quote the sentence it comes from.
```

5. Copy the brief into your notes.

What you should see: a set of bullets, each with a page number and quoted sentences for the numbers.

## 3. Check three claims against the PDF

1. Pick the three bullets that matter most, ideally ones with numbers.
2. For each one, go to that page in your PDF viewer (use the page box or press **Ctrl+F** / **Cmd+F** and search for a few words of the quoted sentence).
3. Check three things:
   - Does the page say what the bullet says?
   - Is the number exactly the same, with the same year, unit and group (for example "per 100 000 population" or "women aged 15 to 49")?
   - Is the quote really on that page?
4. In your notes, add a row per claim:

| Bullet | Page given | Right or wrong | What I found |
|---|---|---|---|
| | | | |

Common problems to look for: a number from a table read from the wrong row or year, a page number that is off by a few pages, and a conclusion the report does not actually make.

5. Ask what was left out:

```text
What important points did you leave out of this brief? List them with page numbers.
```

Check one of the points it lists the same way.

6. If any check failed, tell the assistant exactly what was wrong, for example: `Bullet 2 gives the wrong year: page 34 shows that figure for an earlier year. Correct it.` Then check the corrected bullet again.

## 4. Write your improved request

In your notes, write one or two lines on what was right and what was wrong, then write the request you would use next time. For example, you might add "Use only numbers that appear in the text, not in charts" or "Name the table each number comes from".

## Check your work

- Your notes hold the brief the assistant wrote.
- Your notes hold three checked claims, each marked right or wrong, with the page numbers you checked.
- Your notes hold your improved request for next time.

## Clean up

Nothing to clean up. Keep your notes document: later labs add to it. If you don't want the uploaded report kept in the assistant, delete the chat.
