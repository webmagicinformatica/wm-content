# Lab: Match AI solutions to business problems in Google AI Studio

**Goal:** try a Gemini model on sentiment, image understanding and translation, then match five business problems to the right kind of Google Cloud AI solution.

**Where and cost:** Google AI Studio (aistudio.google.com) in your browser, with a personal Google account, on its free tier. About 25 minutes.

**Before you start**

- Use a personal Google account and only public or made-up material. Don't paste anything confidential.
- Find a public image to upload, such as your own photo of a street sign or a product.

## Start a chat

1. Open **aistudio.google.com** and sign in.
2. Start a new chat (**Chat** or **Create new prompt**).
3. In the **model** selector on the right, choose a fast Gemini model (a **Flash** model, for example). Model names change, so pick the fast general model offered.

## Test sentiment

1. Paste this prompt:

   ```text
   For each review, give the sentiment (positive, negative or neutral) and the main complaint, if any, as a table.
   1. Delivery was fast and the shoes fit perfectly.
   2. The jacket arrived two weeks late and the zip was broken.
   3. It's fine. Nothing special, nothing wrong.
   4. Great price, but the colour is darker than the photo.
   5. Customer support never replied to my three emails.
   ```

2. Select **Run**. Check each row yourself. Review 4 is mixed; see how the model handles it.

## Test image understanding

1. Select the **+** or **Insert** button in the prompt box and upload your public image.
2. Ask: `List the objects you can see and any text in this image.`
3. Check the answer against the image. Note anything it missed or got wrong.

## Test translation

1. Ask: `Translate this product description into Hindi and Spanish: "Lightweight waterproof jacket with two zip pockets and a hood."`
2. Open **translate.google.com** in another tab, translate the same sentence and compare. For one-off text either works. For high volume, the Translation API, or Document Translation for whole documents that keep their layout, would be the usual choice.

## Match problems to solutions

Make a table in your notes and choose one solution for each problem, with a reason:

| Business problem | Solution | Reason |
|---|---|---|
| Read supplier invoices into the finance system | | |
| Transcribe contact-centre calls | | |
| Check seller product photos for unsafe content | | |
| Forecast weekly demand from sales data in BigQuery | | |
| An internal assistant that answers staff questions from company documents | | |

Choose from: a **pre-built API** (such as Document AI, Speech-to-Text or Cloud Vision), a **Gemini model**, **BigQuery ML**, **AutoML on Agent Platform**, or **Gemini Enterprise**.

A reasonable answer: Document AI for invoices; Speech-to-Text for calls; Cloud Vision for photos; BigQuery ML for forecasting, because the data and the analysts' SQL skills are already there; Gemini Enterprise for the internal assistant, because it connects to company data with the right permissions. Other choices can be right if your reason holds, for example a Gemini model grounded on the documents.

## Check your work

You tested sentiment, image understanding and translation with a Gemini model, and your table matches five problems to a solution with reasons.

## Clean up

Nothing to delete; AI Studio's free tier is used. If you saved any prompts in AI Studio and don't need them, delete them from your library.
