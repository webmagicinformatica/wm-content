# Build a custom AI assistant with your own files (no code)

Imagine you answer the same leave policy questions every week. You could paste the policy into a chat every time. Or you could build a small assistant that already has the policy, already knows how to answer, and points to the page it used. You can do this today without writing any code.

## What a custom assistant is

A custom assistant is a saved setup inside an AI app. It keeps three things for you, so you don't repeat them in every chat:

- **Standing instructions**: who the assistant is and how it should answer.
- **Knowledge files**: your PDFs, documents and notes that it reads before answering.
- **Optional tools**: extras such as web search, file analysis or image generation, switched on or off.

Once it is set up, anyone who uses it starts with the same instructions and the same files.

## The no-code options in December 2026

Each of the main AI apps has its own version. The names differ, but the idea is the same.

| App | What it is called | Good for |
|---|---|---|
| ChatGPT | Custom GPTs, and Projects | A reusable assistant you can share; a workspace for your own chats and files |
| Claude | Projects | Your own files and instructions kept together for a piece of work |
| Gemini | Gems | A saved assistant with instructions and files |
| Microsoft Copilot | Agents in Microsoft Copilot (Microsoft 365) | Teams that work in Word, Outlook and SharePoint |
| NotebookLM | Notebooks | Answering only from the sources you upload, with citations |

Plans and features differ by app and change often. Which plans include custom assistants, how many files you can add and how big they can be are all things to check on the app's current help or plan page, not in an old video.

## How it works

When you ask a question, the app sends the model your standing instructions, the relevant parts of your knowledge files and your question, all together. The model then writes an answer. It does not "learn" your files in a lasting way. It reads them each time, a bit like a colleague who keeps the policy binder open on the desk.

This is why the quality of the files matters so much. The assistant can only be as good as what it reads.

## Good knowledge files

A few simple habits make a big difference:

- **Clean**: text the app can read. A scanned photo of a page is harder than a real PDF or document.
- **Current**: only the version in use today.
- **Clearly named**: `leave-policy-2026.pdf` tells you and the assistant what it is; `final_v3_new.pdf` does not.
- **One topic per file**: a leave policy and an expenses policy as two files, not one long mixed document.
- **No outdated copies**: if last year's policy is still uploaded, the assistant may mix the old and new rules in one answer. Remove old versions.

## Answering only from your sources

Some tools, such as NotebookLM, are built to answer only from the sources you upload. Each answer shows citations that point to the exact passage it used. That makes checking easy: you click the citation and read the original text.

General assistants such as custom GPTs, Claude Projects and Gems can also cite your files, but they may mix in what the model already knows. You can ask them, in the instructions, to answer only from the files and to say which file and page they used. Writing those instructions well is the next topic.

## Sharing and privacy

A custom assistant can usually be:

- **Private**: only you can use it.
- **Shared by link**: anyone with the link can use it.
- **Shared in a workspace**: people in your team or organisation can find it.

Here is the important part. Anyone who can use the assistant can often get it to reveal its instructions and quote its files, simply by asking in clever ways. So treat every file you upload as something a user might read in full. Never upload passwords, keys, salary lists, customer data or anything confidential.  On a work account, use only tools your organisation approves.

## Worked example: a "Leave policy helper"

Asha manages a small team at a fictional company. She builds a helper in her assistant app.

1. **Instructions**: "You help employees with questions about the leave policy. Answer only from the attached policy. Cite the file and page. If the policy does not cover the question, say so and suggest asking HR."
2. **Knowledge file**: one clean PDF, `leave-policy-2026.pdf`. She deletes last year's version.
3. **Tools**: web search off, because answers should come only from the policy.

She asks: "How many days of annual leave can I carry over?" The assistant answers in two sentences and adds "Source: leave-policy-2026.pdf, page 4". Asha opens page 4 and checks that the number matches. Then she asks something the policy does not cover, such as a question about bonuses, and checks that the assistant says it doesn't know.

## Try it

1. Write or find a short, non-confidential document, such as a one-page set of rules for a book club.
2. Open the custom assistant builder in one app (a GPT, a Claude Project, a Gem or a NotebookLM notebook).
3. Add two sentences of instructions: what it helps with, and "answer only from the file and say where you found it".
4. Upload the document as the only knowledge file.
5. Ask three questions the document answers and one it does not. Check every answer against the file.
6. Clean up: keep the assistant private, or delete it from the app's list of assistants if you don't need it.

## Common mistakes

- Uploading several versions of the same document, so answers mix old and new rules.
- Assuming a shared assistant hides its files. Users can often get it to reveal them.
- Turning on web search for an assistant that should answer only from your policy.
- Trusting an answer without opening the cited page.
- Quoting limits from memory instead of checking the app's current help page.

## Key terms

- **Custom assistant**: a saved AI setup with standing instructions, knowledge files and tools.
- **Standing instructions**: rules the assistant follows in every chat.
- **Knowledge files**: documents the assistant reads before it answers.
- **Citation**: a pointer to the file and place an answer came from.
- **Grounded answer**: an answer based only on the sources you gave.
