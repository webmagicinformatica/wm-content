# What is an API key, and how not to leak it

A developer finishes a weekend project, pushes it to a public GitHub repository and goes to sleep. The code works, but one line holds an API key. By morning, someone else has used that key, and the bill or the quota belongs to the developer. This happens often, and it is easy to avoid once you know what a key is and where it belongs.

## What an API and an API key are

An **API** (application programming interface) is a way for programs to talk to a service. When your notebook asks a Gemini model a question, it sends a request to Google's API and gets an answer back.

An **API key** is a long secret string that works like a password for your program. It does two things:

- It **identifies you**: the provider knows the request is yours.
- It **ties usage to you**: every request is counted against your account, so it is billed to you or limited by your free-tier quota.

Anyone who has your key can make requests as you. That is why it must stay secret.

## Where keys come from

You create keys in the provider's developer console:

| Provider | Where you create a key |
|---|---|
| Google (Gemini models) | Google AI Studio |
| OpenAI | The OpenAI platform |
| Anthropic (Claude models) | The Claude Console |

Some providers have a free tier with rate limits; others need you to add credit before the key works. Free-tier terms differ, too: for example, prompts sent on the Gemini API free tier may be used to improve Google's products. Check each provider's current pricing and terms pages.

## Where a key must never go

- In your **code** or a notebook cell, typed out in full.
- In a **notebook you share**, even "just with a colleague".
- In a **screenshot** or a screen recording.
- In a **chat** message, an email or a support ticket.
- In a **commit** to a Git repository, public or private.

## Where a key belongs

- **Colab Secrets**: in Google Colab, the key icon in the left sidebar. Add a secret named `GEMINI_API_KEY`, paste the key as its value, and turn on notebook access. Secrets stay with your account and are not saved inside the notebook file, so sharing the notebook does not share the key.
- **An environment variable**: a value your computer gives to programs when they start, outside the code.
- **A `.env` file**: a small file of `NAME=value` lines on your own computer, listed in `.gitignore` so it is never committed.

Reading the key in Colab:

```python
from google.colab import userdata

api_key = userdata.get("GEMINI_API_KEY")
print("Key loaded, length:", len(api_key))
```

The code prints only the key's length, which proves it loaded without showing it. Then you pass it to the client:

```python
from google import genai

client = genai.Client(api_key=api_key)
```

On your own computer, if the environment variable `GEMINI_API_KEY` is set, `genai.Client()` reads it on its own, so the key never appears in your code. To keep the key in a `.env` file instead, a small package such as `python-dotenv` loads the file into the environment when your program starts (`from dotenv import load_dotenv`, then `load_dotenv()`), and `genai.Client()` then reads the variable as usual. A `.gitignore` file with this line keeps a `.env` file out of Git:

```text
.env
```

## What happens when a key leaks

Automated bots scan public GitHub repositories constantly, and a leaked key can be found within minutes. It can then be used to run up a bill on a paid account, or to use up your quota so your own work stops. Some services, such as GitHub's secret scanning, warn about known key formats, but you cannot rely on a warning arriving before someone else finds the key.

## If a key leaks

1. **Revoke it at once** in the provider's console. This is the only step that stops it working.
2. **Create a new key** and store it properly, in Colab Secrets or an environment variable.
3. **Check usage** in the console for requests you didn't make.

Deleting the commit or the message is **not enough**. The old commit stays in the repository's history, and copies may already exist elsewhere. Treat any key that was ever visible as compromised.

## Limit the damage in advance

- Use **separate keys per project**, so one leak affects one project and you can revoke it without breaking the others.
- Set **spending limits or budget alerts** where the provider offers them.
- Delete keys you no longer use.

## Try it

1. Sign in to Google AI Studio and create an API key.
2. In Google Colab, open Secrets (the key icon), add `GEMINI_API_KEY` with the key as its value, and turn on notebook access.
3. Run the cell above and check that it prints only the length.
4. Find where you would revoke the key in Google AI Studio, so you know where to go in an emergency.
5. Clean up: keep the key in Colab Secrets if you will use it later; otherwise delete it in Google AI Studio.

## Common mistakes

- Pasting the key into a cell "just to test" and then sharing the notebook.
- Printing the key to check it loaded.
- Deleting a leaked commit instead of revoking the key.
- Using one key for every project.

## Key terms

- **API**: a way for programs to talk to a service.
- **API key**: a secret that identifies your program and ties usage to your account.
- **Colab Secrets**: Google Colab's private store for keys, read with `userdata.get`.
- **Environment variable**: a value given to programs from outside the code.
- **Revoke**: switch a key off permanently in the provider's console.
