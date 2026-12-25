# Lab: See tokens and context limits for yourself

## Goal

You will count tokens for three short texts, estimate how many pages fit into a large context window, and test how an assistant keeps (and loses) facts from earlier in a chat. You finish with a short rule in your notes for when to start a fresh chat.

## Where and cost

- **Where:** your web browser, a free online tokenizer and one of the assistants you set up earlier.
- **Time:** about 15 minutes.
- **Cost:** nothing. Free plans only; no card needed.

## Before you start

- Open your "AI notes" document from the earlier lab. Add a heading: `Tokens and context`.
- Use only the sample texts below. Never paste private text into a tool you don't need to.

## 1. Count tokens for three texts

A tokenizer is the tool that splits text into tokens, the small pieces a model reads. Each model family has its own tokenizer, so the counts you see are for the model that tool uses. Another model may give a different number for the same text.

1. In a search engine, search for `OpenAI tokenizer`, or open a free online tokenizer such as OpenAI's Tokenizer page (`platform.openai.com/tokenizer`). It shows a text box, and under it the number of **tokens** and **characters**.
2. If the page lets you choose a model, leave the default and write its name in your notes.
3. Paste text 1 (English) into the box:

```text
The office will be closed on Friday, so please work from home.
```

4. Write down the token count and the character count. The page also colours each token, so you can see where words are split.
5. Clear the box and paste text 2, the same sentence in Hindi:

```text
कार्यालय शुक्रवार को बंद रहेगा, इसलिए कृपया घर से काम करें।
```

If you speak another language, you can use your own translation of the English sentence instead. Write down the counts.

6. Clear the box and paste text 3, a few lines of code:

```python
def total(prices):
    result = 0
    for p in prices:
        result += p
    return result
```

7. Add a small table to your notes:

| Text | Characters | Tokens |
|---|---|---|
| English sentence | | |
| Hindi sentence | | |
| Code | | |

What you should see: the English sentence uses roughly one token per word. The Hindi sentence usually needs noticeably more tokens for the same meaning, because many tokenizers were built mostly on English text. Code also splits into many small tokens: spaces, brackets and symbols count too. Your exact numbers depend on the tokenizer.

## 2. Estimate pages for a large context window

The context window is the most text, counted in tokens, that a model can work with in one request, including its own answer. Use the rule of thumb for English:

- 1 token is about three quarters of a word.
- A printed page of plain text holds about 500 words.

Work it out for a window of 200,000 tokens:

1. Words: 200,000 x 0.75 = 150,000 words.
2. Pages: 150,000 / 500 = about 300 pages.

Write in your notes: "A 200,000-token window holds roughly 150,000 English words, about 300 pages. Less for other languages and code, and the chat history and the answer share the same space."

Window sizes differ between models and plans and change over time. Check the current documentation for the assistant you use before you rely on a number.

## 3. Test what the chat keeps

1. Open one of your assistants and start a **new normal chat** (not temporary).
2. Send this message:

```text
Remember three facts about my project. The project name is Blue Kettle.
The deadline is 14 March. The budget owner is Ravi.
```

3. Now chat about something else for at least six messages. Send these one at a time and read the answers briefly:
   - `Give me three tips for writing a clear email subject line.`
   - `Explain what a spreadsheet pivot table is in two sentences.`
   - `Suggest a name for a tea shop.`
   - `Write a four-line poem about rain.`
   - `What are two ways to make a meeting shorter?`
   - `Summarise everything you have written so far in five bullet points.`
4. Ask: `What are the three facts about my project?` Write down which facts came back correctly.
5. Now open a **temporary or incognito chat** (or a new chat if your assistant has no temporary option) and ask the same question: `What are the three facts about my project?`

What you should see: in the first chat, the facts almost always come back, because the whole conversation is still sent with each message and still fits in the context window. In the new chat, the assistant does not know them: the model itself learned nothing from your first chat. If an assistant does recall them in a normal new chat, check whether its memory feature is on; memory stores notes and adds them to new chats, which is still context, not learning.

## 4. Write your conclusion

Add a few sentences to your notes in your own words. For example:

- "Long chats drift because everything shares one context window. When it fills up, older messages are dropped or summarised, and a crowded chat makes it harder to focus on one detail."
- "When I switch to a new task, or the answers start ignoring early instructions, I start a fresh chat and paste a short summary: the goal, the key facts and the rules."

## Check your work

- Your notes hold token counts for the three texts (English, Hindi or another language, and code), with the name of the tokenizer you used.
- Your notes hold the page estimate for a 200,000-token window (about 300 pages) and how you worked it out.
- Your notes record the result of the memory test in both chats and your conclusion on when to start a fresh chat.

## Clean up

Nothing to clean up. Keep your notes document: later labs add to it. If you don't want the test chat about "Blue Kettle" in your history, delete it from the assistant's chat list.
