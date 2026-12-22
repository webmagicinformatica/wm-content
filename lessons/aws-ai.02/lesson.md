# AWS AI services for images, documents and recommendations: Rekognition, Textract and Personalize

A delivery company photographs every parcel. A finance team scans hundreds of invoices a day. An online shop wants each visitor to see products they are likely to buy. These look like three separate machine learning projects. On AWS, each one already has a managed service that does the job through an API.

## What these services are and why they matter

Amazon Rekognition, Amazon Textract and Amazon Personalize are **pre-trained AI services**. AWS has built and trained the models. You send your data to an API and get structured results back.

- You don't train a model from scratch or manage servers.
- You don't need machine learning (ML) expertise.
- You pay for what you use, for example per image or per page. Check the current pricing page for each service.

| Service | Input | What you get back |
|---|---|---|
| Amazon Rekognition | Images and video | Labels, faces, text, moderation results |
| Amazon Textract | Scanned documents and photos of pages | Text plus structure: forms, tables, query answers |
| Amazon Personalize | User interaction data | Real-time recommendations |

## Amazon Rekognition: images and video

Rekognition is a computer vision service. Its main features:

- **Label detection**: objects, scenes and activities in an image, such as car, person or building. Each label has a **confidence score**, a percentage that says how sure the model is.
- **Faces**: detect faces, describe them, and compare one face with another.
- **Text in images**: short text, such as the words on a road sign.
- **Content moderation**: flag images that may be unsafe or inappropriate, so a platform can review uploads before they go live.
- **Custom Labels**: train Rekognition to find your own objects, such as your company's product parts, with a set of your own labeled images. Check the current documentation for this feature's status and Regions.
- **Video analysis**: similar analysis on stored video and streaming video.

## Amazon Textract: beyond plain OCR

Optical character recognition (OCR) turns a scanned page into a stream of characters. You get the words, but not what they mean on the page. Textract returns the raw text and also keeps the structure:

- **Forms**: key-value pairs, such as "Invoice number" linked to its value.
- **Tables**: rows and cells, so each line item stays with its price.
- **Queries**: a plain question, such as "What is the due date?", answered from the page.
- Specialised analysis for expense documents (invoices and receipts) and identity documents. Check the current documentation for the full feature list.

A rule of thumb: short text in a photo, like a sign, is a Rekognition task. A document where layout matters, like a form or an invoice, is a Textract task.

## Amazon Personalize: recommendations

Personalize builds recommendation models from **interaction data**: records of which user did what with which item, and when. Views, clicks and purchases are typical examples. You can add details about items and users too. Personalize trains the model for you, with no ML code from you.

Your application then asks for recommendations. Personalize answers in real time with a ranked list of items, such as "recommended for you" or "customers who viewed this also viewed". It can also produce recommendations in batch. It needs enough interaction history to learn from; check the current documentation for data requirements.

## Related services you may see

- **Amazon Comprehend Medical** extracts medical information, such as conditions, medications and dosages, from unstructured clinical text.
- **Amazon Kendra** is an intelligent search service that lets people search company documents by asking questions in natural language.

## AI service, foundation model or custom model?

| Choose | When |
|---|---|
| A managed AI service | The task matches what the service already does (labels, forms, recommendations). Fastest, no ML skills needed. |
| A foundation model, for example through Amazon Bedrock | The work is open-ended: summarising a document, answering free-form questions, following flexible instructions. |
| A custom model in Amazon SageMaker AI | Your data or task is unique, no service covers it, and you need full control over training. |

A good habit: start with the most managed option that meets the need, and move to more effort only when it falls short.

## Worked example: one online store, three services

1. Sellers upload product photos. Rekognition content moderation flags unsafe images, and labels suggest a product category.
2. Supplier invoices arrive as scans. Textract extracts the invoice number and total as key-value pairs, and the line items as a table, for the accounting system.
3. When a visitor opens the home page, the store sends the visitor's user id to Personalize and shows the ranked items it returns.

The same calls from the AWS command line look like this. Replace the bucket name with a bucket you own, in the same Region you call the service in.

```bash
aws rekognition detect-labels \
  --image '{"S3Object":{"Bucket":"amzn-s3-demo-bucket","Name":"street.jpg"}}' \
  --max-labels 5

aws textract analyze-document \
  --document '{"S3Object":{"Bucket":"amzn-s3-demo-bucket","Name":"invoice.png"}}' \
  --feature-types FORMS TABLES
```

The first command returns JSON with a `Labels` list; each label has a `Name` and a `Confidence`. The second returns a list of `Blocks`: lines and words, `KEY_VALUE_SET` blocks for form fields, and `TABLE` and `CELL` blocks for tables. There is no model to train and no server to run.

## Try it

Each analysis may be billed per image or per page. The amounts for a few tries are small, but check the current pricing pages and your Free Tier status first. Use only harmless sample images, never real personal documents.

1. Sign in to the AWS console and pick a Region where both services are available, such as US East (N. Virginia) us-east-1.
2. Open Amazon Rekognition. In the left menu, find the demos and choose **Label detection**. Upload a photo of a street or an office and note the labels and confidence scores.
3. Choose **Text in image** and try a photo of a sign.
4. Open Amazon Textract and choose **Analyze Document**. Use a sample document the console offers and compare the raw text, forms and tables results. If the page names differ, check the current documentation.
5. Write down one task that suits Rekognition and one that suits Textract.
6. Clean up: nothing to delete. Console demos keep no resources.

## Exam tips

- Match the input type first: images or video point to Rekognition, scanned forms, invoices and tables point to Textract, and user behaviour with the word "recommend" points to Personalize.
- Rekognition can read short text in a photo, but when a question mentions forms, key-value pairs or tables, the answer is Textract.
- Clinical notes with conditions and medications point to Comprehend Medical. Natural language search across company documents points to Kendra.
- These services are pre-trained and need no ML expertise. For a common task and a team with no data scientists, prefer the managed AI service over a custom SageMaker AI model.

## Key terms

- **Pre-trained AI service**: a managed API backed by a model AWS has already trained.
- **Label**: an object, scene or activity Rekognition finds in an image.
- **Confidence score**: a percentage that says how sure the model is about a result.
- **Content moderation**: detecting images that may be unsafe or inappropriate.
- **OCR**: optical character recognition, turning an image of text into characters.
- **Key-value pair**: a form field name linked to its value.
- **Interaction data**: records of which user did what with which item, and when.
