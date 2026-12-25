# Lab: Reply to an upset customer and build a template

**Goal.** Handle a real-feeling complaint the safe way: summarise a long email thread into a timeline, draft a calm reply that promises only what is confirmed, check it line by line, and turn the final reply into a reusable template with placeholders. The template goes into your personal prompt kit later.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough; at work, use the one your company has approved. About 20 minutes. Nothing to pay.

**Before you start.**

- Continue in your notes document and add a heading: **Customer reply**.
- The customer, order and company below are made up. With real cases, customer names, contact details and order histories stay out of tools your company has not approved: replace them with placeholders such as [CUSTOMER NAME] and [ORDER NUMBER] before you paste.

## The practice material: a complaint thread

```text
From: arjun.mehta@example.com
To: support@example.com
Date: 9 December
Subject: Order NW-48213 - chair arrived broken

Hello, my office chair arrived today and one of the armrests is
cracked. I need a working chair for my home office. Please help.
Arjun Mehta

From: support@example.com (Neha, Indigo Leaf Retail Support)
To: arjun.mehta@example.com
Date: 10 December
Subject: RE: Order NW-48213 - chair arrived broken

Dear Arjun, I'm sorry the chair arrived damaged. We will send a
replacement within 5 working days. Regards, Neha

From: arjun.mehta@example.com
To: support@example.com
Date: 18 December
Subject: RE: RE: Order NW-48213 - chair arrived broken

It has been more than 5 working days and nothing has arrived, and
nobody has told me anything. I have been working on a kitchen chair
for over a week. This is really poor service. I want to know where my
chair is and I think I deserve compensation.
Arjun Mehta
```

**What is confirmed** (from the warehouse and the support team lead, Ritu Das):

1. The replacement chair was out of stock until 18 December.
2. The replacement was dispatched on 19 December. Courier tracking number: TRK-552190.
3. The courier will collect the damaged chair when it delivers the replacement.
4. A refund of the delivery fee has been approved. It goes back to the original payment method; the time it takes to appear depends on the bank.

**Not confirmed or not approved:** any delivery date, any discount, voucher or other compensation, and any change to the returns policy.

## 1. Ask for a timeline summary

1. Start a new chat.
2. Paste the thread and the confirmed list first, then the request:

```text
[paste the thread and the "What is confirmed" list here]

Using only the material above, summarise this case for a colleague
taking it over:
1. A timeline table with columns Date, Who, What happened.
2. The customer's actual problem in one sentence.
3. Every promise made to the customer so far, and whether it was kept.
```

3. Check the timeline against the thread. It should show three emails (9, 10 and 18 December) plus the dispatch on 19 December, and one broken promise: the replacement "within 5 working days". Copy the corrected summary into your notes.

## 2. Ask for a calm reply with no new promises

In the same chat, send:

```text
Draft a reply from Ritu Das, Support Team Lead, to Arjun.

Tone: calm, warm and direct, the way Indigo Leaf Retail writes to
customers: plain words, no jargon, no over-apologising.

Structure:
1. Acknowledge the problem and that we broke our promise of 5 working
   days, without excuses.
2. Explain what is known, using only the confirmed list.
3. Say what happens next and what he needs to do, if anything.

Rules:
- Promise nothing that is not on the confirmed list. No delivery
  date, no discount, no voucher, no new policy.
- He asked about compensation: explain the delivery-fee refund that
  is approved, and do not offer anything more.
- Under 170 words, with a subject line.
```

Copy the draft into your notes under **First reply**.

## 3. Check the reply against the thread and the confirmed list

Read the draft once with the confirmed list beside it, and once as Arjun. Mark anything invented. Common slips to look for:

| Look for | Why it is a problem |
|---|---|
| "Your chair will arrive by 22 December" (or any date) | No delivery date is confirmed |
| "As a goodwill gesture, here is a 10% discount" | No discount is approved |
| "Your refund will appear within 3 days" | Timing depends on the bank |
| "This was caused by the courier" | The confirmed cause is a stock shortage |
| No mention of the broken 5-day promise | Arjun will feel ignored |
| No tracking number | He asked where his chair is |

Fix each problem with a specific instruction, for example:

```text
Remove the delivery date: it is not confirmed. Say instead that he
can follow the delivery with tracking number TRK-552190. Keep
everything else the same.
```

A good final reply looks something like this:

```text
Subject: Your replacement chair is on its way - order NW-48213

Dear Arjun,

You are right: we said your replacement would arrive within 5 working
days, and it did not, and we did not keep you informed. I'm sorry.

The replacement chair was out of stock until 18 December. It was
dispatched on 19 December, and you can follow the delivery with
tracking number TRK-552190. When the courier delivers it, they will
collect the damaged chair, so you don't need to arrange anything.

We have also approved a refund of your delivery fee. It will go back
to your original payment method; how long it takes to appear depends
on your bank.

If anything goes wrong with the delivery, reply to this email and I
will look into it personally.

Ritu Das
Support Team Lead, Indigo Leaf Retail
```

## 4. Turn the final reply into a reusable template

Ask the AI to strip out every case detail:

```text
Turn the final reply into a reusable template for delayed
replacements. Replace every customer and case detail with a
placeholder in square brackets, such as [CUSTOMER NAME],
[ORDER NUMBER], [ORIGINAL PROMISE], [REASON FOR DELAY],
[DISPATCH DATE], [TRACKING NUMBER], [APPROVED REMEDY] and
[AGENT NAME]. Keep the three-part structure. Add a short note at the
top: "Fill only with confirmed facts. Delete any part that does not
apply."
```

Check the template carefully: no real-looking name, date, order number or tracking number should be left in it. Save it in your notes under **Template: delayed replacement**. You will add it to your prompt kit.

## Check your work

- [ ] The timeline matches the thread: three emails, the dispatch date and the one broken promise.
- [ ] The final reply promises nothing beyond the confirmed list: no delivery date, no discount, no refund timing.
- [ ] The reply acknowledges the problem, says what is confirmed and gives the next step.
- [ ] The template has placeholders instead of any customer detail.

## Clean up

Nothing to clean up. Keep the template in your notes for your prompt kit.
