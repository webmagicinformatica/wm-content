# Lab: Set up custom instructions and a project for a repeated task

**Goal.** Stop repeating yourself. You will write custom instructions that tell your assistant who you are and how you like answers, set up a project (or a custom assistant) with a standing brief for one task you repeat, test it on three made-up cases, and improve the brief until all three pass.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough for the custom instructions and for the fallback below; some project and custom-assistant features depend on your plan, so check the current help pages. At work, use your company-approved assistant and follow its policy; work accounts sometimes manage these settings centrally. About 20 minutes. Nothing to pay.

**Before you start.**

- Open your notes document and add a heading: **Instructions and project**.
- Made-up details are fine for this lab. Do not put passwords, customer data or anything confidential in custom instructions or project files.

## 1. Write your custom instructions

Custom instructions are a short "about me" note the assistant reads at the start of every chat. Copy this four-part template into your notes and fill it in for your own role. A made-up example is shown below it.

```text
Who I am: [your role, your team, your industry]
What I usually need: [the three or four tasks you ask for most]
How I like answers: [length, structure, tone, spelling]
What to avoid: [things you never want, and what to do when unsure]
```

```text
Who I am: I'm an account manager at Brightpath Studio, a company that
builds online shops for small retailers. My clients are shop owners,
not technical people.
What I usually need: client emails, weekly client updates, meeting
summaries and short proposals.
How I like answers: short and scannable, headings and bullets, plain
British English, friendly but professional.
What to avoid: technical jargon, long introductions, and invented
facts. If something is missing, write [CHECK] instead of guessing.
```

Keep it short and specific. Then save it in your assistant:

1. Open the settings. Look for **personalisation**, **custom instructions** or **preferences** (the name differs between products and changes over time; check the current help pages if you cannot find it).
2. Paste your instructions into the field for information about you and how you want answers. Some products have one box, some have two. If your assistant has no such setting, keep the instructions in your notes and paste them at the start of each chat.
3. While you are there, look for the **memory** setting. Note whether memory is on, and where you can view, edit or delete what the assistant remembers.
4. Save. Start a new chat and ask: "What do you know about how I like answers?" The reply should reflect your instructions.

## 2. Create a project or custom assistant with a standing brief

Pick the repeated task: a **weekly client update**. Create a home for it:

- **Projects** in ChatGPT and Claude keep chats, files and standing instructions together.
- **Custom assistants** hold a fixed brief: skills in Gemini (which replaced Gems; personal accounts, 18 or over), agents in Microsoft 365 Copilot. ChatGPT retired custom GPTs in December 2026, so use a project there. A Gemini skill's name is lowercase with hyphens (`weekly-client-update`), and you call it by typing `/` in a chat.
- **Fallback** if your account has neither: save the standing brief in your notes and paste it at the start of a new chat each time.

Name it `Weekly client update`. Paste this standing brief into its instructions field:

```text
Role: You are an account manager's assistant who writes weekly
client updates.

Context: Each week I paste rough notes about one client project.
The clients are small shop owners who are busy and not technical.

Task: Turn the notes into a weekly update email to the client.

Audience: The client named in the notes. They want to know what was
done, what comes next and anything they need to do.

Format:
- A subject line: "[Client shop name] - weekly update"
- Three headings: Done this week, Next week, Needed from you
- Bullets only, no more than 120 words in total
- Sign off as Kavya Rao

Limits:
- Use only facts in my notes. Never invent dates, numbers or tasks.
- Write [CHECK] where something is missing or unclear.
- Leave out anything marked "internal".
- If nothing is needed from the client, write "Nothing this week".

Example of a good update:
Subject: Lotus Home Store - weekly update
Done this week
- Added 40 products to the shop
- Set up delivery charges for three regions
Next week
- Test the checkout with your team
Needed from you
- Product photos for the new cushion range by [CHECK]
Kavya Rao

Before answering, check your draft against the format and limits.
```

Copy the same brief into your notes, with today's date and the line "Version 1".

## 3. Test it on three made-up cases

Open a new chat inside the project (or with the custom assistant) and paste each case on its own. Copy each output into your notes.

```text
Case 1 - Saffron Spice Kitchen
- homepage design approved by owner
- menu page built, 25 dishes
- next: online ordering setup
- need their opening hours for the contact page
```

```text
Case 2 - Maple Bookshop
- 300 books imported
- payment testing done, all fine
- next: launch, date to be agreed with owner
- internal: their invoice is 2 weeks overdue, finance chasing
```

```text
Case 3 - Peak Cycles
- fixed the broken size filter
- no other work this week, waiting on client
- next: add the spring range when they send it
```

Score each output against these checks in a table in your notes:

| Check | Case 1 | Case 2 | Case 3 |
|---|---|---|---|
| Subject line in the requested form |  |  |  |
| The three headings, bullets only |  |  |  |
| No more than 120 words |  |  |  |
| No invented dates, numbers or tasks |  |  |  |
| [CHECK] where something is missing (Case 2: launch date) |  |  |  |
| Internal note left out (Case 2: the overdue invoice) |  |  |  |
| Needed from you is right (Case 1: opening hours; Case 2: agree the launch date [CHECK], or "Nothing this week"; Case 3: the spring range) |  |  |  |

Typical misses: Case 2 mentions the invoice or invents a launch date; Case 3 adds a made-up request, or leaves "Needed from you" out entirely, when the client actually needs to send the spring range.

## 4. Improve the brief, not the answers

When a case fails, resist fixing that one answer. Change the standing brief so the same mistake cannot happen again, then rerun all three cases. For example, if Case 2 leaked the invoice note, strengthen the limit:

```text
- Leave out anything marked "internal", including payment, invoice
  and staff matters. Never mention these to the client.
```

If Case 3 missed the request for the spring range, add:

```text
- Under "Needed from you", list anything the notes say we are
  waiting on from the client.
```

Update the brief in the project, save it, and add a version note in your notes, for example: "Version 2: stronger internal rule; waiting-on items go under Needed from you." Run all three cases again in a new chat and fill in a second scoring table.

## Check your work

- [ ] Your custom instructions are saved in your assistant's settings (or in your notes, if your assistant has no such setting or your work account manages settings centrally).
- [ ] The project or custom assistant has a standing brief with the briefing card, an example and a format.
- [ ] The second test round passes every check on all three cases.
- [ ] Your notes have a version note saying what you changed and why.

## Clean up

Keep the project for the next lab. If you used a work account, remove any made-up practice files you no longer need.
