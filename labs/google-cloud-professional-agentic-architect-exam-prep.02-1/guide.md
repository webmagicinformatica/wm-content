# Lab: Write and compare prompt templates in Agent Studio

**Goal:** Build a reusable prompt template for a support-desk assistant in Agent Studio (formerly Vertex AI Studio). The template has a system instruction, two few-shot examples and a `{{ticket}}` variable. You then save it, change one rule, and compare the two versions on the same tickets.

## Where and cost

- **Environment:** the Google Cloud console in your lab project. Cloud Shell is needed only for the optional fallback.
- **Time:** about 12 minutes.
- **Cost:** each test sends a short request to a Gemini model, and model calls are billed per use. A dozen short tests cost very little, and your budget alert from the project setup lab is still watching. Check the current pricing page for Gemini on Agent Platform. A saved prompt costs nothing while it is stored.

## Before you start

Continue in the `agent-lab-<your initials>` project from the lab project setup, with the Vertex AI API (`aiplatform.googleapis.com`) already enabled.

Console names in this area change often. If a menu or button below has a slightly different label, look for the closest match. If you cannot find it, check the current Agent Studio documentation.

## Open Studio and create a prompt

1. Open the Google Cloud console and check that the project picker at the top shows your lab project.
2. In the search bar at the top, type `Studio` and open **Agent Studio**. You can also go straight to `console.cloud.google.com/agent-platform/studio`. In some consoles it is still listed as **Vertex AI Studio**.
3. Choose **Create prompt**. If you are offered a choice of prompt type, pick the free-form (single-turn) option.
4. In the **Configure** panel on the right:
   - **Model:** choose a fast, low-cost Gemini model, such as a Flash tier if one is listed.
   - **Temperature:** set it to `0.2`. A low temperature gives more consistent answers, which makes the comparison later fair.

## Write the system instruction

5. Open the system instructions field (labelled **System prompt** in the **Configure** panel in current consoles) and paste this text:

```text
You are the support-desk assistant for octo-app, a photo-sharing app.

Scope: you only help with octo-app account, billing and technical questions.

Refusals: if a ticket is about anything else, do not answer it. Reply only with:
"Sorry, I can only help with octo-app account, billing and technical questions."

Output format for in-scope tickets, exactly three lines:
Category: <Account | Billing | Technical>
Priority: <Low | Medium | High>
Reply: <two to four polite sentences to the customer>

Never invent order numbers, refunds or account details.
```

Each paragraph does one job. The first sets the role, the next two set the scope and the refusal rule, and the fourth sets the output format. Keeping these separate is the structure the system instructions lesson recommends.

## Add few-shot examples and a variable

6. In the main prompt box, paste the two examples followed by the variable:

```text
Ticket: I forgot my password and the reset email never arrives.
Category: Account
Priority: Medium
Reply: Sorry you are locked out. Please check your spam folder for the reset email. If it is not there after ten minutes, reply here and we will send a new link.

Ticket: Can you write me a birthday poem for my sister?
Sorry, I can only help with octo-app account, billing and technical questions.

Ticket: {{ticket}}
```

The first example shows the format. The second shows a refusal, which is the edge case the model gets wrong most often.

7. Studio should detect `{{ticket}}` as a variable and show a field for its value. If it doesn't, use the **Add variable** control and name the variable `ticket`. Some console versions use a different variable syntax, so follow what the console shows.

## Test three tickets

8. Put each of these in the `ticket` variable field in turn, and choose **Submit** (or **Run**) each time:
   - `I was charged twice for this month's subscription.`
   - `The octo-app mobile app crashes when I upload a photo.`
   - `Which gaming laptop should I buy?`
9. Check each response:
   - The first two follow the three-line format.
   - The third is only the refusal sentence.

   Note down the **Priority** you got for the double-charge ticket.

## Save, change one rule and compare

10. Choose **Save**. Use **Prompt name:** `support-desk-v1`. Leave the region as offered.
11. In the system instruction, add this line just above `Never invent ...`:

```text
Priority is High for any ticket about payments or being charged.
```

12. Save the changed template as a separate prompt named `support-desk-v2`:
    - If your console offers **Save as new version** or prompt versions, you can use that instead.
    - If it offers a **Compare** view, you can load both templates side by side.
13. Run the same three tickets on `support-desk-v2`. Compare the results with your notes from step 9:
    - The double-charge ticket should now show `Priority: High`.
    - The other two answers should keep their format and refusal.

**Fallback (optional, Cloud Shell):** Studio's **View code** button (**Get code** in some consoles) shows the request it sends. You can send the same template yourself.

First, copy the model ID shown in Studio into `MODEL`, for example `gemini-3.8-flash`. The request goes to the `global` location, where current Gemini Flash models are offered.

```bash
PROJECT_ID=$(gcloud config get-value project)
MODEL="PASTE_MODEL_ID_FROM_STUDIO"

cat > request.json <<'EOF'
{
  "systemInstruction": { "parts": [{ "text": "You are the support-desk assistant for octo-app, a photo-sharing app. You only help with octo-app account, billing and technical questions. If a ticket is about anything else, reply only with: Sorry, I can only help with octo-app account, billing and technical questions. For in-scope tickets answer in exactly three lines: Category: <Account | Billing | Technical>, Priority: <Low | Medium | High>, Reply: <two to four polite sentences>. Never invent order numbers, refunds or account details." }] },
  "contents": [
    { "role": "user",  "parts": [{ "text": "Ticket: Can you write me a birthday poem for my sister?" }] },
    { "role": "model", "parts": [{ "text": "Sorry, I can only help with octo-app account, billing and technical questions." }] },
    { "role": "user",  "parts": [{ "text": "Ticket: Which gaming laptop should I buy?" }] }
  ],
  "generationConfig": { "temperature": 0.2 }
}
EOF

curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL}:generateContent" \
  -d @request.json
```

You should see a JSON response. Its `candidates[0].content.parts[0].text` field holds the refusal sentence. If you see `NOT_FOUND` instead, check the model ID and that the model is offered at the `global` location.

## Check your work

You are done when all of these are true:

- `support-desk-v1` and `support-desk-v2` both appear in Studio's saved prompts list.
- On both versions, the double-charge and app-crash tickets get answers in the three-line format.
- On both versions, the gaming-laptop ticket gets only the polite refusal.
- The one rule you changed shows up in the output: the double-charge ticket is `High` in `support-desk-v2`.

## Clean up

- Keep both saved prompts. They cost nothing while stored, and you may reuse them when you build agents in code.
- If you used the fallback, you can delete the request file with `rm request.json`.
- Nothing else was created, and the next lab, on Agent Search, starts fresh.
