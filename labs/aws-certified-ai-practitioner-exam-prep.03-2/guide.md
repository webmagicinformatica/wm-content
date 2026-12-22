# Lab: Label an image with Rekognition and read a form with Textract

**Goal:** You will see two AWS AI services work on real input. Amazon Rekognition will label a photo and show a confidence score for each label. Amazon Textract will read a form and return its fields as key-value pairs. You will finish with one clear note on when to use each service.

**Where and cost:** This lab runs in your own AWS account, in the AWS console in your browser, in US East (N. Virginia) us-east-1. It takes about 12 minutes.

- Every upload to a console demo is a real API call, and it is billed like one.
- A handful of Rekognition calls and one or two Textract pages usually cost a few cents at most. Your account may also have Free Tier credits.
- Prices and free allowances change. Check the current Amazon Rekognition and Amazon Textract pricing pages and your budget before you start.
- Textract form and table analysis costs more per page than plain text detection, so upload only one or two pages.

## Before you start

1. Continue as the admin user you used in the previous lab, with the console Region set to US East (N. Virginia) us-east-1. You can see the Region in the top bar.
2. Have three images ready on your computer, as JPEG or PNG files:
   - a street or office scene, ideally with no recognisable faces;
   - a clear photo of a sign, for example a shop sign or a street name;
   - any harmless image, for example a cup of tea or a plant.
3. Do not upload real personal documents, ID cards or photos of people who have not agreed. Textract has its own sample forms, so you don't need a document of your own.
4. Open a text file or a notebook for your notes.

## Detect labels in a photo with Rekognition

1. In the console search bar, type `Rekognition` and open **Amazon Rekognition**.
2. In the left menu, under **Demos**, choose **Label detection**.
3. The page shows a sample image and its results first. Choose **Upload** and select your street or office photo.
4. Look at the **Results** panel. Each label is a word such as "Car", "Building" or "Office", with a confidence score as a percentage.
5. Write down three labels with their scores. Note one label with a high score and one with a lower score.
6. Expand **Request** and **Response** under the results. The response is the JSON that an application would receive. Each label has a `Name` and a `Confidence` value.

A confidence score is the model's estimate of how sure it is, not a guarantee. An application usually ignores labels below a threshold that you choose.

## Read text and check moderation

1. In the left menu, under **Demos**, choose **Text in image**. Some console versions call this page **Text detection**.
2. Choose **Upload** and select your sign photo. The results list the words and lines Rekognition found, each with a confidence score. Boxes on the image show where each word was found.
3. Write down the text it found and whether it read everything correctly.
4. In the left menu, choose **Content moderation**. Some console versions call this page **Image moderation**.
5. Choose **Upload** and select your harmless image. The results should show no moderation labels, or an empty list. This is what a safe image looks like to an application.

## Read a form with Textract

1. In the console search bar, type `Textract` and open **Amazon Textract**.
2. In the left menu, choose **Analyze Document**. The demo page may already show a sample document.
3. If it doesn't, use the sample document option on the page to pick one of the sample forms. An employment application or a similar form works well. The exact control name can change, so see the current Amazon Textract documentation if you can't find it.
4. If a configuration panel is shown, make sure **Forms** and **Tables** are turned on, then apply the configuration.
5. When the analysis finishes, open the result tabs in turn:
   - **Raw text**: every line of text, in reading order, with no structure. This is what plain OCR (optical character recognition) gives you.
   - **Forms**: key-value pairs, for example a key such as "Name:" matched to the value written next to it, each with a confidence score.
   - **Tables**: rows and cells kept in their grid, which you can download.
6. You may also see other tabs, such as **Layout**, **Queries** or **Signatures**. You can look at them, but you don't need them for this lab.
7. Write down three key-value pairs from the **Forms** tab.

## Compare the two services

1. In your notes, write one task where Textract beats plain OCR. For example: "Pull the applicant name and date from 5,000 scanned forms into a database. Plain OCR gives a block of text, but Textract keeps each value linked to its field."
2. Write one task where Rekognition is the right service. For example: "Tag uploaded product photos with what they show, and flag unsafe images before they are published."

### Optional: the same Rekognition calls from the AWS CLI

You can repeat the Rekognition calls from your own computer. This needs AWS CLI version 2 installed and configured with your admin credentials. Run the commands in the folder that holds your images:

```bash
aws rekognition detect-labels --image-bytes fileb://street.jpg --max-labels 10 --region us-east-1 --query 'Labels[].[Name,Confidence]' --output table
aws rekognition detect-text --image-bytes fileb://sign.jpg --region us-east-1 --query 'TextDetections[?Type==`LINE`].[DetectedText,Confidence]' --output table
aws rekognition detect-moderation-labels --image-bytes fileb://plant.jpg --region us-east-1
```

What to expect:

- The first command prints a table of up to 10 labels and their confidence scores.
- The second prints each line of text found on the sign.
- The third prints JSON with an empty `ModerationLabels` list.

## Check your work

You are done when your notes contain:

- Rekognition labels with their confidence scores for your street or office photo;
- Textract key-value pairs from the sample form's **Forms** tab;
- one task where Textract beats plain OCR and one where Rekognition is the right service.

## Clean up

Nothing to delete. Console demos keep no resources, and the next lab doesn't use anything from this one. Delete any images you downloaded or saved for this lab if you no longer need them. Never upload real personal documents to a demo.
