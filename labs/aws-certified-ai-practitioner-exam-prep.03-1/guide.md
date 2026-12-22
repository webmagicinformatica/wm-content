# Lab: Analyse, translate and speak a customer review with Comprehend, Translate and Polly

**Goal:** Use three pre-trained AWS AI services in a chain, without training any model. Amazon Comprehend finds the sentiment, entities, key phrases and personal data in text. Amazon Translate turns a customer review into Spanish. Amazon Polly reads the Spanish text aloud.

**Where and cost:** Your own AWS account, in the AWS console in your browser, in US East (N. Virginia) `us-east-1`. The lab takes about 12 minutes. All three services charge by the amount of text you send. A few short requests usually cost a fraction of a cent, and free allowances for new accounts change over time. Check the Comprehend, Translate and Polly pricing pages and keep an eye on your budget.

## Before you start

- Sign in as the admin user you set up when you secured your account, not as the root user.
- In the Region selector in the console's top bar, check that it shows **US East (N. Virginia)**.
- Keep a text editor open. You will paste text into it between steps.

Copy this made-up customer review into your editor. You will use it in Comprehend and Translate:

```text
I ordered the Aurora desk lamp from Brightway Stores on Monday and it arrived in Pune two days later. The light is warm and bright, but the power cable is too short. The support team in Chennai replaced it quickly. Overall I am happy with it.
```

## Step 1: Analyse the review with Amazon Comprehend

1. In the console search bar, type `Comprehend` and open **Amazon Comprehend**.
2. In the left navigation pane, choose **Real-time analysis**.
3. Under **Input data**, keep **Analysis type: Built-in**.
4. Paste the review into the **Input text** box and choose **Analyze**.
5. Scroll down to **Insights** and open each tab in turn:
   - **Entities:** Look for names Comprehend recognised, each with a type and a confidence score. Expect entities such as *Brightway Stores* (organisation), *Pune* and *Chennai* (locations) and *Monday* (date). Your exact list and scores may differ.
   - **Key phrases:** Note phrases such as *the power cable* and *the support team*.
   - **Sentiment:** Comprehend returns one of Positive, Negative, Neutral or Mixed, with a score for each. This review has praise and one complaint, so it usually comes back Positive or Mixed. Write down the result and its score.
6. Note the **Language** tab too. It should detect English (`en`).

Console labels and tab names can change. If yours look different, check the current Amazon Comprehend documentation.

## Step 2: Find personal data with PII detection

PII means personally identifiable information: details such as a name, a phone number or an email address that can identify a person.

1. Clear the **Input text** box and paste this made-up message:

   ```text
   Hi, this is Asha Rao. Please call me back on 555-0100 or email asha.rao@example.com about order 48213.
   ```

2. Choose **Analyze**.
3. Under **Insights**, open the **PII** tab. You should see entries such as a **NAME** (Asha Rao), a **PHONE** (555-0100) and an **EMAIL** (asha.rao@example.com), each with a confidence score.
4. Note whether the order number was flagged. This is a quick reminder that PII detection gives predictions with confidence scores, not guarantees.

Never paste real personal data into a lab.

## Step 3: Translate the review with Amazon Translate

1. In the console search bar, type `Translate` and open **Amazon Translate**.
2. In the left navigation pane, choose **Real-time translation**.
3. Set **Source language** to **English (en)**, or leave it on **Auto (auto)**.
4. Set **Target language** to **Spanish (es)**.
5. Paste the original review into the source text box. Choose **Translate** if the console shows the button. Otherwise the translation appears as you type.
6. Copy the Spanish text from the target box into your editor. You need it for the next step.

## Step 4: Speak the translation with Amazon Polly

1. In the console search bar, type `Polly` and open **Amazon Polly**.
2. In the left navigation pane, choose **Text-to-Speech**.
3. Set **Engine** to **Neural**.
4. Set **Language** to a Spanish option, for example **Spanish, US**.
5. Set **Voice** to a neural voice for that language, for example **Lupe**. The list shows only the voices that support the engine you chose.
6. Replace the sample text in the **Input text** box with your Spanish translation.
7. Choose **Listen** and play the audio.
8. Choose **Download**. Your browser saves an MP3 file, which is Polly's default output format.

## Optional: the same chain with the AWS CLI

If you already have the AWS CLI installed and configured on your own computer, these commands do the same work. Each command prints its result as JSON. The last one writes `review-es.mp3` to your current folder.

```bash
aws comprehend detect-sentiment --region us-east-1 --language-code en --text "The light is warm and bright, but the power cable is too short."
aws comprehend detect-entities --region us-east-1 --language-code en --text "I ordered a lamp from Brightway Stores and it arrived in Pune on Monday."
aws comprehend detect-pii-entities --region us-east-1 --language-code en --text "Hi, this is Asha Rao. Please call me back on 555-0100."
aws translate translate-text --region us-east-1 --source-language-code en --target-language-code es --text "The light is warm and bright, but the power cable is too short."
aws polly synthesize-speech --region us-east-1 --engine neural --voice-id Lupe --output-format mp3 --text "La luz es cálida y brillante." review-es.mp3
```

What to expect from each command:
- `detect-sentiment` returns a `Sentiment` value and a `SentimentScore` block.
- `translate-text` returns the Spanish text in `TranslatedText`.
- `synthesize-speech` prints the content type `audio/mpeg` and saves the audio file.

## Check your work

You are done when you have all four of these:
- The **sentiment** of the review, with its score.
- The **entities** Comprehend found in the review.
- The review's **Spanish translation** from Translate.
- An **MP3** of that translation spoken by a Polly neural voice.

Before you finish, write one line naming which service did each job. This is the kind of matching the exam asks you to do.

## Clean up

Nothing to delete. Real-time analysis in the Comprehend, Translate and Polly consoles keeps no resources in your account. Delete the downloaded MP3 from your computer if you like.

Keep your budget and MFA settings for the rest of the labs. The next lab, on Rekognition and Textract, needs nothing from this one.
