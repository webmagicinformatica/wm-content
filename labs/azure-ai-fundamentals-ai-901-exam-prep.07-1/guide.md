# Lab: Analyse text with a model and with Azure Language, then from Python

**Goal:** summarise a product review and judge its sentiment with your gpt-5.4-mini deployment, try language detection and PII redaction in Azure Language in Foundry Tools, then write `analyze.py`, which prints a label's language with its confidence and an invoice with the personal data redacted.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal and Python in Azure Cloud Shell (Bash) in your browser. About 25 minutes. Nothing new is created: Azure Language runs on your existing Foundry resource. You pay a tiny amount for the model's tokens and for the few text records Azure Language analyses; check the current pricing page for details.

**Before you start:** continue in the Foundry project with the gpt-5.4-mini deployment from the earlier labs. If your deployment has another name, use it instead. Portal labels change from time to time: if a button has moved, look for the same words nearby.

## 1. Summarise a review with the model

1. Open https://ai.azure.com and your project. Select **Build** > **Models**, select your `gpt-5.4-mini` deployment and open it in the playground. Select **New chat** if an earlier chat is showing.
2. Replace the **Instructions** with:

   ```text
   You are an AI assistant that analyzes and summarizes text.
   ```

3. Send this prompt (press Ctrl+Enter for a new line inside the box):

   ```text
   Summarize this review as a single short paragraph, then give its overall sentiment (positive, negative, neutral or mixed):

   The new home computer arrived last week. Its colour graphics and sound are far better than anything else at this price, and plenty of games are already available. The keyboard feels flimsy, though, and the manual is confusing for beginners. Disk drives are still expensive. Even so, it is one of the most exciting machines on the market.
   ```

4. Expect a short paragraph and a sentiment of **mixed** (or mostly positive). Copy the summary into a notes file: it's part of your proof for this lab.

## 2. Detect a language in Azure Language

1. Select **Build** and, if asked, don't save the model configuration. In the left menu, select **Services**.
2. Select **Language**, then **Language detection**.
3. Select the **Edit** icon above the input box and paste this label text:

   ```text
   CPC 464
   Art.-Nr.: 31020
   220-240 V ~ 50 Hz
   Hergestellt in Korea
   SCHNEIDER RUNDFUNKWERKE AG
   Bundesrepublik Deutschland
   ```

4. Select **Detect**. Expect **German** with a confidence score close to 1. Open the JSON view of the result and find the language name, the ISO code `de` and the confidence score.

## 3. Redact PII from an invoice

1. In the **Type** drop-down, select **Text PII Redaction** (or go back to **Services** and select **Azure Language - Text PII Redaction**).
2. Select the **Edit** icon and paste:

   ```text
   Tailspin Toys Ltd
   Invoice, 14 September 1984
   Customer: Margaret Ellis
   128 High Street, Reading, Berkshire RG1 2AB
   Telephone: 021 685 4215
   Item: ZX Spectrum 48K home computer. Price: £79.00
   ```

3. Select **Detect**. Read the JSON: `redactedText` shows the name, address and phone number as asterisks, and each entry under `entities` has a `text`, a `category` (such as `Person`, `Address` or `PhoneNumber`) and a `confidenceScore`.

## 4. Copy the endpoint and key into Cloud Shell

1. Select the **Code** tab on the right. Note the **endpoint**, which looks like `https://<your-resource>.cognitiveservices.azure.com/`, and the **key**. If the key isn't shown there, use the **API key** on your project's **Home** page: it belongs to the same Foundry resource.
2. Open https://portal.azure.com in a new tab and start **Cloud Shell** (**Bash**).
3. Set the endpoint, then type the key without it appearing on screen or in your history:

   ```bash
   export LANGUAGE_ENDPOINT="https://<your-resource>.cognitiveservices.azure.com/"
   read -s -p "Language key: " LANGUAGE_KEY && export LANGUAGE_KEY && echo
   ```

   Paste the key at the prompt and press Enter. Never put the key in a file you share.

## 5. Write and run analyze.py

1. Create a folder and a virtual environment, and install the SDK:

   ```bash
   mkdir -p ~/text-analysis && cd ~/text-analysis
   python3 -m venv .venv
   source .venv/bin/activate
   pip install azure-ai-textanalytics
   ```

2. Create the script (or use `code analyze.py` and paste the Python part):

   ```bash
   cat > analyze.py <<'EOF'
   import os
   from azure.ai.textanalytics import TextAnalyticsClient
   from azure.core.credentials import AzureKeyCredential

   client = TextAnalyticsClient(
       endpoint=os.environ["LANGUAGE_ENDPOINT"],
       credential=AzureKeyCredential(os.environ["LANGUAGE_KEY"]),
   )

   label = ("CPC 464\nArt.-Nr.: 31020\nHergestellt in Korea\n"
            "SCHNEIDER RUNDFUNKWERKE AG\nBundesrepublik Deutschland")
   invoice = ("Tailspin Toys Ltd. Invoice, 14 September 1984. Customer: Margaret Ellis, "
              "128 High Street, Reading, Berkshire RG1 2AB. Telephone: 021 685 4215. "
              "Item: ZX Spectrum 48K home computer. Price: 79.00 GBP.")

   doc = client.detect_language([label])[0]
   if doc.is_error:
       print("Language detection failed:", doc.error.message)
   else:
       lang = doc.primary_language
       print(f"Language: {lang.name} ({lang.iso6391_name}), confidence {lang.confidence_score}")

   doc = client.recognize_pii_entities([invoice], language="en")[0]
   if doc.is_error:
       print("PII detection failed:", doc.error.message)
   else:
       print("\nRedacted text:\n" + doc.redacted_text + "\n")
       for entity in doc.entities:
           print(f"{entity.category:<15} {entity.text}  (confidence {entity.confidence_score:.2f})")
   EOF
   ```

3. Run it:

   ```bash
   python3 analyze.py
   ```

   Expect a line such as `Language: German (de), confidence 1.0`, then the invoice with the customer's name, address and phone number replaced by asterisks, then one line per entity, for example `Person` for Margaret Ellis and `PhoneNumber` for the telephone number. Your categories and scores may differ slightly.

**If it fails:** a **401** error means the key is wrong or from another resource; check the endpoint with `echo $LANGUAGE_ENDPOINT` (it must be the Language endpoint from the Code tab); a **KeyError** means a variable isn't set in this session, so repeat step 4.

## Check your work

You're done when you have:

- the model's one-paragraph summary of the review, with its sentiment;
- `analyze.py` printing the label's language (German) with a confidence score;
- `analyze.py` printing the invoice with names, phone numbers and addresses redacted, and each entity's category.

## Clean up

Nothing new to delete in Azure: Azure Language runs on your Foundry resource. Clear the key from Cloud Shell when you finish:

```bash
unset LANGUAGE_KEY LANGUAGE_ENDPOINT
```

Delete the folder with `rm -rf ~/text-analysis` if you like. Keep the Foundry project and the gpt-5.4-mini deployment for the next labs.
