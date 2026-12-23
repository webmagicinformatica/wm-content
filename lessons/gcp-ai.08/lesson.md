# Google's pre-built AI APIs: speech, translation, documents, vision, video and language

An accounts team receives thousands of supplier invoices each month as PDFs and scans. Someone types the supplier name, invoice number, date and total into the finance system by hand. It is slow, people make typing mistakes, and nobody enjoys it. Does the team need to build an AI model to fix this? Usually not. Google Cloud already offers a **pre-built AI API** that reads invoices.

## What a pre-built AI API is

An **API** (application programming interface) is a way for one piece of software to ask another to do something. A **pre-built AI API** is a ready-made AI service from Google: your application sends it audio, text, a document, an image or a video, and gets back a **structured result**, such as a transcript, a list of fields or a sentiment score.

- **Ready to call**: no model to train or tune.
- **Predictable**: the same kind of input gives the same kind of output, in a fixed format.
- **Priced per use**: you pay for what you process. Check the current pricing page for each API.

You find them in the **Google Cloud API Library**, in the Google Cloud console, where you enable the ones a project needs.

## The APIs and what they do

### Speech

- **Speech-to-Text**: turns audio and video into text. Example: transcribing customer calls so they can be searched and analysed.
- **Text-to-Speech**: turns text into natural-sounding voices. Example: the spoken menu of a phone system (an **IVR**, interactive voice response) or reading articles aloud in an app.

### Translation

- **Translation API**: translates text between many languages, for example product descriptions or support messages.
- **Document Translation**: translates whole documents and **keeps the original layout**, so a translated contract or brochure still looks like the original.

### Documents

- **Document AI**: extracts **fields** from invoices, receipts, forms and ID documents, **classifies** documents by type, and can **summarise** them. Example: pulling supplier, date and total from every invoice into the finance system.

### Images and video

- **Cloud Vision API**: finds **labels** (what is in the picture), **text**, **objects** and **landmarks** in images, and flags unsafe images for **content moderation**. Example: checking product photos uploaded by sellers.
- **Video Intelligence API**: analyses video so you can **search** it and understand its content, such as what appears and when. Example: a media company finding every clip that shows a beach.

### Language

- **Natural Language API**: finds **sentiment** (positive, negative or neutral), **entities** (people, places, products and organisations) and **content categories** in text. Example: sorting customer reviews by topic and mood.

## Pre-built API or foundation model?

Foundation models such as Gemini can also transcribe, translate and read documents. So when is a pre-built API the better choice?

| Choose a pre-built API when... | Choose a foundation model when... |
|---|---|
| The task is well defined and common, such as reading invoices | The task is open-ended or creative |
| You need a fixed, structured output every time | You need reasoning across several steps |
| You want predictable cost per item at high volume | You need to combine many kinds of input in one answer |
| You don't want to write and maintain prompts | The task changes often, and prompts can adapt quickly |

Many solutions use both. A pre-built API extracts the facts; a Gemini model then writes a summary or a reply from them.

## Agents can use them as tools

An **agent** is an AI application that reasons and uses tools to reach a goal. Pre-built APIs make good tools: an agent can call Speech-to-Text to understand a voice message, Translation to reply in the customer's language, or Document AI to read an uploaded form, then decide what to do next.

## A worked example

The accounts team's new process:

1. Invoices arrive in a Cloud Storage bucket.
2. **Document AI** extracts supplier, invoice number, date, total and tax from each one.
3. **Translation API** translates the notes on invoices from overseas suppliers.
4. The fields go into the finance system automatically. Invoices the API is unsure about go to a person to check.
5. A Gemini model drafts a short weekly summary of unusual invoices for the finance manager.

Hand typing drops sharply, and staff only handle the exceptions. Nobody trained a model: the team combined ready-made services and kept a person in charge of the unclear cases.

## Try it

1. Open the Google Cloud console in a project you own.
2. Go to **APIs & Services > Library** and search for "Document AI", "Cloud Vision" and "Natural Language".
3. Open each page and read what the API does and how it is priced. You don't need to enable anything.
4. List three tasks in your work and match each to one API, or to a foundation model.
5. Clean up: nothing was created.

Product pages change. Check the current documentation for each API.

## Exam tips

- Match the input to the API: audio to **Speech-to-Text**, documents to **Document AI**, images to **Cloud Vision**, video to **Video Intelligence**, text meaning to **Natural Language**.
- **Document Translation** keeps the original layout; the **Translation API** translates text.
- Pre-built APIs are ready to call, predictable and priced per use; foundation models suit open-ended tasks.
- Find them in the **Google Cloud API Library**; agents can use them as tools.

## Key terms

- **Pre-built AI API**: a ready-made AI service you call without training a model.
- **IVR**: interactive voice response, the spoken menu of a phone system.
- **Entity**: a named thing in text, such as a person, place or product.
- **Sentiment**: whether text expresses a positive, negative or neutral view.
- **Content moderation**: detecting unsafe or unwanted content.
