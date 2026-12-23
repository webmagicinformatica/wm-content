# Lab: Assess data readiness for a gen AI use case

**Goal:** list the data a gen AI use case needs, describe each source, score it on the six data quality and accessibility checks, and plan three actions tied to stages of the ML lifecycle. This document is the first part of the business case you build in later labs.

**Where and cost:** a document or spreadsheet of your choice (Google Docs or Sheets work well), plus the Gemini app at gemini.google.com to help draft. Free with a personal Google account. About 25 minutes.

**Before you start:**

- Choose your use case. Either pick one from your own work, described in general terms, or use the example: **an assistant that answers customer questions about orders and returns** for a made-up online shop, Asha's Garden Supplies.
- If you use your own work, describe data sources by type only ("order table", "returns policy PDF"). Never paste real records, customer details or internal documents into a personal account.

## Set up the document

1. Open Google Docs (docs.google.com) and select **Blank document**, or open Google Sheets for a spreadsheet.
2. Name it `Gen AI business case: <your use case>`, for example `Gen AI business case: orders and returns assistant`.
3. Add a heading `1. Data readiness` and one sentence that states the use case.

## List the data sources

1. Insert a table (**Insert > Table** in Docs) with these columns: `Source`, `Structured or unstructured`, `Labeled or unlabeled`, `Owner`, `Where it lives`.
2. Add one row for every data source the use case needs. For the example, at least:
   - order table (order number, date, items, status)
   - returns and refunds policy (PDF)
   - delivery tracking data from the courier
   - product catalogue
   - past support emails and chat logs
3. If you are unsure what else is needed, ask the Gemini app:

   ```text
   I am planning a gen AI assistant that answers customer questions about orders and returns for a small online garden shop. List the data sources it would need, and for each say whether it is structured or unstructured. Keep it to one line per source.
   ```

   Add any source that makes sense. Ignore suggestions that do not fit your case.

## Describe each source

For each row, fill in the four columns:

1. **Structured or unstructured**: rows and columns (structured), free text, PDFs, images or audio (unstructured), or some of each (semi-structured).
2. **Labeled or unlabeled**: does each example carry a tag or answer? For instance, support emails tagged "refund" or "late delivery" are labeled; raw emails are not.
3. **Owner**: the role that can approve its use and fix problems, such as "Head of customer service".
4. **Where it lives**: the system or place, such as "online shop database", "shared drive" or "courier's portal".

Example row: `Past support emails | Unstructured | Partly labeled (tags on about half) | Customer service lead | Email system`.

## Score the six checks

1. Add a second table with the columns: `Source`, `Completeness`, `Consistency`, `Relevance`, `Availability`, `Cost`, `Format`.
2. For each source and each check, enter **Red**, **Amber** or **Green**, followed by a one-line reason. For example, Consistency: `Amber: two tag sets, "refund" and "money back", mean the same thing.`
3. Use these questions:
   - **Completeness**: are there big gaps, such as missing months or empty fields?
   - **Consistency**: are formats and definitions the same across sources?
   - **Relevance**: is it about this task?
   - **Availability**: can the assistant reach it when needed, or is it locked in an old system?
   - **Cost**: is storing, moving and processing it affordable?
   - **Format**: can tools use it as it is, or are some files scanned images?
4. If you want a second opinion, paste only your table (no real data) into the Gemini app and ask: `Challenge my red, amber and green scores. Which ones look too generous?` Change a score only if you agree with the reason.

## Plan three actions

1. Find the lowest scores (red first, then amber).
2. Under a heading `Actions`, write three actions that would raise them. For each, name the **ML lifecycle stage** it belongs to: ingestion, preparation, training, deployment or management. Examples:
   - `Agree one list of support tags and map the old tags to it.` Stage: preparation.
   - `Set up a daily feed of courier tracking data instead of a monthly export.` Stage: ingestion.
   - `Name an owner to keep the returns policy current and re-check answers after each change.` Stage: management.
3. Add one sentence saying which action you would do first, and why.

## Check your work

Your data readiness table covers every source with six scores (completeness, consistency, relevance, availability, cost and format) and a reason for each, and you list three actions with their lifecycle stage.

## Clean up

Nothing to delete. Keep the document: the business case lab builds on it. Delete the Gemini chat from your activity if you don't want to keep it.
