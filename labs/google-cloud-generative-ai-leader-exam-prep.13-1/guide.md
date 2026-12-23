# Lab: Add a responsible AI and security risk register to your business case

**Goal:** add a risk register to your business case that covers privacy, bias, security, transparency and reliability, with a mitigation and an owner for each risk, plus a short transparency notice for users. Then use the Gemini app as a reviewer to find a risk you missed.

**Where and cost:** a document or spreadsheet of your choice (Google Docs or Sheets work well), plus the Gemini app at gemini.google.com to help draft. Free with a personal Google account. About 30 minutes.

**Before you start:**

- Open your `Gen AI business case` document from the business case lab. If you skipped it, use the example use case: an assistant that answers customer questions about orders and returns for the made-up shop Asha's Garden Supplies.
- Describe risks in general terms. Don't paste real customer data, incidents or internal security details into a personal account.

## 1. Set up the register

1. Add a heading `3. Responsible AI and security risk register`.
2. Insert a table (**Insert > Table** in Docs) with these columns: `Risk`, `Area`, `Likelihood`, `Impact`, `Mitigation`, `Owner`.
3. Agree a simple scale and write it under the heading: likelihood and impact are each **low**, **medium** or **high**. Area is one of **privacy**, **bias**, **security**, **transparency** or **reliability**.

## 2. List at least six risks

Add one row per risk. Include at least:

- one **privacy** risk;
- one **bias or fairness** risk;
- one **prompt injection or misuse** risk;
- one **hallucination** risk.

Then add two or more that fit your case. Example rows for the orders and returns assistant:

| Risk | Area | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| Assistant shows one customer's order details to another | Privacy | Low | High | Look up orders only for the signed-in customer; IAM least privilege for the assistant's service account | IT lead |
| Customers type card numbers into the chat, which end up in logs | Privacy | Medium | High | Sensitive Data Protection to mask card numbers in prompts and logs; retention limit on logs | Data protection lead |
| Answers are less helpful for customers writing in other languages or informal English | Bias | Medium | Medium | Test answers across customer groups before launch; monitor CSAT by group | Customer experience manager |
| A customer message tries to make the assistant ignore its rules and promise refunds | Security | Medium | High | Model Armor to screen prompts and responses; the assistant cannot issue refunds itself | IT lead |
| Assistant invents a returns rule that is not in the policy | Reliability | Medium | High | Ground answers in the current policy with citations; tell it to say when the policy doesn't cover a question | Support lead |
| Customers don't realise they are talking to AI | Transparency | Medium | Medium | Transparency notice at the start of every chat | Customer experience manager |

## 3. Choose mitigations and owners

1. For each of your risks, choose a mitigation taught in this topic area. Useful options:
   - **grounding** with citations (hallucinations, outdated answers)
   - **human review** or a human in the loop (high-impact or unclear cases)
   - **de-identification** with Sensitive Data Protection (personal data)
   - **IAM least privilege** (what the assistant can reach)
   - **Model Armor** (prompt injection, jailbreaks, sensitive data in prompts and responses)
   - **monitoring**, logging and audit logs (drift, misuse, investigation)
   - **fairness testing** across groups (bias)
2. Name an **owner role** for every row, such as "Support lead". A named owner is what makes a risk accountable.
3. Check that every high-impact risk has a mitigation that either prevents it or puts a person in the loop.

## 4. Write a transparency notice

1. Add a subheading `Transparency notice`.
2. Write three lines that tell users they are dealing with AI and how to reach a person. Example:

   ```text
   You are chatting with an AI assistant from Asha's Garden Supplies.
   It answers from our current order records and returns policy, and it can make mistakes.
   To talk to a person at any time, type "agent" or email support@example.com.
   ```

3. Check it is short, plain and placed where users will see it before they start.

## 5. Ask the Gemini app to review

1. Open gemini.google.com and start a new chat.
2. Copy your register (general descriptions only) and send:

   ```text
   Act as a responsible AI and security risk reviewer. Here is the risk register for a gen AI customer assistant. Find one important risk that is missing. Explain it in two sentences and suggest a mitigation and an owner role.

   [paste your risk register here]
   ```

3. Judge the suggestion. If it is a real gap, add it as a new row. Common finds include drift after a policy change, over-reliance by staff on AI answers, or copyright in generated content. If the first suggestion is not useful, ask for another.
4. Your register should now have at least seven risks.

## Check your work

Your business case has a risk register of at least seven risks with mitigations and owners, and a transparency notice.

## Clean up

Nothing to delete. Keep the business case as a portfolio piece. Delete the Gemini chat from your activity if you don't want to keep it.
