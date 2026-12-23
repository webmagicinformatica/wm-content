# Lab: Try AWS AI services in the console

**Goal:** use five AWS AI services through their console demos, with no code and no model training, and match each one to the kind of problem it solves.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. The console demos create no resources; a few requests are inside each service's free allowance or cost a fraction of a cent.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`. Copy this short review to use in the first three steps:

```text
I ordered the blue backpack last week. Delivery was quick and the zips feel strong, but one strap started to fray after two days. Customer support in Pune replaced it without fuss.
```

## 1. Analyse text with Amazon Comprehend

1. Open **Amazon Comprehend** and choose **Real-time analysis** (in the left menu, or **Launch Amazon Comprehend** first).
2. Keep **Built-in** as the analysis type, paste the review into **Input text**, and choose **Analyze**.
3. Read the **Insights** tabs:
   - **Entities**: for example `blue backpack`, `last week`, `two days`, `Pune`, with a type and confidence score each.
   - **Key phrases**.
   - **Language**: English.
   - **Sentiment**: probably **Mixed**, with scores for positive, negative, neutral and mixed.

## 2. Translate it with Amazon Translate

1. Open **Amazon Translate** and choose **Real-time translation**.
2. **Source language**: **Auto** (or **English**). **Target language**: **Hindi** or **French**.
3. Paste the review. The translation appears on the right.

## 3. Hear it with Amazon Polly

1. Open **Amazon Polly**.
2. Paste the review into the text box.
3. Choose an **Engine** (for example **Neural**) and a **Voice**, and choose **Listen**.
4. Choose a second voice, for example one with an Indian English accent such as **Kajal**, and listen again.

Polly turns text into speech. Its opposite, speech to text, is Amazon Transcribe.

## 4. Find labels in an image with Amazon Rekognition

1. Open **Amazon Rekognition** and choose **Label detection** under **Demos** in the left menu.
2. The sample image is analysed straight away.
3. Read the **Results**: labels such as **Person**, **Car** or **Road**, each with a **confidence** percentage.
4. Open **Facial analysis** or **Text in image** to see what else the demos show.

You didn't train a model: Rekognition is a pre-trained service you call with an image.

## 5. Extract text from a document with Amazon Textract

1. Open **Amazon Textract** and choose **Analyze Document** (under **Try Amazon Textract**).
2. Keep the sample document that loads.
3. Read the **Raw text** tab, then the **Forms** (key-value pairs) and **Tables** tabs.

Textract doesn't just read characters: it keeps the structure of forms and tables, which is what makes it useful for invoices and applications.

## 6. Match services to needs

Cover the right-hand column, name the service you'd use for each need, then check your answers:

| Need | Service |
|---|---|
| A chatbot that understands typed or spoken requests | Amazon Lex |
| Turning call recordings into text | Amazon Transcribe |
| Building, training and deploying your own model | Amazon SageMaker AI |
| Product recommendations for a shop | Amazon Personalize |
| Detecting the mood of customer reviews | Amazon Comprehend |

## Check your work

- You've read the sentiment Comprehend detected for the review.
- You've heard the review spoken by Polly.
- You've seen labels and confidence scores from Rekognition and extracted text from Textract.

## Clean up

Nothing to clean up: the console demos create no resources.
