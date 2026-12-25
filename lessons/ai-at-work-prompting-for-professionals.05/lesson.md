# Give it your material: documents, files and long inputs

You need a summary of last week's project meeting. You could ask an AI assistant "What should be in a project meeting summary?" and get a sensible general list. Or you could give it the actual notes and get your meeting's decisions, owners and dates. The second is far more useful, and it is just as easy.

## Your material beats general knowledge

An assistant's general knowledge is broad but generic. It knows what meetings usually decide, what reports usually say and what customers usually want. It does not know what your meeting decided. When you give it your own material, such as notes, reports, emails, spreadsheets or PDFs, it can work from facts instead of typical guesses.

Giving AI your documents is like giving a new colleague the project folder instead of asking them to guess what is in it.

## Two ways to give it material

- **Attach a file.** All the main assistants, including ChatGPT, Claude, Gemini and Microsoft Copilot, let you upload documents, spreadsheets and PDFs. File types and size limits vary, so check the current help pages if an upload fails.
- **Paste the text.** For notes, emails and short documents, pasting is often quickest.

When you paste, **mark where the material starts and ends**. A heading, a line of dashes or quotation marks all work. This stops the assistant from confusing your instructions with the text you want it to work on.

```text
MEETING NOTES START
...
MEETING NOTES END
```

## Material first, question after

For long inputs, put the material first and your question after it. Putting the material first and the question after it tends to give better answers with long documents. Then anchor the question to the material:

> Use only the material above. If the answer is not in it, say so.

That one sentence changes the assistant's behaviour. Without it, it may mix your document with its general knowledge, and you will not be able to tell which is which.

## Ask it to show where each claim comes from

To make an answer easy to check, ask the assistant to point to its sources inside your material:

> For each point, quote the sentence from the notes it comes from.

Now every claim has a short quote next to it. If a point has no quote, or the quote does not say what the point claims, you know to look closer. This takes seconds to read and catches many misreadings.

## Long documents: summary first, then questions

With a long report, do not start with your most detailed question. Ask for a structured summary first, for example "a summary with headings for each section, under 300 words". Check it matches your understanding of the document. Then ask your detailed questions, one at a time. You will spot misreadings early, before they spread into later answers.

## Spreadsheets and exports

Tables are where assistants slip most easily. Help them:

- Say what each column means, especially abbreviations and codes.
- Say exactly what you want calculated: "total by region", "change from last month as a percentage".
- Ask it to show the calculation for each figure.
- **Check the key numbers yourself** in the spreadsheet before you use them. An assistant can misread a row or make an arithmetic slip and still sound sure.

## What not to upload

Your material is valuable precisely because it is specific, and that is also why it can be sensitive. Do not upload confidential, personal or customer data, such as contracts, payroll, customer lists, health details or unreleased results, unless your company has approved both the tool and that use. When in doubt, replace names and numbers with placeholders, or use made-up material for practice.

## Worked example: messy notes to an action list

Here are made-up notes from a project meeting at Riverbend Retail:

```text
NOTES START
Kavya: website launch still 14 May? Dev says yes if
images arrive by Fri. Rahul to chase design agency by Fri.
Budget ok. Meera worried about the returns page,
needs legal review, who? Agreed: soft launch to staff first.
NOTES END

Use only the notes above. List the decisions, then a
table of actions with columns: Action, Owner, Due date.
Quote the line each item comes from. If an owner or
date is missing, write [CHECK].
```

The answer lists two decisions (launch stays on 14 May if images arrive, and a soft launch to staff first), and an action table. "Chase design agency" has Rahul as owner and Friday as the due date. "Legal review of the returns page" has [CHECK] as owner, because nobody was named. Each row quotes its line. Kavya can confirm the [CHECK] items in a two-line message and send the summary the same day.

## Try it

1. Write or copy some made-up meeting notes with a few names, dates and one unclear point.
2. Paste them between clear start and end markers.
3. Ask for decisions and an action table, using only the notes, with quotes and [CHECK] for gaps.
4. Check each row against its quote.

## Common mistakes

- Asking a general question when you have the actual document.
- Pasting material without clear start and end markers.
- Putting a long document after the question instead of before it.
- Trusting totals and percentages from a spreadsheet without recalculating them.
- Uploading real confidential or personal data into a tool your company has not approved.

## Key terms

- **Material**: your own documents, notes, emails or data that you give the assistant to work from.
- **Delimiter**: a marker such as a heading or quotation marks that shows where pasted material starts and ends.
- **Anchoring**: telling the assistant to use only your material and to say when the answer is not in it.
- **Upload**: attaching a file to the chat instead of pasting its text.
