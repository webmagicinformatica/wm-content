# Lab: Extract text, layout and receipt fields in the Foundry portal

**Goal:** run three Azure Content Understanding analyzers in the Microsoft Foundry portal and see what each returns: raw text from **Read**, a table from **Layout**, and named fields with confidence scores from **Receipt**. Then note the endpoint, analyzer ID and API version you'll use from Python in the next lab.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (https://ai.azure.com) in your browser. About 15 minutes. Content Understanding bills per page (or per minute for audio and video) analysed, plus model tokens for field extraction; a few sample files cost very little. Check the current pricing page if you plan to analyse more.

**Before you start:** continue in the Foundry project in `rg-ai901-labs` from the earlier labs. Have one image of printed text ready on your computer, for example a phone photo of a page, a product label or a shop receipt. Portal labels change from time to time: if a button has moved, look for the same words nearby.

## 1. Run the Read (OCR) analyzer

1. Open https://ai.azure.com, sign in and open your project.
2. Select **Build**, then in the left menu select **Services**.
3. Select **Document Intelligence and Content Understanding**. You see a list of analyzers grouped by category.
4. Select the **OCR (Read)** analyzer. If the portal asks you to set up model deployments for Content Understanding the first time you use it, follow its prompts and accept the suggested settings.
5. With the sample file selected, select **Run**. After a few seconds the results appear.
6. Open the **Markdown** tab: the document's text, line by line, with no table or field structure.
7. Open the **Result** tab: the same content as raw JSON, the exact data your code would receive. Find the `markdown` value near the top.
8. Upload your own image (use the upload option above the file list), select it and select **Run analysis**. Check that the text on your photo appears on the **Markdown** tab, including any handwriting the analyzer could read.

Note for yourself: Read gives you **words**, but nothing says which value is a date or a total.

## 2. Run the Layout analyzer

1. Go back to the analyzer list (use the back arrow or select **Document Intelligence and Content Understanding** again).
2. Select the **Layout** analyzer.
3. Select its sample document (it contains a table), or upload a PDF of your own that has a table, and select **Run** or **Run analysis**.
4. Open the **Markdown** tab. Headings appear as Markdown headings, and tables appear as Markdown tables with `|` separators.
5. Open the **Tables** tab. Each table is shown with its rows and columns. Note how many tables were found and the number of rows in the first one.
6. Open the **Paragraphs** tab to see the paragraphs the analyzer found.

## 3. Run the Receipt analyzer

1. Go back to the analyzer list. In the **Category** list, select **Procurement**.
2. Select the **Receipt** analyzer.
3. Select its sample receipt and select **Run**.
4. Open the **Fields** tab. It shows a friendly view of the named fields, such as the merchant name, the transaction date, the total and the line items, each with a **confidence** score between 0 and 1.
5. Write down three fields with their values and confidence scores. Note which field has the lowest score.
6. Open the **Result** tab and find one of those fields in the JSON. It has a `type`, a value key that matches the type (for example `valueString` or `valueNumber`) and a `confidence`.
7. Optional: upload your own receipt photo and run the analyzer again. Compare the confidence scores with the sample's.

## 4. Find the endpoint, analyzer ID and API version

1. With the Receipt analyzer still open, select the **Code** tab.
2. Read the Python sample and note three values:
   - the **endpoint**, which looks like `https://<your-resource>.services.ai.azure.com/`;
   - the **analyzer ID**, `prebuilt-receipt`;
   - the **API version** the sample sets (it may be a preview version).
3. Note the install command at the top of the sample, and whether it uses `--pre`.
4. Copy the endpoint into a private notes file. If the sample shows a key, do **not** copy it anywhere you share; the next lab can sign in with your Azure account instead.

## Check your work

You're done when you can show:

- the text of your own image on the **Markdown** tab of **Read**;
- a table on the **Tables** tab of **Layout**;
- three receipt fields from the **Fields** tab of **Receipt**, each with its confidence score;
- the endpoint, the analyzer ID `prebuilt-receipt` and the API version from the **Code** tab, ready for the next lab.

## Clean up

Nothing to delete: running an analysis creates no resources. If the portal deployed default models for Content Understanding in step 1, they are standard deployments billed per token, so they cost nothing while idle; the final lab deletes them with the resource group. Content Understanding charges only per page or minute analysed, so a few samples cost very little. Keep the Foundry project and your notes for the next lab, where you call the same analyzer from Python.
